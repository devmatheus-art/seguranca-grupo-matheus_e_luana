#!/usr/bin/env python3
"""Ferramenta CLI de integridade (SHA-256) e assinatura digital (Ed25519)."""
import argparse
import hashlib
import hmac
import os
import re
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

CHUNK = 1024 * 1024
SIG_LEN = 64


class ErroCLI(Exception):
    """Erro tratado, exibido ao usuario sem traceback."""


def ler_arquivo(caminho, descricao="arquivo"):
    if not os.path.exists(caminho):
        raise ErroCLI(f"{descricao} inexistente: '{caminho}'")
    if os.path.isdir(caminho):
        raise ErroCLI(f"'{caminho}' e um diretorio, nao um {descricao}")
    try:
        with open(caminho, "rb") as f:
            return f.read()
    except OSError as e:
        raise ErroCLI(f"nao foi possivel ler '{caminho}': {e.strerror}")


def escrever_arquivo(caminho, dados, privado=False):
    try:
        if privado:
            fd = os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(dados)
        else:
            with open(caminho, "wb") as f:
                f.write(dados)
    except OSError as e:
        raise ErroCLI(f"nao foi possivel gravar '{caminho}': {e.strerror}")


def sha256_arquivo(caminho):
    if not os.path.exists(caminho):
        raise ErroCLI(f"arquivo inexistente: '{caminho}'")
    if os.path.isdir(caminho):
        raise ErroCLI(f"'{caminho}' e um diretorio, nao um arquivo")
    h = hashlib.sha256()
    try:
        with open(caminho, "rb") as f:
            while True:
                bloco = f.read(CHUNK)
                if not bloco:
                    break
                h.update(bloco)
    except OSError as e:
        raise ErroCLI(f"nao foi possivel ler '{caminho}': {e.strerror}")
    return h.hexdigest()


def carregar_privada(caminho):
    dados = ler_arquivo(caminho, "chave privada")
    try:
        chave = serialization.load_pem_private_key(dados, password=None)
    except Exception:
        raise ErroCLI(f"'{caminho}' nao e uma chave privada PEM (PKCS#8) valida")
    if not isinstance(chave, Ed25519PrivateKey):
        raise ErroCLI(f"'{caminho}' nao e uma chave privada Ed25519")
    return chave


def carregar_publica(caminho):
    dados = ler_arquivo(caminho, "chave publica")
    try:
        chave = serialization.load_pem_public_key(dados)
    except Exception:
        raise ErroCLI(f"'{caminho}' nao e uma chave publica PEM (SubjectPublicKeyInfo) valida")
    if not isinstance(chave, Ed25519PublicKey):
        raise ErroCLI(f"'{caminho}' nao e uma chave publica Ed25519")
    return chave


def cmd_keygen(args):
    if os.path.abspath(args.privada) == os.path.abspath(args.publica):
        raise ErroCLI("os caminhos das chaves privada e publica devem ser diferentes")
    priv = Ed25519PrivateKey.generate()
    pem_priv = priv.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    pem_pub = priv.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    escrever_arquivo(args.privada, pem_priv, privado=True)
    escrever_arquivo(args.publica, pem_pub)
    print(f"Chave privada gerada: {args.privada}")
    print(f"Chave publica gerada: {args.publica}")
    return 0


def cmd_hash(args):
    print(sha256_arquivo(args.arquivo))
    return 0


def cmd_check(args):
    ref = args.hash.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", ref):
        raise ErroCLI("hash de referencia invalido: esperado 64 caracteres hexadecimais")
    calculado = sha256_arquivo(args.arquivo)
    if hmac.compare_digest(calculado, ref):
        print("HASH CONFERE")
        return 0
    print("HASH DIVERGENTE")
    print(f"  calculado:  {calculado}")
    print(f"  referencia: {ref}")
    return 1


def cmd_sign(args):
    chave = carregar_privada(args.privada)
    dados = ler_arquivo(args.arquivo)
    escrever_arquivo(args.assinatura, chave.sign(dados))
    print(f"Assinatura gerada: {args.assinatura}")
    return 0


def cmd_verify(args):
    chave = carregar_publica(args.publica)
    dados = ler_arquivo(args.arquivo)
    sig = ler_arquivo(args.assinatura, "arquivo de assinatura")
    if len(sig) != SIG_LEN:
        print(f"ASSINATURA INVALIDA (tamanho {len(sig)} bytes; esperado {SIG_LEN})")
        return 1
    try:
        chave.verify(sig, dados)
    except InvalidSignature:
        print("ASSINATURA INVALIDA")
        return 1
    print("ASSINATURA VALIDA")
    return 0


def montar_parser():
    p = argparse.ArgumentParser(prog="seguranca", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("keygen", help="gera par de chaves Ed25519")
    s.add_argument("privada")
    s.add_argument("publica")
    s.set_defaults(f=cmd_keygen)

    s = sub.add_parser("hash", help="calcula SHA-256 do arquivo")
    s.add_argument("arquivo")
    s.set_defaults(f=cmd_hash)

    s = sub.add_parser("check", help="compara SHA-256 com referencia")
    s.add_argument("arquivo")
    s.add_argument("hash")
    s.set_defaults(f=cmd_check)

    s = sub.add_parser("sign", help="assina arquivo")
    s.add_argument("arquivo")
    s.add_argument("privada")
    s.add_argument("assinatura")
    s.set_defaults(f=cmd_sign)

    s = sub.add_parser("verify", help="verifica assinatura")
    s.add_argument("arquivo")
    s.add_argument("publica")
    s.add_argument("assinatura")
    s.set_defaults(f=cmd_verify)
    return p


def main(argv=None):
    args = montar_parser().parse_args(argv)
    try:
        return args.f(args)
    except ErroCLI as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
