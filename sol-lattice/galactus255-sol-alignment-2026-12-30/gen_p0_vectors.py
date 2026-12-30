import sys, struct, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sol_lattice_wire_codec as wc

OUT = Path(__file__).resolve().parents[1] / "tb" / "vec" / "p0"
OUT.mkdir(parents=True, exist_ok=True)
KEY = hashlib.sha256(b"G255-TEST-aead-key").digest()
NOW = 100000
DECL = 0x80
PAY = bytes((j ^ 0x5A) & 0xFF for j in range(4))

def raw_plain(src, dst, seq, nonce, flags=0):
    body = struct.pack(">BBIIHI", src, dst, seq, nonce, 30, NOW) + bytes([DECL]) + PAY
    return b"G255" + bytes([1, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body)) + body

pk = {}
pk["plain_src255_dst250"] = wc.encode_plaintext(255, 250, 1, 0x1001, 30, NOW, DECL, PAY)
pk["plain_src20_dst255"] = wc.encode_plaintext(20, 255, 1, 0x1002, 30, NOW, DECL, PAY)
pk["plain_src255_dst255"] = wc.encode_plaintext(255, 255, 2, 0x1003, 30, NOW, DECL, PAY)
pk["plain_allstop_to250"] = wc.encode_plaintext(30, 250, 1, 0x1004, 30, NOW, DECL, b"", all_stop=True)
pk["plain_flag_b3"] = raw_plain(20, 250, 9, 0x1005, flags=0x08)
pk["plain_src0_dst250"] = raw_plain(0, 250, 9, 0x1006)
pk["plain_src20_dst0"] = raw_plain(20, 0, 9, 0x1007)
pk["plain_allstop_dst0"] = raw_plain(30, 0, 9, 0x1008, flags=0x04)
pk["aead_src20_dst250"] = wc.encode_aead(KEY, (1).to_bytes(12, "big"), 20, 250, 1, 0x2001, 30, NOW, DECL, PAY)
pk["aead_src255_dst250"] = wc.encode_aead(KEY, (2).to_bytes(12, "big"), 255, 250, 1, 0x2002, 30, NOW, DECL, PAY)
pk["aead_src20_dst255"] = wc.encode_aead(KEY, (3).to_bytes(12, "big"), 20, 255, 2, 0x2003, 30, NOW, DECL, PAY)
pk["aead_allstop"] = wc.encode_aead(KEY, (4).to_bytes(12, "big"), 30, 250, 1, 0x2004, 30, NOW, DECL, b"", all_stop=True)
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
def raw_aead(src, dst, n, seq, nonce):
    body = struct.pack(">BBIIHI", src, dst, seq, nonce, 30, NOW) + bytes([DECL]) + PAY
    hdr = b"G255" + bytes([1, 1]) + struct.pack(">H", 0) + struct.pack(">I", 12 + len(body) + 16)
    an = n.to_bytes(12, "big")
    return hdr + an + ChaCha20Poly1305(KEY).encrypt(an, body, hdr)
pk["aead_src0"] = raw_aead(0, 250, 5, 9, 0x2005)
pk["aead_dst0"] = raw_aead(20, 0, 6, 9, 0x2006)
t = bytearray(wc.encode_aead(KEY, (7).to_bytes(12, "big"), 20, 250, 5, 0x2007, 30, NOW, DECL, PAY))
t[30] ^= 1
pk["aead_tampered"] = bytes(t)
lines = []
for name, data in pk.items():
    (OUT / (name + ".hex")).write_text("\n".join("%02x" % b for b in data) + "\n")
    lines.append("%s %d" % (name, len(data)))
(OUT / "manifest.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
