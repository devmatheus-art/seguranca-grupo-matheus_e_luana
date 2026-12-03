# Relatório de Validação Cruzada — Etapa 2

Segurança da Informação — Trabalho Prático

## 1. Identificação

| Item | Valor |
|---|---|
| Grupo avaliador | Grupo 4 — Matheus Souza Lima e Luana Martins Aguiar (Turma 5) |
| Grupo avaliado | Grupo 10 — Arlana Braga e Bianca Peres |
| Repositório avaliado | https://github.com/Biancaprs/ferramenta_criptografia |
| Versão avaliada | tag `v1.0-entrega`, commit `ce5c2ad1957037a04d5aa41bb653d7dcac5065ac` |
| Data da execução | 03/12/2026 |

## 2. Ambiente de testes

| Item | Valor |
|---|---|
| Sistema operacional | Ubuntu 22.04.5 LTS (Linux 6.8.0-149, x86_64) |
| Runtime | Python 3.10.12 |
| Dependências instaladas | `cryptography` 51.0.0 e `pytest` 9.2.0 (via `requirements.txt`) |
| Ferramentas de referência | GNU `sha256sum`, OpenSSL 3.0.2, Git 2.34.1 |

**Procedimento:** clone do repositório, `checkout` da tag, criação de ambiente virtual, `pip install -r requirements.txt` e execução por `python src/seguranca.py <comando>`. No ambiente do avaliador, `python3 -m venv` falhou por ausência do pacote de sistema `python3-venv`; foi usado `virtualenv` como equivalente. O código avaliado não foi modificado (`git status` sem alterações em arquivos versionados).

**Reprodução completa:** `bash docs/evidencias_validacao/executar_testes.sh` (requer Git, Python 3, OpenSSL 3, acesso à internet e `python3-venv` ou `virtualenv`). As chaves são geradas a cada execução; chaves privadas ficam apenas em diretório temporário, apagado ao final.

## 3. Resultados dos testes

| Teste | Estado | Resultado observado | Evidência |
|---|---|---|---|
| T01 — Instalar e executar | **AP** | Instalação e os cinco comandos do exemplo do README funcionaram; `demo.sh` concluiu os cenários; 32/32 testes do projeto aprovados | [T01](evidencias_validacao/T01_instalacao.log) |
| T02 — SHA-256 de referência | **AP** | Hash `95f95036…1494874` idêntico em `sha256sum`, OpenSSL e na ferramenta; `check` retornou `HASH CONFERE` (código 0). | [T02](evidencias_validacao/T02_hash.log) |
| T03 — Arquivo modificado | **AP** | Antes: `HASH CONFERE` (0). Após alterar 1 byte (`40` → `41`): `HASH DIVERGENTE` (1) | [T03](evidencias_validacao/T03_modificacao.log) |
| T04 — Gerar chaves Ed25519 | **AP** | Privada em PEM PKCS#8 (permissão 600) e pública em PEM SubjectPublicKeyInfo; OpenSSL reconhece ambas como ED25519 e confirma que formam um par | [T04](evidencias_validacao/T04_chaves.log) |
| T05 — Assinar e verificar | **AP** | Assinatura de 64 bytes; `ASSINATURA VÁLIDA` (0); confirmada pelo OpenSSL | [T05](evidencias_validacao/T05_assinar_verificar.log) |
| T06 — Arquivo alterado | **AP** | Com o primeiro byte trocado: `ASSINATURA INVÁLIDA` (1) | [T06](evidencias_validacao/T06_arquivo_alterado.log) |
| T07 — Outra chave pública | **AP** | `ASSINATURA INVÁLIDA` (1) | [T07](evidencias_validacao/T07_outra_chave.log) |
| T08 — Interoperabilidade | **AP** | Assinatura produzida pela nossa ferramenta foi aceita pela avaliada: `ASSINATURA VÁLIDA` (0) | [T08](evidencias_validacao/T08_interoperabilidade.log) |

### 3.1 Análise da interoperabilidade (T08)

- **Produtora:** ferramenta do grupo avaliador, tag `v1.0-entrega`, commit `42c5e43daa0f48bf56ffb61b1b5d521793cc93ea`.
- **Artefatos:** [documento original](evidencias_validacao/documento_original.txt) (o mesmo de T02 a T07), [assinatura de 64 bytes](evidencias_validacao/nossa.sig) e [chave pública PEM](evidencias_validacao/nossa_publica.pem).
- **Execução:** `verify documento_original.txt nossa_publica.pem nossa.sig`, na ferramenta avaliada.
- **Resultado:** `ASSINATURA VÁLIDA`, código 0. Os artefatos de uma implementação foram aceitos pela outra sem conversão, o que confirma a compatibilidade do formato da chave pública (PEM SubjectPublicKeyInfo) e da assinatura (64 bytes binários).

## 4. Não conformidades

**Não foram observadas não conformidades nos testes executados** (T01 a T08 aprovados; nenhum reprovado ou bloqueado).

## 5. Conclusão técnica

- **Atendimento aos requisitos:** R01 a R06 atendidos nos testes executados; formatos, tamanho da assinatura, ordem dos argumentos e códigos de saída seguem o contrato de interoperabilidade.
- **Interoperabilidade:** aprovada; a ferramenta avaliada verificou a assinatura produzida pela do grupo avaliador.
- **Principais problemas e limitações:** nenhum problema nos testes executados. O próprio grupo avaliado documenta como limitações a chave privada sem senha, a ausência de vínculo entre chave e identidade, de carimbo de tempo e de revogação, e a leitura do arquivo inteiro em memória ao assinar e verificar.
- **Escopo:** testes realizados somente em Linux.

### Classificação final: **CONFORME**

Todos os testes obrigatórios (T01 a T08) foram aprovados.

## 6. Comunicação ao grupo avaliado

Issue:  https://github.com/Biancaprs/ferramenta_criptografia/issues/1
