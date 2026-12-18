"""Re-encrypt the opened data folder for the export key (harvest/export_public.pem; its private key is kept outside GitHub),
so the data can be moved to a private place (private repo / Drive) by hand.
    python -m harvest.export PLAIN_DIR OUT.bin
Format: b"AH1" + len(wrapped key, 2 bytes) + RSA-OAEP(SHA-256) wrapped AES key + 12-byte nonce + AES-256-GCM(tar.gz).
"""
import io, os, sys, tarfile
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as t:
    for f in sorted(src.rglob("*")):
        if f.is_file(): t.add(f, arcname=str(f.relative_to(src)))
key, nonce = AESGCM.generate_key(256), os.urandom(12)
wrapped = serialization.load_pem_public_key((Path(__file__).parent / "export_public.pem").read_bytes()).encrypt(key, OAEP)
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_bytes(b"AH1" + len(wrapped).to_bytes(2, "big") + wrapped + nonce + AESGCM(key).encrypt(nonce, buf.getvalue(), None))
print("export written:", dst.stat().st_size, "bytes")
