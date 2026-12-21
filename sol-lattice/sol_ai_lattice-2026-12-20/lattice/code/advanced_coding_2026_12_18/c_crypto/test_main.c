#include "crypto_verify.h"
#include "keccak.h"
#include "test_vectors.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int checks_run = 0;
static int checks_failed = 0;

static void check(const char *name, int condition)
{
    checks_run++;
    if (condition) {
        printf("PASS %s\n", name);
    } else {
        printf("FAIL %s\n", name);
        checks_failed++;
    }
}

static int bytes_equal(const uint8_t *a, const uint8_t *b, size_t len)
{
    size_t i;
    uint8_t diff = 0;
    for (i = 0; i < len; i++) {
        diff |= (uint8_t)(a[i] ^ b[i]);
    }
    return diff == 0;
}

static int all_zero(const uint8_t *a, size_t len)
{
    size_t i;
    uint8_t diff = 0;
    for (i = 0; i < len; i++) {
        diff |= a[i];
    }
    return diff == 0;
}

static void test_shake(void)
{
    static const uint8_t want128[32] = {
        0x7f, 0x9c, 0x2b, 0xa4, 0xe8, 0x8f, 0x82, 0x7d,
        0x61, 0x60, 0x45, 0x50, 0x76, 0x05, 0x85, 0x3e,
        0xd7, 0x3b, 0x80, 0x93, 0xf6, 0xef, 0xbc, 0x88,
        0xeb, 0x1a, 0x6e, 0xac, 0xfa, 0x66, 0xef, 0x26
    };
    static const uint8_t want256[32] = {
        0x46, 0xb9, 0xdd, 0x2b, 0x0b, 0xa8, 0x8d, 0x13,
        0x23, 0x3b, 0x3f, 0xeb, 0x74, 0x3e, 0xeb, 0x24,
        0x3f, 0xcd, 0x52, 0xea, 0x62, 0xb8, 0x1b, 0x82,
        0xb5, 0x0c, 0x27, 0x64, 0x6e, 0xd5, 0x76, 0x2f
    };
    shake_ctx ctx;
    uint8_t out[32];
    shake128_init(&ctx);
    shake_squeeze(&ctx, out, sizeof(out));
    check("shake128 empty vector", bytes_equal(out, want128, sizeof(out)));
    shake_zeroize(&ctx);
    shake256_init(&ctx);
    shake_squeeze(&ctx, out, sizeof(out));
    check("shake256 empty vector", bytes_equal(out, want256, sizeof(out)));
    shake_zeroize(&ctx);
    crypto_secure_zero(out, sizeof(out));
}

static void test_aes_known_vector(void)
{
    uint8_t key[AES256_GCM_KEY_LEN] = {0};
    uint8_t iv[AES256_GCM_IV_LEN] = {0};
    uint8_t plaintext[16] = {0};
    uint8_t ciphertext[16] = {0};
    uint8_t recovered[16] = {0};
    uint8_t tag[AES256_GCM_TAG_LEN] = {0};
    size_t out_len = 0;
    static const uint8_t want_ct[16] = {
        0xce, 0xa7, 0x40, 0x3d, 0x4d, 0x60, 0x6b, 0x6e,
        0x07, 0x4e, 0xc5, 0xd3, 0xba, 0xf3, 0x9d, 0x18
    };
    static const uint8_t want_tag[AES256_GCM_TAG_LEN] = {
        0xd0, 0xd1, 0xc8, 0xa7, 0x99, 0x99, 0x6b, 0xf0,
        0x26, 0x5b, 0x98, 0xb5, 0xd4, 0x8a, 0xb9, 0x19
    };
    crypto_status status = aes256_gcm_encrypt(
        key, sizeof(key), iv, sizeof(iv), NULL, 0,
        plaintext, sizeof(plaintext), ciphertext, sizeof(ciphertext),
        &out_len, tag, sizeof(tag));
    check("aes256 gcm zero vector encrypts", status == CRYPTO_OK);
    check("aes256 gcm zero vector ciphertext",
          bytes_equal(ciphertext, want_ct, sizeof(ciphertext)));
    check("aes256 gcm zero vector tag",
          bytes_equal(tag, want_tag, sizeof(tag)));
    check("aes256 gcm zero vector length", out_len == sizeof(plaintext));
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), NULL, 0,
        ciphertext, sizeof(ciphertext), tag, sizeof(tag),
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm zero vector decrypts", status == CRYPTO_OK);
    check("aes256 gcm zero vector recovered",
          bytes_equal(recovered, plaintext, sizeof(plaintext)));
    crypto_secure_zero(key, sizeof(key));
    crypto_secure_zero(ciphertext, sizeof(ciphertext));
    crypto_secure_zero(recovered, sizeof(recovered));
    crypto_secure_zero(tag, sizeof(tag));
}

