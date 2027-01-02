import json
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

IMAGE = Path(__file__).resolve().parent / "build" / "comega.img"
TIMEOUT = 30


class Qemu:
    def __init__(self, executable, image):
        self.errors = tempfile.TemporaryFile(mode="w+t", encoding="utf-8")
        try:
            self.process = subprocess.Popen(
                [
                    executable, "-machine", "pc", "-accel", "tcg",
                    "-m", "16M", "-drive",
                    f"file={image},format=raw,if=floppy,readonly=on",
                    "-boot", "a", "-display", "none", "-monitor", "none",
                    "-serial", "none", "-qmp", "stdio", "-no-reboot",
                    "-no-shutdown",
                ],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=self.errors, text=True, encoding="utf-8", bufsize=1,
            )
        except OSError:
            self.errors.close()
            raise
        self.messages = queue.Queue()
        self.next_id = 0
        self.reader = threading.Thread(target=self._read_messages, daemon=True)
        self.reader.start()

    def _read_messages(self):
        for line in self.process.stdout:
            self.messages.put(line)
        self.messages.put(None)

    def _receive(self):
        try:
            line = self.messages.get(timeout=TIMEOUT)
        except queue.Empty as exc:
            raise RuntimeError("Timed out waiting for QEMU monitor") from exc
        if line is None:
            self.errors.seek(0)
            raise RuntimeError("QEMU exited: " + self.errors.read())
        return json.loads(line)

    def command(self, name, arguments=None):
        self.next_id += 1
        request = {"execute": name, "id": self.next_id}
        if arguments is not None:
            request["arguments"] = arguments
        self.process.stdin.write(json.dumps(request) + "\n")
        self.process.stdin.flush()
        while True:
            message = self._receive()
            if message.get("id") != self.next_id:
                continue
            if "error" in message:
                raise RuntimeError(f"QEMU {name}: {message['error']}")
            return message["return"]

    def start(self):
        if "QMP" not in self._receive():
            raise RuntimeError("QEMU did not provide a QMP greeting")
        self.command("qmp_capabilities")

    def screen(self):
        dump = self.command(
            "human-monitor-command",
            {"command-line": "xp /2000hx 0xb8000"},
        )
        words = []
        for line in dump.splitlines():
            if ":" in line:
                words.extend(re.findall(r"0x([0-9a-fA-F]{4})\b", line.split(":", 1)[1]))
        if len(words) != 2000:
            raise RuntimeError(f"Unexpected VGA memory dump: {len(words)} words")
        return "".join(chr(int(word, 16) & 0xff) for word in words)

    def wait_screen(self, predicate, description):
        deadline = time.monotonic() + TIMEOUT
        while time.monotonic() < deadline:
            screen = self.screen()
            if predicate(screen):
                return
            time.sleep(0.1)
        raise RuntimeError(f"Timed out waiting for {description}; screen: {screen!r}")

    def type_keys(self, keys):
        for key in keys:
            self.command(
                "send-key",
                {"keys": [{"type": "qcode", "data": key}], "hold-time": 20},
            )
            time.sleep(0.06)

    def close(self):
        self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=5)
        self.reader.join(timeout=5)
        self.process.stdin.close()
        self.process.stdout.close()
        self.errors.close()


def main():
    executable = shutil.which("qemu-system-i386")
    if not executable:
        raise SystemExit("qemu-system-i386 is required for the BIOS boot check")
    if not IMAGE.is_file():
        raise SystemExit("Build the boot image with build.py first")
    qemu = Qemu(executable, IMAGE)
    try:
        qemu.start()
        qemu.wait_screen(
            lambda screen: "C Omega boot prototype" in screen and "comega> " in screen,
            "the boot prompt",
        )
        qemu.type_keys(["h", "e", "l", "x", "backspace", "p", "ret"])
        qemu.wait_screen(lambda screen: "help about clear halt" in screen, "help output")
        qemu.type_keys(["a", "b", "o", "u", "t", "ret"])
        qemu.wait_screen(lambda screen: "no lattice core or hardware control" in screen, "about output")
        qemu.type_keys(["x", "ret"])
        qemu.wait_screen(lambda screen: "Unknown command. Type help." in screen, "unknown command")
        qemu.type_keys(["c", "l", "e", "a", "r", "ret"])
        qemu.wait_screen(
            lambda screen: "comega> " in screen and "Unknown command." not in screen,
            "a cleared screen",
        )
        qemu.type_keys(["h", "a", "l", "t", "ret"])
        qemu.wait_screen(lambda screen: "Halted." in screen, "halt output")
        print("BIOS boot, keyboard commands, screen clearing, and halt verified in QEMU")
    finally:
        qemu.close()


if __name__ == "__main__":
    main()
