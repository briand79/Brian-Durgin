CC = gcc
SANITIZERS ?= address,undefined
SANITIZER_FLAGS = $(if $(strip $(SANITIZERS)),-fsanitize=$(SANITIZERS) -fno-sanitize-recover=all,)

all: build/test_rank5

build/test_rank5: src/hash.c src/zeroize.c src/watchdog.c src/laws.c src/drivers.c src/bootloader.c src/secure_update.c src/main_loop.c src/keccak.c src/mldsa87_verify.c tests/test_main.c include/firmware_types.h include/hash.h include/zeroize.h include/watchdog.h include/laws.h include/drivers.h include/bootloader.h include/secure_update.h include/main_loop.h include/mldsa87.h include/keccak.h tests/mldsa87_test_vector.h
	mkdir -p build
	$(CC) -std=c11 -Wall -Wextra -Werror -O1 -g -Iinclude $(SANITIZER_FLAGS) -o build/test_rank5 src/hash.c src/zeroize.c src/watchdog.c src/laws.c src/drivers.c src/bootloader.c src/secure_update.c src/main_loop.c src/keccak.c src/mldsa87_verify.c tests/test_main.c

test: build/test_rank5
	python3 run_tests.py "$(SANITIZERS)"

clean:
	rm -rf build results.json

.PHONY: all test clean
