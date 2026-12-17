CC ?= gcc
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -Iinclude -Ibootloader
host-check:
	$(CC) $(CFLAGS) -c src/bsp.c -o /tmp/bsp.o
	$(CC) $(CFLAGS) -c src/startup_stm32h753.c -o /tmp/startup.o
	$(CC) $(CFLAGS) -c bootloader/bootloader.c -o /tmp/bootloader.o
	@echo "host-check OK (skeleton compiles; no hardware, nothing flashed)"
