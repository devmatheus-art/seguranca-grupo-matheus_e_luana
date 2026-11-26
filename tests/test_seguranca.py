import hashlib
import os
import subprocess
import sys

import pytest

CLI = os.path.join(os.path.dirname(__file__), "..", "src", "seguranca.py")


def run(*args):
    return subprocess.run([sys.executable, CLI, *args], capture_output=True, text=True)


@pytest.fixture
def ws(tmp_path):
    doc = tmp_path / "documento.txt"
    doc.write_bytes(b"Certificado ficticio de conclusao\n")
    return tmp_path, doc


def keys(d, nome="a"):
    priv, pub = str(d / f"{nome}_priv.pem"), str(d / f"{nome}_pub.pem")
    r = run("keygen", priv, pub)
    assert r.returncode == 0
    return priv, pub


def test_TI01_hash_correto(ws):
    d, doc = ws
    r = run("hash", str(doc))
    assert r.returncode == 0
    assert r.stdout.strip() == hashlib.sha256(doc.read_bytes()).hexdigest()
    assert len(r.stdout.strip()) == 64


def test_TI02_hash_divergente_apos_modificacao(ws):
    d, doc = ws
    ref = run("hash", str(doc)).stdout.strip()
    assert run("check", str(doc), ref).returncode == 0
    doc.write_bytes(doc.read_bytes() + b"x")
    r = run("check", str(doc), ref)
    assert r.returncode != 0
    assert "DIVERGENTE" in r.stdout


def test_TI03_chaves_pem_validas(ws):
    d, _ = ws
    priv, pub = keys(d)
    p = open(priv).read()
    u = open(pub).read()
    assert p.startswith("-----BEGIN PRIVATE KEY-----")
    assert u.startswith("-----BEGIN PUBLIC KEY-----")
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey, Ed25519PublicKey)
    assert isinstance(serialization.load_pem_private_key(p.encode(), None), Ed25519PrivateKey)
    assert isinstance(serialization.load_pem_public_key(u.encode()), Ed25519PublicKey)


def test_TI04_assinar_e_verificar(ws):
    d, doc = ws
    priv, pub = keys(d)
    sig = str(d / "a.sig")
    assert run("sign", str(doc), priv, sig).returncode == 0
    assert os.path.getsize(sig) == 64
    r = run("verify", str(doc), pub, sig)
    assert r.returncode == 0
    assert "VALIDA" in r.stdout and "INVALIDA" not in r.stdout


def test_TI05_arquivo_alterado_invalida(ws):
    d, doc = ws
    priv, pub = keys(d)
    sig = str(d / "a.sig")
    run("sign", str(doc), priv, sig)
    doc.write_bytes(doc.read_bytes() + b" ")
    r = run("verify", str(doc), pub, sig)
    assert r.returncode != 0
    assert "INVALIDA" in r.stdout


def test_TI06_outra_chave_publica(ws):
    d, doc = ws
    priv, _ = keys(d, "a")
    _, pub2 = keys(d, "b")
    sig = str(d / "a.sig")
    run("sign", str(doc), priv, sig)
    r = run("verify", str(doc), pub2, sig)
    assert r.returncode != 0
    assert "INVALIDA" in r.stdout


def test_assinatura_tamanho_errado(ws):
    d, doc = ws
    _, pub = keys(d)
    sig = d / "x.sig"
    sig.write_bytes(b"curta")
    r = run("verify", str(doc), pub, str(sig))
    assert r.returncode != 0 and "INVALIDA" in r.stdout


def test_erros_arquivo_inexistente(ws):
    d, doc = ws
    priv, pub = keys(d)
    for args in (
        ("hash", str(d / "nao.txt")),
        ("check", str(d / "nao.txt"), "0" * 64),
        ("sign", str(d / "nao.txt"), priv, str(d / "s")),
        ("sign", str(doc), str(d / "nao.pem"), str(d / "s")),
        ("verify", str(doc), pub, str(d / "nao.sig")),
        ("verify", str(doc), str(d / "nao.pem"), str(d / "s")),
    ):
        r = run(*args)
        assert r.returncode != 0
        assert "ERRO" in r.stderr and "Traceback" not in r.stderr


def test_chaves_trocadas_e_hash_invalido(ws):
    d, doc = ws
    priv, pub = keys(d)
    assert run("sign", str(doc), pub, str(d / "s")).returncode != 0
    assert run("verify", str(doc), priv, str(d / "s")).returncode != 0
    r = run("check", str(doc), "abc")
    assert r.returncode != 0 and "ERRO" in r.stderr


def test_assinatura_interoperavel_openssl(ws):
    """Assinatura aplicada aos bytes crus (sem pre-hash): confere com openssl."""
    import shutil
    if not shutil.which("openssl"):
        pytest.skip("openssl ausente")
    d, doc = ws
    priv, pub = keys(d)
    sig = str(d / "a.sig")
    run("sign", str(doc), priv, sig)
    r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", pub,
                        "-rawin", "-in", str(doc), "-sigfile", sig],
                       capture_output=True, text=True)
    if "Unknown option" in r.stderr:
        pytest.skip("openssl sem -rawin")
    assert r.returncode == 0
