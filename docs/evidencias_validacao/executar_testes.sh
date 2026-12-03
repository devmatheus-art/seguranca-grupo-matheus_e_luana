#!/usr/bin/env bash
# Validacao cruzada (Etapa 2) - T01 a T08.
# Uso: bash docs/evidencias_validacao/executar_testes.sh
# Clona as duas ferramentas na tag v1.0-entrega em diretorio temporario.
# O codigo avaliado nao e modificado; chaves privadas nao sao copiadas para as evidencias.
set -u
EV="$(cd "$(dirname "$0")" && pwd)"
URL_ALVO=https://github.com/Biancaprs/ferramenta_criptografia.git
URL_NOSSA=https://github.com/devmatheus-art/seguranca-grupo-matheus_e_luana.git
TAG=v1.0-entrega
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
export LANG=C.UTF-8 LC_ALL=C.UTF-8
# pip isolado: ignora configuracao local e so instala dentro de ambiente virtual
export PIP_CONFIG_FILE=/dev/null PIP_INDEX_URL=https://pypi.org/simple PIP_REQUIRE_VIRTUALENV=true

log() { LOG="$EV/$1"; : > "$LOG"; }
say() { printf '%s\n' "$*" | sed -e "s|$W|<tmp>|g" -e "s|$HOME|~|g" >> "$LOG"; }
run() { # executa, registra comando, saida e codigo de saida
  say "\$ $*"
  eval "$*" > "$W/out" 2>&1; RC=$?
  sed -e "s|$W|<tmp>|g" -e "s|$HOME|~|g" "$W/out" >> "$LOG"
  say "[exit=$RC]"; say ""
}

# ---------- T01 ----------
log T01_instalacao.log
say "Data: $(date '+%d/%m/%Y %H:%M %z')"
run ". /etc/os-release; echo \$PRETTY_NAME; uname -srm"
run "python3 --version; git --version; openssl version"
cd "$W"
run "git clone -q $URL_ALVO"
cd ferramenta_criptografia || exit 1
run "git -c advice.detachedHead=false checkout $TAG"
run "git rev-parse HEAD; git tag -n"
run "command -v python || echo 'comando python ausente no sistema (README orienta usar python3 no Linux)'"
run "python3 -m venv .venv"
if [ "$RC" -ne 0 ]; then
  say "Ambiente do avaliador sem o pacote python3-venv: usado 'virtualenv' como equivalente."
  run "rm -rf .venv && python3 -m virtualenv -q .venv"
fi
. .venv/bin/activate || { echo "ERRO: ambiente virtual nao criado"; exit 1; }
run "pip install -q --disable-pip-version-check -r requirements.txt"
run "pip freeze"
H=95f95036cbd4ac7a8a685bee5fc184df44cc6197bcb654d2eeb9406c61494874
run "python src/seguranca.py --help"
run "python src/seguranca.py keygen chave_privada.pem chave_publica.pem"
run "python src/seguranca.py hash exemplos/certificado_ficticio.txt"
run "python src/seguranca.py check exemplos/certificado_ficticio.txt $H"
run "python src/seguranca.py sign exemplos/certificado_ficticio.txt chave_privada.pem assinatura.sig"
run "python src/seguranca.py verify exemplos/certificado_ficticio.txt chave_publica.pem assinatura.sig"
run "bash exemplos/demo.sh"
run "python -m pytest -p no:cacheprovider"
run "git status --porcelain --untracked-files=no; echo 'fim da lista de arquivos versionados modificados'"

S="python src/seguranca.py"
T="$W/t"; mkdir "$T"
cp exemplos/certificado_ficticio.txt "$T/original.txt"
O="$T/original.txt"

# ---------- T02 ----------
log T02_hash.log
run "sha256sum $O"
run "openssl dgst -sha256 $O"
run "$S hash $O"
REF=$(sha256sum "$O" | cut -d' ' -f1)
run "$S check $O $REF"

# ---------- T03 ----------
log T03_modificacao.log
cp "$O" "$T/modificado.txt"
run "$S check $T/modificado.txt $REF"
run "sed -i 's/40 horas/41 horas/' $T/modificado.txt; cmp -l $O $T/modificado.txt"
run "$S hash $T/modificado.txt"
run "$S check $T/modificado.txt $REF"

# ---------- T04 ----------
log T04_chaves.log
run "$S keygen $T/priv.pem $T/alvo_publica.pem"
run "head -1 $T/priv.pem; tail -1 $T/priv.pem"
run "cat $T/alvo_publica.pem"
run "openssl pkey -in $T/priv.pem -noout -text | head -1"
run "openssl pkey -pubin -in $T/alvo_publica.pem -noout -text"
run "openssl asn1parse -in $T/priv.pem | sed 's/HEX DUMP\]:.*/HEX DUMP]:<chave privada omitida>/'"
run "openssl asn1parse -in $T/alvo_publica.pem"
run "cmp <(openssl pkey -in $T/priv.pem -pubout) $T/alvo_publica.pem && echo 'publica corresponde a privada'"
run "stat -c '%a %n' $T/priv.pem $T/alvo_publica.pem"
cp "$T/alvo_publica.pem" "$EV/alvo_publica.pem"

# ---------- T05 ----------
log T05_assinar_verificar.log
run "$S sign $O $T/priv.pem $T/alvo.sig"
run "wc -c < $T/alvo.sig"
run "$S verify $O $T/alvo_publica.pem $T/alvo.sig"
run "openssl pkeyutl -verify -pubin -inkey $T/alvo_publica.pem -rawin -in $O -sigfile $T/alvo.sig"
cp "$O" "$EV/documento_original.txt"; cp "$T/alvo.sig" "$EV/alvo.sig"

# ---------- T06 ----------
log T06_arquivo_alterado.log
cp "$O" "$T/alterado.txt"
run "printf X | dd of=$T/alterado.txt bs=1 seek=0 conv=notrunc status=none; cmp -l $O $T/alterado.txt"
run "$S verify $T/alterado.txt $T/alvo_publica.pem $T/alvo.sig"

# ---------- T07 ----------
log T07_outra_chave.log
run "$S keygen $T/outra_priv.pem $T/outra_publica.pem"
run "$S verify $O $T/outra_publica.pem $T/alvo.sig"
cp "$T/outra_publica.pem" "$EV/outra_publica.pem"

# ---------- T08 ----------
log T08_interoperabilidade.log
cd "$W"
run "git clone -q $URL_NOSSA nossa"
run "git -C nossa -c advice.detachedHead=false checkout $TAG; git -C nossa rev-parse HEAD"
N="python $W/nossa/src/seguranca.py"
cd "$W/ferramenta_criptografia"
run "$N keygen $T/nossa_priv.pem $T/nossa_publica.pem"
run "$N sign $O $T/nossa_priv.pem $T/nossa.sig"
run "wc -c < $T/nossa.sig; cat $T/nossa_publica.pem"
run "$S verify $O $T/nossa_publica.pem $T/nossa.sig"
cp "$T/nossa_publica.pem" "$EV/nossa_publica.pem"; cp "$T/nossa.sig" "$EV/nossa.sig"

echo "Concluido. Evidencias em $EV"
