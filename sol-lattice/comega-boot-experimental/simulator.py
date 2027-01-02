import sys
from collections import deque
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INTR, UC_MODE_16
from unicorn.x86_const import UC_X86_REG_AX

IMAGE = Path(__file__).resolve().parent / "build" / "comega.img"


def run(image, read_key, write_text, limit=1_000_000):
    if len(image) < 512 or image[510:512] != b"\x55\xaa":
        raise ValueError("Invalid BIOS boot sector")
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 1024 * 1024)
    cpu.mem_write(0x7c00, image[:512])
    halted = False

    def interrupt(uc, number, _):
        ax = uc.reg_read(UC_X86_REG_AX)
        if number == 0x10 and ax >> 8 == 0x0e:
            write_text(chr(ax & 0xff))
        elif number == 0x10 and ax == 3:
            write_text("\x1b[2J\x1b[H")
        elif number == 0x16 and ax >> 8 == 0:
            key = read_key()
            if not isinstance(key, int) or not 0 <= key <= 255:
                raise ValueError("Keyboard input must be a byte")
            uc.reg_write(UC_X86_REG_AX, key)
        else:
            raise RuntimeError(f"Unsupported BIOS interrupt {number:#x}, AX={ax:#x}")

    def instruction(uc, address, _size, _):
        nonlocal halted
        if bytes(uc.mem_read(address, 1)) == b"\xf4":
            halted = True
            uc.emu_stop()

    cpu.hook_add(UC_HOOK_INTR, interrupt)
    cpu.hook_add(UC_HOOK_CODE, instruction)
    cpu.emu_start(0x7c00, 0x100000, count=limit)
    if not halted:
        raise RuntimeError("Instruction limit reached before halt")


def main():
    keys = deque()

    def read_key():
        if not keys:
            line = sys.stdin.readline()
            if not line:
                raise EOFError("Input ended before the halt command")
            keys.extend(line.rstrip("\r\n").encode("ascii") + b"\r")
        return keys.popleft()

    def write_text(text):
        print(text, end="", flush=True)

    run(IMAGE.read_bytes(), read_key, write_text)


if __name__ == "__main__":
    main()
