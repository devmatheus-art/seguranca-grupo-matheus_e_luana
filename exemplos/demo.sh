#!/usr/bin/env bash
# Demonstracao completa. Execute a partir da raiz do repositorio: bash exemplos/demo.sh
set -u
S="python3 src/seguranca.py"
T=$(mktemp -d)
cp exemplos/documento.txt "$T/documento.txt"
echo "== hash =="; $S hash "$T/documento.txt"
H=$($S hash "$T/documento.txt")
echo "== check =="; $S check "$T/documento.txt" "$H"; echo "codigo: $?"
$S keygen "$T/priv.pem" "$T/pub.pem"
$S sign "$T/documento.txt" "$T/priv.pem" "$T/doc.sig"
echo "== verify (original) =="; $S verify "$T/documento.txt" "$T/pub.pem" "$T/doc.sig"; echo "codigo: $?"
echo "adulterado" >> "$T/documento.txt"
echo "== check (adulterado) =="; $S check "$T/documento.txt" "$H"; echo "codigo: $?"
echo "== verify (adulterado) =="; $S verify "$T/documento.txt" "$T/pub.pem" "$T/doc.sig"; echo "codigo: $?"
rm -rf "$T"
