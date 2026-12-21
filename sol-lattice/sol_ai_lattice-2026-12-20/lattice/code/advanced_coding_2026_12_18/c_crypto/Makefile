all: test_crypto

test_crypto: aes_gcm.o keccak.o mldsa87_verify.o test_main.o
	gcc -std=c11 -O2 -Wall -Wextra -Werror -o test_crypto aes_gcm.o keccak.o mldsa87_verify.o test_main.o -lcrypto

aes_gcm.o: aes_gcm.c crypto_verify.h
	gcc -std=c11 -O2 -Wall -Wextra -Werror -c aes_gcm.c -o aes_gcm.o

keccak.o: keccak.c keccak.h
	gcc -std=c11 -O2 -Wall -Wextra -Werror -c keccak.c -o keccak.o

mldsa87_verify.o: mldsa87_verify.c crypto_verify.h keccak.h
	gcc -std=c11 -O2 -Wall -Wextra -Werror -c mldsa87_verify.c -o mldsa87_verify.o

test_main.o: test_main.c crypto_verify.h keccak.h test_vectors.h
	gcc -std=c11 -O2 -Wall -Wextra -Werror -c test_main.c -o test_main.o

test: test_crypto
	./test_crypto

clean:
	rm -f aes_gcm.o keccak.o mldsa87_verify.o test_main.o test_crypto

.PHONY: all test clean
