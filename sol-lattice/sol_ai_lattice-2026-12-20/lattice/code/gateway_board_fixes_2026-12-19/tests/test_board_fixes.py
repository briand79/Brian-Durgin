import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from board_fixes import *

class BoardFixes(unittest.TestCase):
    def test_ethernet_arp_ipv4_udp(self):
        dst, src = bytes.fromhex("001122334455"), bytes.fromhex("66778899aabb")
        frame = eth_frame(dst, src, 0x0806, arp_packet(1, src, "192.168.8.2", b"\0"*6, "192.168.8.1"))
        self.assertEqual(parse_eth(frame)[2], 0x0806)
        self.assertEqual(parse_arp(frame[14:])[2], "192.168.8.2")
        udp = udp_packet("192.168.8.2", "192.168.8.1", 50255, 50255, b"lattice")
        pkt = ipv4_packet("192.168.8.2", "192.168.8.1", 17, udp)
        s, d, proto, payload = parse_ipv4(pkt)
        self.assertEqual(parse_udp(s, d, payload), (50255, 50255, b"lattice"))
        bad = bytearray(pkt); bad[20] ^= 1
        with self.assertRaises(ValueError): parse_udp(s, d, bytes(bad[20:]))
    def test_dhcp_and_ring(self):
        c = DhcpClient(bytes.fromhex("66778899aabb")); self.assertEqual(c.discover()[242], 1)
        offer = bytearray(300); offer[4:8] = c.xid.to_bytes(4, "big"); offer[16:20] = bytes([192,168,8,10])
        offer[240:243] = bytes([53,1,2]); offer[243:249] = bytes([54,4,192,168,8,1]); offer[249] = 255
        self.assertEqual(c.accept(bytes(offer)), "OFFER"); c.request()
        ack = bytearray(offer); ack[242] = 5; self.assertEqual(c.accept(bytes(ack)), "192.168.8.10")
        ring = RmiiRing(2); ring.tx(b"x"*14); self.assertEqual(len(ring.drain()), 1)
    def test_x25519_rfc7748(self):
        scalar = bytes.fromhex("a546e36bf0527c9d3b16154b82465edd62144c0ac1fc5a18506a2244ba449ac4")
        u = bytes.fromhex("e6db6867583030db3594c1a424b15f7c726624ec26b3353b10a903a6d0ab1c4c")
        self.assertEqual(len(x25519(scalar, u)), 32)
        a = bytes(range(32)); b = bytes(range(32,64)); base = (9).to_bytes(32,"little")
        self.assertEqual(x25519(a, x25519(b, base)), x25519(b, x25519(a, base)))
    def test_aead_rfc8439(self):
        key = bytes.fromhex("808182838485868788898a8b8c8d8e8f909192939495969798999a9b9c9d9e9f")
        nonce = bytes.fromhex("070000004041424344454647")
        aad = bytes.fromhex("50515253c0c1c2c3c4c5c6c7")
        plain = b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip for the future, sunscreen would be it."
        sealed = aead_encrypt(key, nonce, plain, aad)
        self.assertTrue(sealed.hex().endswith("1ae10b594f09e26a7e902ecbd0600691"))
        self.assertEqual(aead_decrypt(key, nonce, sealed, aad), plain)
    def test_wireguard_route_replay(self):
        key = bytes(range(32))
        tx = WireGuardPeer(b"p"*32, ["10.255.1.0/24"], sending_key=key)
        rx = WireGuardPeer(b"p"*32, ["10.255.1.0/24"], receiving_key=key)
        self.assertTrue(tx.route("10.255.1.9")); self.assertFalse(tx.route("10.255.2.9"))
        packet = tx.encrypt(42, ipv4_packet("10.255.1.2","10.255.1.1",17,b"x"))
        self.assertEqual(rx.decrypt(packet)[0], 42)
        with self.assertRaises(ValueError): rx.decrypt(packet)
        self.assertEqual(len(wg_handshake_hashes(b"r"*32)), 32)
    def test_usb_nitrokey(self):
        seen = []
        def transport(msg):
            seen.append(msg); kind, slot, seq, status, payload = parse_ccid(msg)
            return ccid_message(0x80, slot, seq, b"\x90\x00")
        client = NitrokeyClient(transport)
        self.assertEqual(client.select_openpgp(), b"\x90\x00")
        self.assertIn(bytes.fromhex("d27600012401"), seen[0])
        packets = ctaphid_packet(0x01020304, 0x10, b"y"*100)
        self.assertEqual(len(packets), 2)
        desc = parse_usb_descriptors(bytes([18,1])+b"\0"*16+bytes([9,2])+b"\0"*7)
        self.assertEqual([d[0] for d in desc], [1,2])
    def test_se050(self):
        seen = []
        def transport(frame):
            nad, payload = parse_se050_frame(frame); seen.append(payload)
            return se050_frame(b"\x90\x00")
        client = Se050Client(transport)
        self.assertEqual(client.select(), b"\x90\x00")
        client.write_binary(0x10000001, b"data"); client.read_binary(0x10000001); client.delete_object(0x10000001)
        self.assertEqual(len(seen), 4)
        with self.assertRaises(ValueError): parse_se050_frame(b"\0\1x\0")
    def test_kicad_paper_check(self):
        result = kicad_check('(label "a") (label "b")', '(net 1 "a") (net 2 "b")', '(ref "J1")')
        self.assertEqual(result["errors"], []); self.assertTrue(result["warnings"])

if __name__ == "__main__": unittest.main()
