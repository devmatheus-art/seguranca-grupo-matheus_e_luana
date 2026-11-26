# seguranca — Ferramenta CLI de Integridade e Assinatura Digital

Trabalho Prático — Etapa 1 (Segurança da Informação). SHA-256 + Ed25519 em Python.

## Requisitos
- Python 3.8+
- Biblioteca `cryptography` (ver `requirements.txt`)

## Instalação
```bash
git clone https://github.com/devmatheus-art/seguranca-grupo-matheus_e_luana.git
cd seguranca-grupo-matheus_e_luana
python3 -m venv .venv && source .venv/bin/activate   # opcional
pip install -r requirements.txt
```

## Execução
Forma exata: `python3 src/seguranca.py <comando> <argumentos>` (a ordem dos argumentos é fixa).

| Comando | Uso | Saída / código de saída |
|---|---|---|
| keygen | `python3 src/seguranca.py keygen chave_privada.pem chave_publica.pem` | grava PKCS#8 (privada) e SubjectPublicKeyInfo (pública); 0 |
| hash | `python3 src/seguranca.py hash documento.txt` | 64 hex minúsculos; 0 |
| check | `python3 src/seguranca.py check documento.txt HASH_REFERENCIA` | `HASH CONFERE` (0) ou `HASH DIVERGENTE` (1) |
| sign | `python3 src/seguranca.py sign documento.txt chave_privada.pem assinatura.sig` | grava 64 bytes; 0 |
| verify | `python3 src/seguranca.py verify documento.txt chave_publica.pem assinatura.sig` | `ASSINATURA VALIDA` (0) ou `ASSINATURA INVALIDA` (1) |

Erros (arquivo inexistente, chave incompatível/malformada, hash de referência mal formado) imprimem `ERRO: ...` em stderr e retornam código **2**.

## Exemplo
```bash
python3 src/seguranca.py keygen priv.pem pub.pem
python3 src/seguranca.py sign exemplos/documento.txt priv.pem doc.sig
python3 src/seguranca.py verify exemplos/documento.txt pub.pem doc.sig   # ASSINATURA VALIDA
```
Demonstração completa (inclui adulteração): `bash exemplos/demo.sh`.

## Testes automatizados
```bash
python3 -m pytest -v
```
Cobrem TI01–TI06 e casos de erro. Saída registrada em `docs/evidencia_testes.txt`.

## Estrutura
```
src/seguranca.py   código-fonte
tests/             testes automatizados (pytest)
exemplos/          arquivo fictício e demo.sh
docs/              RELATORIO_TECNICO.md e evidências
```

## Segurança
Não versione chaves privadas reais. O `.gitignore` bloqueia `*.pem`.