static void test_aes_aad_and_tamper(void)
{
    uint8_t key[AES256_GCM_KEY_LEN];
    uint8_t iv[AES256_GCM_IV_LEN];
    uint8_t aad[9] = {1, 2, 3, 4, 5, 6, 7, 8, 9};
    uint8_t plaintext[37];
    uint8_t ciphertext[37];
    uint8_t recovered[37];
    uint8_t tag[AES256_GCM_TAG_LEN];
    size_t out_len = 0;
    size_t i;
    crypto_status status;
    for (i = 0; i < sizeof(key); i++) {
        key[i] = (uint8_t)(i + 1);
    }
    for (i = 0; i < sizeof(iv); i++) {
        iv[i] = (uint8_t)(0xa0 + i);
    }
    for (i = 0; i < sizeof(plaintext); i++) {
        plaintext[i] = (uint8_t)(i * 7 + 3);
    }
    status = aes256_gcm_encrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        plaintext, sizeof(plaintext), ciphertext, sizeof(ciphertext),
        &out_len, tag, sizeof(tag));
    check("aes256 gcm aad encrypts", status == CRYPTO_OK);
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        ciphertext, sizeof(ciphertext), tag, sizeof(tag),
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm aad roundtrip",
          status == CRYPTO_OK &&
          bytes_equal(recovered, plaintext, sizeof(plaintext)));
    ciphertext[0] ^= 1;
    memset(recovered, 0x5a, sizeof(recovered));
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        ciphertext, sizeof(ciphertext), tag, sizeof(tag),
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm tampered ciphertext rejected",
          status == CRYPTO_ERR_AUTH);
    check("aes256 gcm failed decrypt zeroizes output",
          all_zero(recovered, sizeof(recovered)));
    ciphertext[0] ^= 1;
    tag[15] ^= 1;
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        ciphertext, sizeof(ciphertext), tag, sizeof(tag),
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm tampered tag rejected", status == CRYPTO_ERR_AUTH);
    tag[15] ^= 1;
    aad[0] ^= 1;
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        ciphertext, sizeof(ciphertext), tag, sizeof(tag),
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm tampered aad rejected", status == CRYPTO_ERR_AUTH);
    aad[0] ^= 1;
    key[0] ^= 1;
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        ciphertext, sizeof(ciphertext), tag, sizeof(tag),
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm wrong key rejected", status == CRYPTO_ERR_AUTH);
    key[0] ^= 1;
    iv[0] ^= 1;
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        ciphertext, sizeof(ciphertext), tag, sizeof(tag),
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm wrong iv rejected", status == CRYPTO_ERR_AUTH);
    iv[0] ^= 1;
    status = aes256_gcm_encrypt(
        key, 16, iv, sizeof(iv), aad, sizeof(aad),
        plaintext, sizeof(plaintext), ciphertext, sizeof(ciphertext),
        &out_len, tag, sizeof(tag));
    check("aes256 gcm short key rejected", status == CRYPTO_ERR_INVALID);
    status = aes256_gcm_decrypt(
        key, sizeof(key), iv, sizeof(iv), aad, sizeof(aad),
        ciphertext, sizeof(ciphertext), tag, 8,
        recovered, sizeof(recovered), &out_len);
    check("aes256 gcm short tag rejected", status == CRYPTO_ERR_INVALID);
    crypto_secure_zero(key, sizeof(key));
    crypto_secure_zero(plaintext, sizeof(plaintext));
    crypto_secure_zero(ciphertext, sizeof(ciphertext));
    crypto_secure_zero(recovered, sizeof(recovered));
    crypto_secure_zero(tag, sizeof(tag));
}

