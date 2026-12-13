"""Encrypted copy of the data folder, so the data can live in this PUBLIC repo without anyone else reading it.

Every file of the data folder is stored as <name>.enc (AES-256, openssl) in the vault folder of the harvest-data branch.
The AES key (VAULT_KEY) is derived in the workflow from a repo secret, so only the workflow knows it. A copy of the AES key,
encrypted with the owner's RSA public key (harvest/vault_public.pem), is stored as key.rsa; only the owner's private key opens it.

    python -m harvest.vault pack   PLAIN_DIR VAULT_DIR        (env VAULT_KEY)
    python -m harvest.vault unpack VAULT_DIR PLAIN_DIR        (env VAULT_KEY, or --private-key owner.pem)
    python -m harvest.vault escrow VAULT_DIR                  (env VAULT_KEY: write key.rsa if missing)
"""
import hashlib, hmac, json, os, subprocess, sys
from pathlib import Path

PUB = Path(__file__).resolve().parent / "vault_public.pem"


def _enc(key, src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "100000", "-salt", "-pass", "env:_VK", "-in", str(src), "-out", str(dst)],
                   check=True, env={**os.environ, "_VK": key})


def _dec(key, src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", "100000", "-pass", "env:_VK", "-in", str(src), "-out", str(dst)],
                   check=True, env={**os.environ, "_VK": key})


def _mac(key, p):
    h = hmac.new(key.encode(), digestmod=hashlib.sha256)
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def pack(plain, vault, key):
    """Encrypt the files that changed since the last pack; remove vault files whose source is gone."""
    plain, vault = Path(plain), Path(vault); vault.mkdir(parents=True, exist_ok=True)
    mf = vault / "manifest.json"
    old = json.loads(mf.read_text()) if mf.exists() else {}
    new = {}
    for p in sorted(x for x in plain.rglob("*") if x.is_file()):
        rel = p.relative_to(plain).as_posix(); m = _mac(key, p); new[rel] = m
        if old.get(rel) != m or not (vault / (rel + ".enc")).exists(): _enc(key, p, vault / (rel + ".enc"))
    for rel in set(old) - set(new):
        (vault / (rel + ".enc")).unlink(missing_ok=True)
    mf.write_text(json.dumps(new, indent=0, sort_keys=True))


def unpack(vault, plain, key):
    vault, plain = Path(vault), Path(plain); plain.mkdir(parents=True, exist_ok=True)
    mf = vault / "manifest.json"
    if not mf.exists(): return 0
    rels = json.loads(mf.read_text())
    for rel in rels: _dec(key, vault / (rel + ".enc"), plain / rel)
    return len(rels)


def escrow(vault, key):
    """key.rsa = VAULT_KEY encrypted for the owner (RSA-OAEP)."""
    vault = Path(vault); vault.mkdir(parents=True, exist_ok=True); out = vault / "key.rsa"
    if out.exists(): return
    subprocess.run(["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", str(PUB), "-pkeyopt", "rsa_padding_mode:oaep", "-out", str(out)],
                   input=key.encode(), check=True)


def key_from_private(vault, pem):
    r = subprocess.run(["openssl", "pkeyutl", "-decrypt", "-inkey", pem, "-pkeyopt", "rsa_padding_mode:oaep", "-in", str(Path(vault) / "key.rsa")],
                       capture_output=True, check=True)
    return r.stdout.decode()


def main():
    cmd, a, b = (sys.argv[1:4] + [None, None, None])[:3]
    if "--private-key" in sys.argv: key = key_from_private(a, sys.argv[sys.argv.index("--private-key") + 1])
    else: key = os.environ.get("VAULT_KEY") or sys.exit("VAULT_KEY is not set")
    if cmd == "pack": pack(a, b, key)
    elif cmd == "unpack": print(f"unpacked {unpack(a, b, key)} files")
    elif cmd == "escrow": escrow(a, key)
    else: sys.exit(__doc__)


if __name__ == "__main__":
    main()
