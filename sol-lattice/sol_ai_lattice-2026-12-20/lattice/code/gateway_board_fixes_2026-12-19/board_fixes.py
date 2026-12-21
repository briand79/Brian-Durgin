import hashlib, hmac, ipaddress, re, struct
from dataclasses import dataclass, field

def csum(data):
    if len(data) % 2: data += b"\0"
    s = sum(struct.unpack(">%dH" % (len(data)//2), data))
    while s >> 16: s = (s & 0xffff) + (s >> 16)
    return (~s) & 0xffff

def eth_frame(dst, src, ethertype, payload):
    if len(dst) != 6 or len(src) != 6: raise ValueError("mac length")
    if len(payload) > 1500: raise ValueError("mtu")
    return dst + src + struct.pack(">H", ethertype) + payload

def parse_eth(frame):
    if len(frame) < 14: raise ValueError("short frame")
    return frame[:6], frame[6:12], struct.unpack(">H", frame[12:14])[0], frame[14:]

def arp_packet(oper, sha, spa, tha, tpa):
    return struct.pack(">HHBBH", 1, 0x0800, 6, 4, oper) + sha + ipaddress.IPv4Address(spa).packed + tha + ipaddress.IPv4Address(tpa).packed

def parse_arp(p):
    if len(p) < 28: raise ValueError("short arp")
    htype, ptype, hlen, plen, oper = struct.unpack(">HHBBH", p[:8])
    if (htype, ptype, hlen, plen) != (1, 0x0800, 6, 4): raise ValueError("arp type")
    return oper, p[8:14], str(ipaddress.IPv4Address(p[14:18])), p[18:24], str(ipaddress.IPv4Address(p[24:28]))

def ipv4_packet(src, dst, proto, payload, ident=1, ttl=64):
    total = 20 + len(payload)
    hdr = struct.pack(">BBHHHBBH4s4s", 0x45, 0, total, ident, 0x4000, ttl, proto, 0,
                      ipaddress.IPv4Address(src).packed, ipaddress.IPv4Address(dst).packed)
    hdr = hdr[:10] + struct.pack(">H", csum(hdr)) + hdr[12:]
    return hdr + payload

def parse_ipv4(p):
    if len(p) < 20 or p[0] != 0x45: raise ValueError("ipv4 header")
    total = struct.unpack(">H", p[2:4])[0]
    if total > len(p) or csum(p[:20]) != 0: raise ValueError("ipv4 checksum/length")
    return str(ipaddress.IPv4Address(p[12:16])), str(ipaddress.IPv4Address(p[16:20])), p[9], p[20:total]

def udp_packet(src_ip, dst_ip, sport, dport, payload):
    length = 8 + len(payload)
    pseudo = ipaddress.IPv4Address(src_ip).packed + ipaddress.IPv4Address(dst_ip).packed + struct.pack(">BBH", 0, 17, length)
    hdr = struct.pack(">HHHH", sport, dport, length, 0)
    chk = csum(pseudo + hdr + payload) or 0xffff
    return struct.pack(">HHHH", sport, dport, length, chk) + payload

def parse_udp(src_ip, dst_ip, p):
    if len(p) < 8: raise ValueError("short udp")
    sport, dport, length, chk = struct.unpack(">HHHH", p[:8])
    if length > len(p): raise ValueError("udp length")
    pseudo = ipaddress.IPv4Address(src_ip).packed + ipaddress.IPv4Address(dst_ip).packed + struct.pack(">BBH", 0, 17, length)
    if chk and csum(pseudo + p[:length]) != 0: raise ValueError("udp checksum")
    return sport, dport, p[8:length]

@dataclass
class DhcpClient:
    mac: bytes
    state: str = "INIT"
    xid: int = 0x534f4c31
    offered: str = ""
    server: str = ""
    def discover(self):
        self.state = "SELECTING"; return self._msg(1, "0.0.0.0")
    def request(self):
        if self.state != "SELECTING": raise ValueError("dhcp state")
        self.state = "REQUESTING"; return self._msg(3, self.offered, self.server)
    def _msg(self, kind, requested, server=""):
        p = struct.pack(">BBBBIHH", 1, 1, 6, 0, self.xid, 0, 0x8000) + b"\0"*16 + self.mac + b"\0"*10 + b"\0"*192 + struct.pack(">I", 0x63825363)
        p += bytes([53, 1, kind])
        if requested != "0.0.0.0": p += bytes([50, 4]) + ipaddress.IPv4Address(requested).packed
        if server: p += bytes([54, 4]) + ipaddress.IPv4Address(server).packed
        return p + b"\xff"
    def accept(self, p):
        if len(p) < 240 or struct.unpack(">I", p[4:8])[0] != self.xid: raise ValueError("dhcp xid")
        opts, i = {}, 240
        while i < len(p) and p[i] != 255:
            code, ln = p[i], p[i+1]; opts[code] = p[i+2:i+2+ln]; i += 2 + ln
        kind = opts.get(53, b"\0")[0]
        yiaddr = str(ipaddress.IPv4Address(p[16:20]))
        if kind == 2: self.offered, self.server = yiaddr, str(ipaddress.IPv4Address(opts[54])); return "OFFER"
        if kind == 5 and self.state == "REQUESTING": self.state = "BOUND"; return yiaddr
        raise ValueError("dhcp message")

@dataclass
class RmiiRing:
    capacity: int = 8
    slots: list = field(default_factory=list)
    def tx(self, frame):
        if len(self.slots) >= self.capacity: raise BufferError("ring full")
        if not 14 <= len(frame) <= 1514: raise ValueError("frame size")
        self.slots.append(frame)
    def drain(self):
        out, self.slots = self.slots, []; return out

def x25519(scalar_bytes, u_bytes):
    p = 2**255 - 19
    k = bytearray(scalar_bytes); k[0] &= 248; k[31] &= 127; k[31] |= 64
    n = int.from_bytes(k, "little"); x1 = int.from_bytes(u_bytes, "little") & ((1 << 255) - 1)
    x2, z2, x3, z3, swap = 1, 0, x1, 1, 0
    for t in range(254, -1, -1):
        bit = (n >> t) & 1; swap ^= bit
        if swap: x2, x3, z2, z3 = x3, x2, z3, z2
        swap = bit
        a, aa, b, bb = (x2+z2) % p, pow(x2+z2, 2, p), (x2-z2) % p, pow(x2-z2, 2, p)
        e = (aa-bb) % p; c, d = (x3+z3) % p, (x3-z3) % p
        da, cb = d*a % p, c*b % p
        x3, z3 = pow(da+cb, 2, p), x1*pow(da-cb, 2, p) % p
        x2, z2 = aa*bb % p, e*(aa+121665*e) % p
    if swap: x2, x3, z2, z3 = x3, x2, z3, z2
    return (x2 * pow(z2, p-2, p) % p).to_bytes(32, "little")

def chacha_block(key, counter, nonce):
    const = b"expand 32-byte k"
    state = list(struct.unpack("<4I", const) + struct.unpack("<8I", key) + (counter,) + struct.unpack("<3I", nonce))
    work = state[:]
    def qr(a,b,c,d):
        work[a] = (work[a]+work[b]) & 0xffffffff; work[d] ^= work[a]; work[d] = ((work[d]<<16)|(work[d]>>16)) & 0xffffffff
        work[c] = (work[c]+work[d]) & 0xffffffff; work[b] ^= work[c]; work[b] = ((work[b]<<12)|(work[b]>>20)) & 0xffffffff
        work[a] = (work[a]+work[b]) & 0xffffffff; work[d] ^= work[a]; work[d] = ((work[d]<<8)|(work[d]>>24)) & 0xffffffff
        work[c] = (work[c]+work[d]) & 0xffffffff; work[b] ^= work[c]; work[b] = ((work[b]<<7)|(work[b]>>25)) & 0xffffffff
    for _ in range(10):
        qr(0,4,8,12); qr(1,5,9,13); qr(2,6,10,14); qr(3,7,11,15)
        qr(0,5,10,15); qr(1,6,11,12); qr(2,7,8,13); qr(3,4,9,14)
    return struct.pack("<16I", *[((work[i]+state[i]) & 0xffffffff) for i in range(16)])

def chacha20(key, nonce, data, counter=1):
    out = bytearray()
    for i in range(0, len(data), 64):
        block = chacha_block(key, counter, nonce); counter += 1
        out += bytes(a ^ b for a, b in zip(data[i:i+64], block))
    return bytes(out)

def poly1305(key, data):
    r = int.from_bytes(key[:16], "little") & 0x0ffffffc0ffffffc0ffffffc0fffffff
    s = int.from_bytes(key[16:], "little"); acc = 0; p = (1 << 130) - 5
    for i in range(0, len(data), 16):
        chunk = data[i:i+16]
        acc = ((acc + int.from_bytes(chunk, "little") + (1 << (8*len(chunk)))) * r) % p
    return ((acc + s) & ((1 << 128)-1)).to_bytes(16, "little")

def aead_encrypt(key, nonce, plaintext, aad=b""):
    poly_key = chacha_block(key, 0, nonce)[:32]
    cipher = chacha20(key, nonce, plaintext, 1)
    mac_data = aad + b"\0" * ((16-len(aad)%16)%16) + cipher + b"\0" * ((16-len(cipher)%16)%16) + struct.pack("<QQ", len(aad), len(cipher))
    return cipher + poly1305(poly_key, mac_data)

def aead_decrypt(key, nonce, data, aad=b""):
    if len(data) < 16: raise ValueError("short aead")
    cipher, tag = data[:-16], data[-16:]
    poly_key = chacha_block(key, 0, nonce)[:32]
    mac_data = aad + b"\0" * ((16-len(aad)%16)%16) + cipher + b"\0" * ((16-len(cipher)%16)%16) + struct.pack("<QQ", len(aad), len(cipher))
    if not hmac.compare_digest(tag, poly1305(poly_key, mac_data)): raise ValueError("aead tag")
    return chacha20(key, nonce, cipher, 1)

@dataclass
class WireGuardPeer:
    public_key: bytes
    allowed: list
    sending_key: bytes = b""
    receiving_key: bytes = b""
    counter: int = 0
    replay_high: int = -1
    replay_bits: int = 0
    def route(self, ip):
        addr = ipaddress.IPv4Address(ip)
        return any(addr in ipaddress.IPv4Network(n) for n in self.allowed)
    def encrypt(self, receiver_index, packet):
        if len(self.sending_key) != 32: raise ValueError("key USER_SUPPLY")
        nonce = b"\0"*4 + struct.pack("<Q", self.counter)
        body = aead_encrypt(self.sending_key, nonce, packet)
        header = struct.pack("<IIQ", 4, receiver_index, self.counter); self.counter += 1
        return header + body
    def decrypt(self, data):
        if len(data) < 32: raise ValueError("short wg")
        kind, index, counter = struct.unpack("<IIQ", data[:16])
        if kind != 4: raise ValueError("wg type")
        if counter <= self.replay_high - 2048: raise ValueError("replay old")
        if counter <= self.replay_high and (self.replay_bits >> (self.replay_high-counter)) & 1: raise ValueError("replay")
        nonce = b"\0"*4 + struct.pack("<Q", counter)
        plain = aead_decrypt(self.receiving_key, nonce, data[16:])
        if counter > self.replay_high:
            shift = counter - self.replay_high
            self.replay_bits = ((self.replay_bits << shift) | 1) & ((1 << 2048)-1) if shift < 2048 else 1
            self.replay_high = counter
        else:
            self.replay_bits |= 1 << (self.replay_high-counter)
        return index, plain

def wg_handshake_hashes(responder_public):
    h = hashlib.blake2s(b"Noise_IKpsk2_25519_ChaChaPoly_BLAKE2s", digest_size=32).digest()
    h = hashlib.blake2s(h + b"WireGuard v1 zx2c4 Jason@zx2c4.com", digest_size=32).digest()
    return hashlib.blake2s(h + responder_public, digest_size=32).digest()

def apdu(cla, ins, p1, p2, data=b"", le=None):
    out = bytes([cla, ins, p1, p2])
    if data:
        if len(data) > 255: raise ValueError("apdu data")
        out += bytes([len(data)]) + data
    if le is not None: out += bytes([le & 0xff])
    return out

def ccid_message(kind, slot, seq, payload=b"", param=0):
    return struct.pack("<IBBBB", len(payload), kind, slot, seq, param) + b"\0\0" + payload

def parse_ccid(data):
    if len(data) < 10: raise ValueError("short ccid")
    length, kind, slot, seq, status = struct.unpack("<IBBBB", data[:8])
    if len(data) < 10+length: raise ValueError("ccid length")
    return kind, slot, seq, status, data[10:10+length]

def ctaphid_packet(cid, cmd, payload):
    if len(payload) > 7609: raise ValueError("ctaphid size")
    first = struct.pack(">IBH", cid, cmd | 0x80, len(payload)) + payload[:57]
    packets, rest, seq = [first], payload[57:], 0
    while rest:
        packets.append(struct.pack(">IB", cid, seq) + rest[:59]); rest, seq = rest[59:], seq+1
    return packets

def parse_usb_descriptors(data):
    out, i = [], 0
    while i + 2 <= len(data):
        ln, kind = data[i], data[i+1]
        if ln < 2 or i+ln > len(data): raise ValueError("usb descriptor")
        out.append((kind, data[i:i+ln])); i += ln
    return out

class NitrokeyClient:
    def __init__(self, transport): self.transport = transport; self.seq = 0
    def exchange(self, command):
        msg = ccid_message(0x6f, 0, self.seq, command); self.seq = (self.seq+1) & 0xff
        kind, slot, seq, status, payload = parse_ccid(self.transport(msg))
        if kind != 0x80 or status & 0xc0: raise ValueError("ccid status")
        return payload
    def select_openpgp(self): return self.exchange(apdu(0, 0xa4, 4, 0, bytes.fromhex("d27600012401"), 0))
    def get_data(self, tag): return self.exchange(apdu(0, 0xca, tag >> 8, tag & 0xff, le=0))

def se050_frame(payload, nad=0):
    if len(payload) > 254: raise ValueError("se050 frame")
    body = bytes([nad, len(payload)]) + payload
    return body + bytes([sum(body) & 0xff])

def parse_se050_frame(frame):
    if len(frame) < 3 or frame[1] != len(frame)-3 or (sum(frame[:-1]) & 0xff) != frame[-1]: raise ValueError("se050 frame check")
    return frame[0], frame[2:-1]

class Se050Client:
    def __init__(self, transport): self.transport = transport
    def exchange(self, command):
        nad, payload = parse_se050_frame(self.transport(se050_frame(command)))
        return payload
    def select(self): return self.exchange(apdu(0, 0xa4, 4, 0, bytes.fromhex("a0000003965453000000010300000000"), 0))
    def write_binary(self, object_id, data, policy=b""):
        body = struct.pack(">I", object_id) + policy + data
        return self.exchange(apdu(0x80, 0x01, 0x41, 0x0b, body))
    def read_binary(self, object_id):
        return self.exchange(apdu(0x80, 0x02, 0x41, 0x0b, struct.pack(">I", object_id), 0))
    def delete_object(self, object_id):
        return self.exchange(apdu(0x80, 0x04, 0x41, 0x0b, struct.pack(">I", object_id)))
    def get_random(self, count):
        if not 1 <= count <= 255: raise ValueError("random count")
        return self.exchange(apdu(0x80, 0x02, 0x00, 0x37, bytes([count]), 0))

def kicad_check(schematic, pcb, netlist):
    labels = re.findall(r'\(label "([^"]+)"', schematic)
    nets = re.findall(r'\(net \d+ "([^"]+)"\)', pcb)
    errors, warnings = [], []
    if len(labels) != len(set(labels)): errors.append("duplicate schematic labels")
    missing = sorted(set(labels) - set(nets)); extra = sorted(set(nets) - set(labels))
    if missing: errors.append("labels missing in pcb: " + ",".join(missing))
    if extra: warnings.append("pcb nets without labels: " + ",".join(extra))
    if "(symbol" not in schematic: warnings.append("no symbols: ERC cannot prove pin electrical types")
    if "(segment" not in pcb and "(via" not in pcb: warnings.append("no routing: DRC cannot prove connectivity/clearance")
    if "(footprint" not in pcb: warnings.append("no footprints: DRC cannot prove pad clearance")
    refs = re.findall(r'\(ref "([^"]+)"\)', netlist)
    if len(refs) != len(set(refs)): errors.append("duplicate netlist refs")
    return {"labels": len(labels), "pcb_nets": len(nets), "errors": errors, "warnings": warnings,
            "erc": "PAPER_CHECK_ONLY", "drc": "PAPER_CHECK_ONLY"}