static uint8_t *copy_bytes(const uint8_t *src, size_t len)
{
    uint8_t *copy = (uint8_t *)malloc(len);
    if (copy != NULL) {
        memcpy(copy, src, len);
    }
    return copy;
}

static void test_mldsa_valid(void)
{
    crypto_status status;
    status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                            test_msg_1, test_msg_1_len,
                            NULL, 0, test_sig_1, sizeof(test_sig_1));
    check("mldsa87 vector one verifies", status == CRYPTO_OK);
    status = mldsa87_verify(test_pk_2, sizeof(test_pk_2),
                            test_msg_2, test_msg_2_len,
                            NULL, 0, test_sig_2, sizeof(test_sig_2));
    check("mldsa87 vector two verifies", status == CRYPTO_OK);
    status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                            test_msg_2, test_msg_2_len,
                            NULL, 0, test_sig_1, sizeof(test_sig_1));
    check("mldsa87 wrong message rejected", status != CRYPTO_OK);
    status = mldsa87_verify(test_pk_2, sizeof(test_pk_2),
                            test_msg_1, test_msg_1_len,
                            NULL, 0, test_sig_1, sizeof(test_sig_1));
    check("mldsa87 wrong public key rejected", status != CRYPTO_OK);
}

static void test_mldsa_tamper(void)
{
    uint8_t *sig;
    uint8_t *pk;
    uint8_t *msg;
    crypto_status status;
    static const uint8_t ctx[3] = {9, 8, 7};

    sig = copy_bytes(test_sig_1, sizeof(test_sig_1));
    check("mldsa87 tamper setup sig", sig != NULL);
    if (sig != NULL) {
        sig[0] ^= 1;
        status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                                test_msg_1, test_msg_1_len,
                                NULL, 0, sig, sizeof(test_sig_1));
        check("mldsa87 tampered challenge rejected", status != CRYPTO_OK);
        sig[0] ^= 1;
        sig[64 + 100] ^= 1;
        status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                                test_msg_1, test_msg_1_len,
                                NULL, 0, sig, sizeof(test_sig_1));
        check("mldsa87 tampered z rejected", status != CRYPTO_OK);
        sig[64 + 100] ^= 1;
        sig[sizeof(test_sig_1) - 83] ^= 1;
        status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                                test_msg_1, test_msg_1_len,
                                NULL, 0, sig, sizeof(test_sig_1));
        check("mldsa87 tampered hint rejected", status != CRYPTO_OK);
        sig[sizeof(test_sig_1) - 83] ^= 1;
        sig[sizeof(test_sig_1) - 1] ^= 1;
        status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                                test_msg_1, test_msg_1_len,
                                NULL, 0, sig, sizeof(test_sig_1));
        check("mldsa87 tampered hint offset rejected", status != CRYPTO_OK);
        status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                                test_msg_1, test_msg_1_len,
                                NULL, 0, sig, sizeof(test_sig_1) - 1);
        check("mldsa87 truncated signature rejected",
              status == CRYPTO_ERR_INVALID);
        crypto_secure_zero(sig, sizeof(test_sig_1));
        free(sig);
    }
    pk = copy_bytes(test_pk_1, sizeof(test_pk_1));
    check("mldsa87 tamper setup pk", pk != NULL);
    if (pk != NULL) {
        pk[0] ^= 1;
        status = mldsa87_verify(pk, sizeof(test_pk_1),
                                test_msg_1, test_msg_1_len,
                                NULL, 0, test_sig_1, sizeof(test_sig_1));
        check("mldsa87 tampered pk seed rejected", status != CRYPTO_OK);
        pk[0] ^= 1;
        pk[100] ^= 1;
        status = mldsa87_verify(pk, sizeof(test_pk_1),
                                test_msg_1, test_msg_1_len,
                                NULL, 0, test_sig_1, sizeof(test_sig_1));
        check("mldsa87 tampered pk t1 rejected", status != CRYPTO_OK);
        status = mldsa87_verify(pk, sizeof(test_pk_1) - 1,
                                test_msg_1, test_msg_1_len,
                                NULL, 0, test_sig_1, sizeof(test_sig_1));
        check("mldsa87 truncated public key rejected",
              status == CRYPTO_ERR_INVALID);
        crypto_secure_zero(pk, sizeof(test_pk_1));
        free(pk);
    }
    msg = copy_bytes(test_msg_1, test_msg_1_len);
    check("mldsa87 tamper setup msg", msg != NULL);
    if (msg != NULL) {
        msg[0] ^= 1;
        status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                                msg, test_msg_1_len,
                                NULL, 0, test_sig_1, sizeof(test_sig_1));
        check("mldsa87 tampered message rejected", status != CRYPTO_OK);
        crypto_secure_zero(msg, test_msg_1_len);
        free(msg);
    }
    status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                            test_msg_1, test_msg_1_len,
                            ctx, sizeof(ctx),
                            test_sig_1, sizeof(test_sig_1));
    check("mldsa87 wrong context rejected", status != CRYPTO_OK);
    status = mldsa87_verify(test_pk_1, sizeof(test_pk_1),
                            test_msg_1, test_msg_1_len,
                            ctx, 256,
                            test_sig_1, sizeof(test_sig_1));
    check("mldsa87 oversized context rejected",
          status == CRYPTO_ERR_INVALID);
    status = mldsa87_verify(NULL, sizeof(test_pk_1),
                            test_msg_1, test_msg_1_len,
                            NULL, 0, test_sig_1, sizeof(test_sig_1));
    check("mldsa87 null public key rejected",
          status == CRYPTO_ERR_INVALID);
}

