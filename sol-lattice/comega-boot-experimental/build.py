import argparse
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
FLOPPY_SIZE = 1440 * 1024


def build(assembler, linker, objcopy, emulation):
    output = HERE / "build"
    output.mkdir(exist_ok=True)
    obj = output / "boot.o"
    linked = output / "boot-linked"
    sector = output / "boot.bin"
    image = output / "comega.img"
    subprocess.run([assembler, "--32", "-o", str(obj), str(HERE / "boot.S")], check=True)
    link = [linker, "-m", emulation, "-Ttext", "0x7c00", "-e", "start"]
    if emulation == "i386pe":
        link += ["--image-base", "0"]
    subprocess.run(link + ["-o", str(linked), str(obj)], check=True)
    subprocess.run([objcopy, "-O", "binary", "-j", ".text", str(linked), str(sector)], check=True)
    boot = sector.read_bytes()
    if len(boot) != 512 or boot[-2:] != b"\x55\xaa":
        raise ValueError("Expected a 512-byte boot sector with the BIOS signature")
    image.write_bytes(boot + bytes(FLOPPY_SIZE - len(boot)))
    print(f"Built {image}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--as", dest="assembler", default="as")
    parser.add_argument("--ld", dest="linker", default="ld")
    parser.add_argument("--objcopy", default="objcopy")
    parser.add_argument("--emulation", choices=("elf_i386", "i386pe"), default="elf_i386")
    args = parser.parse_args()
    for tool in (args.assembler, args.linker, args.objcopy):
        if not shutil.which(tool):
            parser.error(f"Required tool not found: {tool}")
    build(args.assembler, args.linker, args.objcopy, args.emulation)


if __name__ == "__main__":
    main()
