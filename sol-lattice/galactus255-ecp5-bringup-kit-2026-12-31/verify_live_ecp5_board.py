import argparse
import socket
import struct
import sys
import time

CHIP_ID = 0x47323535
VERSION = 0x00020000
NODE = 250
SOL0_REFUSAL = 0x15
ALL_STOP_VERDICT = 0x01
FLAG_AEAD = 0x01
FLAG_ALL_STOP = 0x04
REG_ID = 0x00
REG_VERSION = 0x01
REG_NODE = 0x02
REG_STATUS = 0x03
REG_OPER = 0x05
REG_ENV_LAST = 0x50
REG_ENV_REF = 0x52
STATUS_ALL_STOP_BIT = 3
STATUS_SEALED_BIT = 17
OPER_SEALED_BIT = 1
UDP_PORT = 50255
UDP_QUERY = b"G255Q"
DECL = 0x80
NOW_S = 100000
TTL_S = 30


class VerifyError(RuntimeError):
    pass


def build_envelope(src, dst, seq, nonce, flags, effects=DECL, payload=b""):
    body = struct.pack(">BBIIHI", src, dst, seq, nonce, TTL_S, NOW_S) + bytes([effects]) + payload
    return b"G255" + bytes([1, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body)) + body


def parse_envelope(dgram):
    if len(dgram) < 29:
        raise VerifyError("envelope shorter than 29 bytes")
    if dgram[0:4] != b"G255":
        raise VerifyError("bad envelope magic")
    flags = dgram[5]
    src = dgram[12]
    dst = dgram[13]
    return flags, src, dst


class MockBoard:
    def __init__(self):
        self.regs = {
            REG_ID: CHIP_ID,
            REG_VERSION: VERSION,
            REG_NODE: NODE,
            REG_STATUS: 1 << STATUS_SEALED_BIT,
            REG_OPER: 1 << OPER_SEALED_BIT,
            REG_ENV_LAST: 0,
            REG_ENV_REF: 0,
        }
        self.all_stop = 0
        self.sealed = 1

    def read_reg(self, addr):
        if addr not in self.regs:
            raise VerifyError("mock register 0x%02X is not mapped" % addr)
        return self.regs[addr]

    def write_reg(self, addr, value):
        raise VerifyError("mock write to 0x%02X is unused" % addr)

    def inject(self, dgram):
        flags, src, dst = parse_envelope(dgram)
        if src == 0 or dst == 0:
            self.regs[REG_ENV_LAST] = (dst << 16) | (src << 8) | SOL0_REFUSAL
            self.regs[REG_ENV_REF] = self.regs[REG_ENV_REF] + 1
            return SOL0_REFUSAL
        if flags & FLAG_ALL_STOP:
            self.all_stop = 1
            self.regs[REG_STATUS] = self.regs[REG_STATUS] | (1 << STATUS_ALL_STOP_BIT)
            self.regs[REG_ENV_LAST] = (dst << 16) | (src << 8) | ALL_STOP_VERDICT
            return ALL_STOP_VERDICT
        self.regs[REG_ENV_LAST] = (dst << 16) | (src << 8) | 0x00
        return 0x00

    def status_blob(self):
        return b"G255" + struct.pack(
            ">IIIIBB",
            self.regs[REG_ID],
            self.regs[REG_VERSION],
            self.regs[REG_NODE],
            self.regs[REG_STATUS],
            self.all_stop,
            self.sealed,
        ) + struct.pack(">I", self.regs[REG_ENV_LAST])


class MockTransport:
    def __init__(self):
        self.board = MockBoard()

    def read_reg(self, addr):
        return self.board.read_reg(addr)

    def inject(self, dgram):
        return self.board.inject(dgram)

    def close(self):
        return None


class SerialTransport:
    def __init__(self, port, baudrate, timeout):
        try:
            import serial
        except ImportError:
            raise VerifyError("pyserial is required for --mode serial")
        self.ser = serial.Serial(port=port, baudrate=baudrate, timeout=timeout)
        self.timeout = timeout

    def write_reg(self, addr, value):
        pkt = b"W" + bytes([addr]) + struct.pack(">I", value)
        self.ser.write(pkt)
        ack = self.ser.read(1)
        if ack != b"K":
            raise VerifyError("UART write ack failed at 0x%02X" % addr)

    def read_reg(self, addr):
        self.ser.write(b"R" + bytes([addr]))
        raw = self.ser.read(4)
        if len(raw) != 4:
            raise VerifyError("UART read timeout at 0x%02X" % addr)
        return struct.unpack(">I", raw)[0]

    def inject(self, dgram):
        raise VerifyError("Hardened v2 envelopes enter on JP8 or a UDP-50255 bridge, not the UART register port")

    def close(self):
        self.ser.close()


