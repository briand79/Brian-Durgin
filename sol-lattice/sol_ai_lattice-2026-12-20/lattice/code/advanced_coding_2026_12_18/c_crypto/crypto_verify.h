#ifndef CRYPTO_VERIFY_H
#define CRYPTO_VERIFY_H

#include <stddef.h>
#include <stdint.h>

#define AES256_GCM_KEY_LEN 32
#define AES256_GCM_IV_LEN 12
#define AES256_GCM_TAG_LEN 16
#define MLDSA87_PK_LEN 2592
#define MLDSA87_SIG_LEN 4627
#define MLDSA87_CTX_MAX_LEN 255

typedef enum {
    CRYPTO_OK = 0,
    CRYPTO_ERR_INVALID = -1,
    CRYPTO_ERR_AUTH = -2,
    CRYPTO_ERR_USER_SUPPLY = -3,
    CRYPTO_ERR_INTERNAL = -4
} crypto_status;

crypto_status aes256_gcm_encrypt(const uint8_t *key, size_t key_len,
                                 const uint8_t *iv, size_t iv_len,
                                 const uint8_t *aad, size_t aad_len,
                                 const uint8_t *plaintext, size_t plaintext_len,
                                 uint8_t *ciphertext, size_t ciphertext_cap,
                                 size_t *ciphertext_len,
                                 uint8_t *tag, size_t tag_len);

crypto_status aes256_gcm_decrypt(const uint8_t *key, size_t key_len,
                                 const uint8_t *iv, size_t iv_len,
                                 const uint8_t *aad, size_t aad_len,
                                 const uint8_t *ciphertext, size_t ciphertext_len,
                                 const uint8_t *tag, size_t tag_len,
                                 uint8_t *plaintext, size_t plaintext_cap,
                                 size_t *plaintext_len);

crypto_status mldsa87_verify(const uint8_t *pk, size_t pk_len,
                             const uint8_t *msg, size_t msg_len,
                             const uint8_t *ctx, size_t ctx_len,
                             const uint8_t *sig, size_t sig_len);

crypto_status mldsa87_sign(const uint8_t *msg, size_t msg_len,
                           const uint8_t *ctx, size_t ctx_len,
                           uint8_t *sig, size_t sig_cap, size_t *sig_len);

crypto_status mldsa87_keygen(uint8_t *pk, size_t pk_cap, size_t *pk_len);

void crypto_secure_zero(void *ptr, size_t len);

#endif
