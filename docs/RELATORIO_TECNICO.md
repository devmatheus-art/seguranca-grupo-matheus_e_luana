# Relatório Técnico — Etapa 1

## 7.1 Identificação
- Integrantes: Matheus Souza Lima e Luana Martins Aguiar
- Turma: 5
- Linguagem: Python 3
- Repositório: https://github.com/devmatheus-art/seguranca-grupo-matheus_e_luana — versão entregue: tag `v1.0-entrega`

## 7.2 Descrição da Solução
- Biblioteca: `cryptography` (Ed25519, PEM) e `hashlib` da biblioteca padrão (SHA-256); `pytest` nos testes.
- Código em `src/seguranca.py` (um módulo, subcomandos via `argparse`); testes em `tests/`.
- Decisões: arquivos lidos em binário (hash em blocos de 1 MiB); assinatura Ed25519 direta sobre os bytes do arquivo, sem pré-hash; chave privada PKCS#8 sem senha (gravada com permissão 0600), pública em SubjectPublicKeyInfo; assinatura = 64 bytes brutos; comparação de hash em tempo constante; assinatura com tamanho ≠ 64 é tratada como inválida; erros tratados sem traceback, com código 2; falha de verificação retorna 1.

## 7.3 Funcionalidades (R01–R06)
| Req. | Atendimento |
|---|---|
| R01 | `keygen` gera par Ed25519 em PEM |
| R02 | `hash` imprime SHA-256 (64 hex minúsculos) |
| R03 | `check` compara com referência (aceita maiúsculas/minúsculas) |
| R04 | `sign` gera `.sig` de 64 bytes |
| R05 | `verify` valida com a chave pública |
| R06 | adulteração, chave errada ou assinatura malformada → `ASSINATURA INVALIDA`, código ≠ 0 |

## 7.4 Testes Realizados
Evidências: `docs/evidencia_testes.txt` (pytest) e `docs/evidencia_demo.txt` (demo).

| ID | Teste | Resultado | Evidência |
|---|---|---|---|
| TI01 | SHA-256 de um arquivo | Hash correto (confere com `hashlib`) — OK | `test_TI01_hash_correto` |
| TI02 | Modificar arquivo e comparar | Divergência, código 1 — OK | `test_TI02_...` |
| TI03 | Gerar par de chaves | PEM válidos Ed25519 — OK | `test_TI03_...` |
| TI04 | Assinar e verificar original | Válida — OK | `test_TI04_...` |
| TI05 | Alterar após assinar | Inválida — OK | `test_TI05_...` |
| TI06 | Outra chave pública | Inválida — OK | `test_TI06_...` |
| extra | Erros, chaves trocadas, assinatura curta, interoperabilidade com OpenSSL | OK | demais testes |

## 7.5 Análise Técnica e Conclusão
**Limitações:** chave privada sem proteção por senha; sem vínculo entre chave pública e identidade (sem certificado/PKI); sem timestamp nem revogação; arquivos de assinatura sem metadados.

1. **Hash isolado não prova autoria:** qualquer pessoa pode calcular o SHA-256 de qualquer documento (ou de uma versão alterada); o hash não depende de segredo, apenas detecta alteração se o valor de referência for confiável.
2. **Chaves:** a privada, mantida em segredo, produz a assinatura; a pública, distribuída, permite a qualquer um verificá-la sem poder assinar.
3. **Alteração invalida a assinatura:** a assinatura é calculada sobre os bytes exatos do arquivo; qualquer mudança nos bytes torna a verificação matemática falsa.
4. **Produção:** proteger a chave privada (senha, HSM/cofre), certificados e PKI para vincular chave à instituição, timestamp, revogação/rotação de chaves, logs de auditoria, distribuição autenticada da chave pública e testes/revisão de segurança.