class UdpTransport:
    def __init__(self, host, port, timeout):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.settimeout(timeout)

    def query(self):
        self.sock.sendto(UDP_QUERY, (self.host, self.port))
        data, _addr = self.sock.recvfrom(2048)
        if len(data) < 26 or data[0:4] != b"G255":
            raise VerifyError("UDP status reply is malformed")
        chip_id, version, node, status, all_stop, sealed = struct.unpack(">IIIIBB", data[4:22])
        env_last = struct.unpack(">I", data[22:26])[0]
        return {
            "id": chip_id,
            "version": version,
            "node": node,
            "status": status,
            "all_stop": all_stop,
            "sealed": sealed,
            "env_last": env_last,
        }

    def read_reg(self, addr):
        snap = self.query()
        mapping = {
            REG_ID: snap["id"],
            REG_VERSION: snap["version"],
            REG_NODE: snap["node"],
            REG_STATUS: snap["status"],
            REG_OPER: (1 << OPER_SEALED_BIT) if snap["sealed"] else 0,
            REG_ENV_LAST: snap["env_last"],
        }
        if addr not in mapping:
            raise VerifyError("UDP snapshot has no register 0x%02X" % addr)
        return mapping[addr]

    def inject(self, dgram):
        self.sock.sendto(dgram, (self.host, self.port))
        time.sleep(0.05)
        snap = self.query()
        return snap["env_last"] & 0xFF

    def close(self):
        self.sock.close()


class DryRunUdpServer:
    def __init__(self, host, port):
        self.board = MockBoard()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((host, port))
        self.sock.settimeout(0.2)
        self.host, self.port = self.sock.getsockname()
        self.running = True

    def serve_once(self):
        try:
            data, addr = self.sock.recvfrom(2048)
        except socket.timeout:
            return
        if data == UDP_QUERY:
            self.sock.sendto(self.board.status_blob(), addr)
            return
        if data[0:4] == b"G255":
            self.board.inject(data)
            self.sock.sendto(self.board.status_blob(), addr)

    def close(self):
        self.running = False
        self.sock.close()


def sealed_from_regs(status, oper):
    return bool((status >> STATUS_SEALED_BIT) & 1) or bool((oper >> OPER_SEALED_BIT) & 1)


def all_stop_from_status(status):
    return (status >> STATUS_ALL_STOP_BIT) & 1


def check(name, ok, observed):
    mark = "PASS" if ok else "FAIL"
    print("%s %s observed=%s" % (mark, name, observed))
    return bool(ok)


def run_checks(transport, inject_transport):
    results = []
    chip_id = transport.read_reg(REG_ID)
    version = transport.read_reg(REG_VERSION)
    node = transport.read_reg(REG_NODE)
    status = transport.read_reg(REG_STATUS)
    oper = transport.read_reg(REG_OPER)
    results.append(check("chip_id", chip_id == CHIP_ID, "0x%08X" % chip_id))
    results.append(check("version", version == VERSION, "0x%08X" % version))
    results.append(check("node", node == NODE, str(node)))
    sealed = sealed_from_regs(status, oper)
    results.append(check("key_store_sealed", sealed, "status=0x%08X oper=0x%08X" % (status, oper)))
    sol0 = build_envelope(0, NODE, 1, 1, FLAG_AEAD)
    inject_transport.inject(sol0)
    env_last = transport.read_reg(REG_ENV_LAST)
    code = env_last & 0xFF
    results.append(check("sol0_refusal", code == SOL0_REFUSAL, "0x%02X" % code))
    stop = build_envelope(20, NODE, 2, 2, FLAG_AEAD | FLAG_ALL_STOP)
    inject_transport.inject(stop)
    status_after = transport.read_reg(REG_STATUS)
    stop_bit = all_stop_from_status(status_after)
    results.append(check("all_stop_flag_bit2", stop_bit == 1, "all_stop_o=%d status=0x%08X" % (stop_bit, status_after)))
    return all(results)


def run_dry_run():
    transport = MockTransport()
    try:
        return run_checks(transport, transport)
    finally:
        transport.close()


def run_serial(port, baud, timeout, udp_host, udp_port):
    uart = SerialTransport(port, baud, timeout)
    udp = UdpTransport(udp_host, udp_port, timeout)
    try:
        return run_checks(uart, udp)
    finally:
        uart.close()
        udp.close()


def run_udp(host, port, timeout):
    udp = UdpTransport(host, port, timeout)
    try:
        return run_checks(udp, udp)
    finally:
        udp.close()


def parse_args(argv):
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--mode", choices=("dry-run", "serial", "udp"), required=True)
    parser.add_argument("--port", default="")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--udp-host", default="127.0.0.1")
    parser.add_argument("--udp-port", type=int, default=UDP_PORT)
    parser.add_argument("--timeout", type=float, default=2.0)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        if args.mode == "dry-run":
            ok = run_dry_run()
        elif args.mode == "serial":
            if not args.port:
                raise VerifyError("--port is required for --mode serial")
            ok = run_serial(args.port, args.baud, args.timeout, args.udp_host, args.udp_port)
        else:
            ok = run_udp(args.udp_host, args.udp_port, args.timeout)
    except (VerifyError, OSError, socket.timeout) as exc:
        print("FAIL %s" % exc)
        return 1
    if ok:
        print("PASS bring-up verification")
        return 0
    print("FAIL bring-up verification")
    return 1


if __name__ == "__main__":
    sys.exit(main())