static void test_signing_refused(void)
{
    uint8_t sig[MLDSA87_SIG_LEN];
    uint8_t pk[MLDSA87_PK_LEN];
    size_t out_len = 123;
    crypto_status status;
    memset(sig, 0xa5, sizeof(sig));
    status = mldsa87_sign(test_msg_1, test_msg_1_len, NULL, 0,
                          sig, sizeof(sig), &out_len);
    check("mldsa87 signing refused user supply",
          status == CRYPTO_ERR_USER_SUPPLY);
    check("mldsa87 signing refused length zero", out_len == 0);
    check("mldsa87 signing refused buffer zeroized",
          all_zero(sig, sizeof(sig)));
    memset(pk, 0xa5, sizeof(pk));
    out_len = 123;
    status = mldsa87_keygen(pk, sizeof(pk), &out_len);
    check("mldsa87 keygen refused user supply",
          status == CRYPTO_ERR_USER_SUPPLY);
    check("mldsa87 keygen refused length zero", out_len == 0);
    check("mldsa87 keygen refused buffer zeroized",
          all_zero(pk, sizeof(pk)));
}

int main(void)
{
    test_shake();
    test_aes_known_vector();
    test_aes_aad_and_tamper();
    test_mldsa_valid();
    test_mldsa_tamper();
    test_signing_refused();
    printf("checks run %d failed %d\n", checks_run, checks_failed);
    if (checks_failed != 0) {
        return 1;
    }
    printf("ALL TESTS PASSED\n");
    return 0;
}
