#include "crypto_verify.h"

#include <limits.h>
#include <string.h>

#include <openssl/evp.h>

void crypto_secure_zero(void *ptr, size_t len)
{
    volatile uint8_t *p = (volatile uint8_t *)ptr;
    size_t i;
    if (ptr == NULL) {
        return;
    }
    for (i = 0; i < len; i++) {
        p[i] = 0;
    }
}

static int valid_common(const uint8_t *key, size_t key_len,
                        const uint8_t *iv, size_t iv_len,
                        const uint8_t *aad, size_t aad_len)
{
    if (key == NULL || key_len != AES256_GCM_KEY_LEN) {
        return 0;
    }
    if (iv == NULL || iv_len != AES256_GCM_IV_LEN) {
        return 0;
    }
    if (aad_len > 0 && aad == NULL) {
        return 0;
    }
    if (aad_len > (size_t)INT_MAX) {
        return 0;
    }
    return 1;
}

crypto_status aes256_gcm_encrypt(const uint8_t *key, size_t key_len,
                                 const uint8_t *iv, size_t iv_len,
                                 const uint8_t *aad, size_t aad_len,
                                 const uint8_t *plaintext, size_t plaintext_len,
                                 uint8_t *ciphertext, size_t ciphertext_cap,
                                 size_t *ciphertext_len,
                                 uint8_t *tag, size_t tag_len)
{
    EVP_CIPHER_CTX *ctx;
    int out_len = 0;
    int final_len = 0;
    crypto_status status = CRYPTO_ERR_INTERNAL;

    if (ciphertext_len != NULL) {
        *ciphertext_len = 0;
    }
    if (!valid_common(key, key_len, iv, iv_len, aad, aad_len)) {
        return CRYPTO_ERR_INVALID;
    }
    if (plaintext_len > 0 && plaintext == NULL) {
        return CRYPTO_ERR_INVALID;
    }
    if (plaintext_len > (size_t)INT_MAX) {
        return CRYPTO_ERR_INVALID;
    }
    if (ciphertext_cap < plaintext_len) {
        return CRYPTO_ERR_INVALID;
    }
    if (ciphertext == NULL) {
        return CRYPTO_ERR_INVALID;
    }
    if (tag == NULL || tag_len != AES256_GCM_TAG_LEN) {
        return CRYPTO_ERR_INVALID;
    }
    ctx = EVP_CIPHER_CTX_new();
    if (ctx == NULL) {
        return CRYPTO_ERR_INTERNAL;
    }
    if (EVP_EncryptInit_ex(ctx, EVP_aes_256_gcm(), NULL, NULL, NULL) != 1) {
        goto done;
    }
    if (EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_IVLEN,
                            (int)iv_len, NULL) != 1) {
        goto done;
    }
    if (EVP_EncryptInit_ex(ctx, NULL, NULL, key, iv) != 1) {
        goto done;
    }
    if (aad_len > 0) {
        if (EVP_EncryptUpdate(ctx, NULL, &out_len, aad, (int)aad_len) != 1) {
            goto done;
        }
    }
    if (plaintext_len > 0) {
        if (EVP_EncryptUpdate(ctx, ciphertext, &out_len, plaintext,
                              (int)plaintext_len) != 1) {
            goto done;
        }
        if (out_len != (int)plaintext_len) {
            goto done;
        }
    }
    if (EVP_EncryptFinal_ex(ctx, ciphertext + plaintext_len,
                            &final_len) != 1) {
        goto done;
    }
    if (final_len != 0) {
        goto done;
    }
    if (EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_GET_TAG,
                            AES256_GCM_TAG_LEN, tag) != 1) {
        goto done;
    }
    if (ciphertext_len != NULL) {
        *ciphertext_len = plaintext_len;
    }
    status = CRYPTO_OK;
done:
    if (status != CRYPTO_OK) {
        if (ciphertext != NULL && ciphertext_cap > 0) {
            crypto_secure_zero(ciphertext, ciphertext_cap);
        }
        crypto_secure_zero(tag, tag_len);
    }
    EVP_CIPHER_CTX_free(ctx);
    return status;
}

crypto_status aes256_gcm_decrypt(const uint8_t *key, size_t key_len,
                                 const uint8_t *iv, size_t iv_len,
                                 const uint8_t *aad, size_t aad_len,
                                 const uint8_t *ciphertext, size_t ciphertext_len,
                                 const uint8_t *tag, size_t tag_len,
                                 uint8_t *plaintext, size_t plaintext_cap,
                                 size_t *plaintext_len)
{
    EVP_CIPHER_CTX *ctx;
    int out_len = 0;
    int final_len = 0;
    crypto_status status = CRYPTO_ERR_INTERNAL;

    if (plaintext_len != NULL) {
        *plaintext_len = 0;
    }
    if (!valid_common(key, key_len, iv, iv_len, aad, aad_len)) {
        return CRYPTO_ERR_INVALID;
    }
    if (ciphertext_len > 0 && ciphertext == NULL) {
        return CRYPTO_ERR_INVALID;
    }
    if (ciphertext_len > (size_t)INT_MAX) {
        return CRYPTO_ERR_INVALID;
    }
    if (plaintext_cap < ciphertext_len) {
        return CRYPTO_ERR_INVALID;
    }
    if (plaintext == NULL) {
        return CRYPTO_ERR_INVALID;
    }
    if (tag == NULL || tag_len != AES256_GCM_TAG_LEN) {
        return CRYPTO_ERR_INVALID;
    }
    ctx = EVP_CIPHER_CTX_new();
    if (ctx == NULL) {
        return CRYPTO_ERR_INTERNAL;
    }
    if (EVP_DecryptInit_ex(ctx, EVP_aes_256_gcm(), NULL, NULL, NULL) != 1) {
        goto done;
    }
    if (EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_IVLEN,
                            (int)iv_len, NULL) != 1) {
        goto done;
    }
    if (EVP_DecryptInit_ex(ctx, NULL, NULL, key, iv) != 1) {
        goto done;
    }
    if (aad_len > 0) {
        if (EVP_DecryptUpdate(ctx, NULL, &out_len, aad, (int)aad_len) != 1) {
            goto done;
        }
    }
    if (ciphertext_len > 0) {
        if (EVP_DecryptUpdate(ctx, plaintext, &out_len, ciphertext,
                              (int)ciphertext_len) != 1) {
            goto done;
        }
        if (out_len != (int)ciphertext_len) {
            goto done;
        }
    }
    if (EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_TAG,
                            AES256_GCM_TAG_LEN, (void *)tag) != 1) {
        goto done;
    }
    if (EVP_DecryptFinal_ex(ctx, plaintext + ciphertext_len,
                            &final_len) != 1) {
        status = CRYPTO_ERR_AUTH;
        goto done;
    }
    if (final_len != 0) {
        status = CRYPTO_ERR_AUTH;
        goto done;
    }
    if (plaintext_len != NULL) {
        *plaintext_len = ciphertext_len;
    }
    status = CRYPTO_OK;
done:
    if (status != CRYPTO_OK && plaintext != NULL && plaintext_cap > 0) {
        crypto_secure_zero(plaintext, plaintext_cap);
    }
    EVP_CIPHER_CTX_free(ctx);
    return status;
}
