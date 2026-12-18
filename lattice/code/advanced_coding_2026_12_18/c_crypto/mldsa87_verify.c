#include "crypto_verify.h"
#include "keccak.h"

#include <stdlib.h>
#include <string.h>

#define MLDSA_N 256
#define MLDSA_Q 8380417
#define MLDSA_K 8
#define MLDSA_L 7
#define MLDSA_ETA 2
#define MLDSA_TAU 60
#define MLDSA_BETA 120
#define MLDSA_GAMMA1 524288
#define MLDSA_GAMMA2 261888
#define MLDSA_OMEGA 75
#define MLDSA_D 13
#define MLDSA_CTILDE_LEN 64

typedef struct {
    int32_t a[MLDSA_K][MLDSA_L][MLDSA_N];
    int32_t z[MLDSA_L][MLDSA_N];
    int32_t t1[MLDSA_K][MLDSA_N];
    int32_t h[MLDSA_K][MLDSA_N];
    int32_t c[MLDSA_N];
    int32_t acc[MLDSA_K][MLDSA_N];
    uint8_t w[MLDSA_K * 128];
} mldsa_work;

static int32_t mod_q(int64_t x)
{
    int64_t r = x % MLDSA_Q;
    if (r < 0) {
        r += MLDSA_Q;
    }
    return (int32_t)r;
}

static int32_t powmod_q(int32_t base, int exp)
{
    int64_t result = 1;
    int64_t b = base;
    while (exp > 0) {
        if ((exp & 1) != 0) {
            result = (result * b) % MLDSA_Q;
        }
        b = (b * b) % MLDSA_Q;
        exp >>= 1;
    }
    return (int32_t)result;
}

static int bit_reverse_8(int x)
{
    int r = 0;
    int i;
    for (i = 0; i < 8; i++) {
        r = (r << 1) | (x & 1);
        x >>= 1;
    }
    return r;
}

static void make_zetas(int32_t zetas[MLDSA_N])
{
    int i;
    for (i = 0; i < MLDSA_N; i++) {
        zetas[i] = powmod_q(1753, bit_reverse_8(i));
    }
}

static void ntt_forward(int32_t poly[MLDSA_N], const int32_t zetas[MLDSA_N])
{
    int k = 0;
    int len;
    int start;
    int j;
    for (j = 0; j < MLDSA_N; j++) {
        poly[j] = mod_q(poly[j]);
    }
    for (len = 128; len > 0; len >>= 1) {
        for (start = 0; start < MLDSA_N; start += 2 * len) {
            int32_t zeta;
            k++;
            zeta = zetas[k];
            for (j = start; j < start + len; j++) {
                int32_t t = mod_q((int64_t)zeta * poly[j + len]);
                poly[j + len] = mod_q((int64_t)poly[j] - t);
                poly[j] = mod_q((int64_t)poly[j] + t);
            }
        }
    }
}

static void ntt_inverse(int32_t poly[MLDSA_N], const int32_t zetas[MLDSA_N])
{
    int k = MLDSA_N;
    int len;
    int start;
    int j;
    int32_t inv_n = powmod_q(MLDSA_N, MLDSA_Q - 2);
    for (len = 1; len < MLDSA_N; len <<= 1) {
        for (start = 0; start < MLDSA_N; start += 2 * len) {
            int32_t zeta;
            k--;
            zeta = mod_q(-(int64_t)zetas[k]);
            for (j = start; j < start + len; j++) {
                int32_t t = poly[j];
                poly[j] = mod_q((int64_t)t + poly[j + len]);
                poly[j + len] = mod_q((int64_t)t - poly[j + len]);
                poly[j + len] = mod_q((int64_t)zeta * poly[j + len]);
            }
        }
    }
    for (j = 0; j < MLDSA_N; j++) {
        poly[j] = mod_q((int64_t)poly[j] * inv_n);
    }
}

static void unpack_bits(const uint8_t *input, int bits, uint32_t out[MLDSA_N])
{
    uint64_t acc = 0;
    int acc_bits = 0;
    size_t pos = 0;
    int i;
    uint32_t mask = (uint32_t)((1u << bits) - 1u);
    for (i = 0; i < MLDSA_N; i++) {
        while (acc_bits < bits) {
            acc |= (uint64_t)input[pos] << acc_bits;
            pos++;
            acc_bits += 8;
        }
        out[i] = (uint32_t)acc & mask;
        acc >>= bits;
        acc_bits -= bits;
    }
}

static void expand_a(const uint8_t rho[32], mldsa_work *work)
{
    int i;
    int j;
    int n;
    for (i = 0; i < MLDSA_K; i++) {
        for (j = 0; j < MLDSA_L; j++) {
            shake_ctx xof;
            uint8_t seed_tail[2];
            seed_tail[0] = (uint8_t)j;
            seed_tail[1] = (uint8_t)i;
            shake128_init(&xof);
            shake_absorb(&xof, rho, 32);
            shake_absorb(&xof, seed_tail, 2);
            for (n = 0; n < MLDSA_N; n++) {
                uint32_t value;
                do {
                    uint8_t buf[3];
                    shake_squeeze(&xof, buf, 3);
                    value = (uint32_t)buf[0] | ((uint32_t)buf[1] << 8) |
                            ((uint32_t)buf[2] << 16);
                    value &= 0x7fffffu;
                    crypto_secure_zero(buf, sizeof(buf));
                } while (value >= (uint32_t)MLDSA_Q);
                work->a[i][j][n] = (int32_t)value;
            }
            shake_zeroize(&xof);
        }
    }
}

static void sample_in_ball(const uint8_t ctilde[MLDSA_CTILDE_LEN],
                           int32_t c[MLDSA_N])
{
    shake_ctx xof;
    uint8_t sign_bytes[8];
    uint64_t signs = 0;
    int i;
    for (i = 0; i < MLDSA_N; i++) {
        c[i] = 0;
    }
    shake256_init(&xof);
    shake_absorb(&xof, ctilde, MLDSA_CTILDE_LEN);
    shake_squeeze(&xof, sign_bytes, 8);
    for (i = 7; i >= 0; i--) {
        signs = (signs << 8) | sign_bytes[i];
    }
    crypto_secure_zero(sign_bytes, sizeof(sign_bytes));
    for (i = MLDSA_N - MLDSA_TAU; i < MLDSA_N; i++) {
        uint8_t byte = 0;
        int j;
        do {
            shake_squeeze(&xof, &byte, 1);
        } while ((int)byte > i);
        j = byte;
        c[i] = c[j];
        c[j] = 1 - 2 * (int32_t)(signs & 1u);
        signs >>= 1;
    }
    shake_zeroize(&xof);
}

static int unpack_hint(const uint8_t *hint, mldsa_work *work)
{
    int offsets[MLDSA_K + 1];
    int i;
    int n;
    int total = 0;
    offsets[0] = 0;
    for (i = 0; i < MLDSA_K; i++) {
        offsets[i + 1] = hint[MLDSA_OMEGA + i];
        if (offsets[i + 1] < offsets[i]) {
            return 0;
        }
        if (offsets[i + 1] > MLDSA_OMEGA) {
            return 0;
        }
    }
    for (i = offsets[MLDSA_K]; i < MLDSA_OMEGA; i++) {
        if (hint[i] != 0) {
            return 0;
        }
    }
    for (i = 0; i < MLDSA_K; i++) {
        for (n = 0; n < MLDSA_N; n++) {
            work->h[i][n] = 0;
        }
        for (n = offsets[i]; n < offsets[i + 1]; n++) {
            if (n > offsets[i] && hint[n] <= hint[n - 1]) {
                return 0;
            }
            work->h[i][hint[n]] = 1;
            total++;
        }
    }
    if (total > MLDSA_OMEGA) {
        return 0;
    }
    return 1;
}

static int32_t use_hint(int32_t hint, int32_t r)
{
    const int32_t alpha = 2 * MLDSA_GAMMA2;
    const int32_t m = (MLDSA_Q - 1) / alpha;
    int32_t rp = mod_q(r);
    int32_t r0 = rp % alpha;
    int32_t r1;
    if (r0 > alpha / 2) {
        r0 -= alpha;
    }
    if (rp - r0 == MLDSA_Q - 1) {
        r1 = 0;
        r0 -= 1;
    } else {
        r1 = (rp - r0) / alpha;
    }
    if (hint == 1) {
        if (r0 > 0) {
            return (r1 + 1) % m;
        }
        return (r1 - 1 + m) % m;
    }
    return r1;
}

crypto_status mldsa87_verify(const uint8_t *pk, size_t pk_len,
                             const uint8_t *msg, size_t msg_len,
                             const uint8_t *ctx, size_t ctx_len,
                             const uint8_t *sig, size_t sig_len)
{
    mldsa_work *work;
    int32_t zetas[MLDSA_N];
    uint8_t tr[64];
    uint8_t mu[64];
    uint8_t ctilde_prime[MLDSA_CTILDE_LEN];
    const uint8_t *ctilde;
    const uint8_t *z_bytes;
    const uint8_t *hint_bytes;
    int bad = 0;
    int i;
    int j;
    int n;
    uint8_t diff = 0;
    crypto_status status = CRYPTO_ERR_AUTH;

    if (pk == NULL || pk_len != MLDSA87_PK_LEN) {
        return CRYPTO_ERR_INVALID;
    }
    if (sig == NULL || sig_len != MLDSA87_SIG_LEN) {
        return CRYPTO_ERR_INVALID;
    }
    if (msg_len > 0 && msg == NULL) {
        return CRYPTO_ERR_INVALID;
    }
    if (ctx_len > MLDSA87_CTX_MAX_LEN) {
        return CRYPTO_ERR_INVALID;
    }
    if (ctx_len > 0 && ctx == NULL) {
        return CRYPTO_ERR_INVALID;
    }
    work = (mldsa_work *)calloc(1, sizeof(*work));
    if (work == NULL) {
        return CRYPTO_ERR_INTERNAL;
    }
    ctilde = sig;
    z_bytes = sig + MLDSA_CTILDE_LEN;
    hint_bytes = sig + MLDSA87_SIG_LEN - (MLDSA_OMEGA + MLDSA_K);
    if (!unpack_hint(hint_bytes, work)) {
        bad = 1;
    }
    for (i = 0; i < MLDSA_L; i++) {
        uint32_t vals[MLDSA_N];
        unpack_bits(z_bytes + (size_t)i * 640, 20, vals);
        for (n = 0; n < MLDSA_N; n++) {
            int32_t coeff = MLDSA_GAMMA1 - (int32_t)vals[n];
            int32_t magnitude = coeff < 0 ? -coeff : coeff;
            work->z[i][n] = coeff;
            bad |= magnitude >= MLDSA_GAMMA1 - MLDSA_BETA;
        }
        crypto_secure_zero(vals, sizeof(vals));
    }
    if (bad) {
        goto done;
    }
    for (i = 0; i < MLDSA_K; i++) {
        uint32_t vals[MLDSA_N];
        unpack_bits(pk + 32 + (size_t)i * 320, 10, vals);
        for (n = 0; n < MLDSA_N; n++) {
            work->t1[i][n] = (int32_t)(vals[n] << MLDSA_D);
        }
        crypto_secure_zero(vals, sizeof(vals));
    }
    expand_a(pk, work);
    {
        shake_ctx xof;
        uint8_t prefix[2];
        prefix[0] = 0;
        prefix[1] = (uint8_t)ctx_len;
        shake256_init(&xof);
        shake_absorb(&xof, pk, pk_len);
        shake_squeeze(&xof, tr, sizeof(tr));
        shake_zeroize(&xof);
        shake256_init(&xof);
        shake_absorb(&xof, tr, sizeof(tr));
        shake_absorb(&xof, prefix, sizeof(prefix));
        if (ctx_len > 0) {
            shake_absorb(&xof, ctx, ctx_len);
        }
        if (msg_len > 0) {
            shake_absorb(&xof, msg, msg_len);
        }
        shake_squeeze(&xof, mu, sizeof(mu));
        shake_zeroize(&xof);
        crypto_secure_zero(prefix, sizeof(prefix));
    }
    sample_in_ball(ctilde, work->c);
    make_zetas(zetas);
    ntt_forward(work->c, zetas);
    for (i = 0; i < MLDSA_L; i++) {
        ntt_forward(work->z[i], zetas);
    }
    for (i = 0; i < MLDSA_K; i++) {
        ntt_forward(work->t1[i], zetas);
    }
    for (i = 0; i < MLDSA_K; i++) {
        for (n = 0; n < MLDSA_N; n++) {
            int64_t sum = 0;
            for (j = 0; j < MLDSA_L; j++) {
                sum += (int64_t)work->a[i][j][n] * work->z[j][n];
            }
            sum -= (int64_t)work->c[n] * work->t1[i][n];
            work->acc[i][n] = mod_q(sum);
        }
        ntt_inverse(work->acc[i], zetas);
        for (n = 0; n < MLDSA_N; n += 2) {
            int32_t lo = use_hint(work->h[i][n], work->acc[i][n]);
            int32_t hi = use_hint(work->h[i][n + 1], work->acc[i][n + 1]);
            work->w[(size_t)i * 128 + (size_t)n / 2] =
                (uint8_t)(lo | (hi << 4));
        }
    }
    {
        shake_ctx xof;
        shake256_init(&xof);
        shake_absorb(&xof, mu, sizeof(mu));
        shake_absorb(&xof, work->w, sizeof(work->w));
        shake_squeeze(&xof, ctilde_prime, sizeof(ctilde_prime));
        shake_zeroize(&xof);
    }
    for (i = 0; i < MLDSA_CTILDE_LEN; i++) {
        diff |= (uint8_t)(ctilde[i] ^ ctilde_prime[i]);
    }
    if (diff == 0) {
        status = CRYPTO_OK;
    }
done:
    crypto_secure_zero(tr, sizeof(tr));
    crypto_secure_zero(mu, sizeof(mu));
    crypto_secure_zero(ctilde_prime, sizeof(ctilde_prime));
    crypto_secure_zero(zetas, sizeof(zetas));
    crypto_secure_zero(work, sizeof(*work));
    free(work);
    return status;
}

crypto_status mldsa87_sign(const uint8_t *msg, size_t msg_len,
                           const uint8_t *ctx, size_t ctx_len,
                           uint8_t *sig, size_t sig_cap, size_t *sig_len)
{
    (void)msg;
    (void)msg_len;
    (void)ctx;
    (void)ctx_len;
    if (sig != NULL && sig_cap > 0) {
        crypto_secure_zero(sig, sig_cap);
    }
    if (sig_len != NULL) {
        *sig_len = 0;
    }
    return CRYPTO_ERR_USER_SUPPLY;
}

crypto_status mldsa87_keygen(uint8_t *pk, size_t pk_cap, size_t *pk_len)
{
    if (pk != NULL && pk_cap > 0) {
        crypto_secure_zero(pk, pk_cap);
    }
    if (pk_len != NULL) {
        *pk_len = 0;
    }
    return CRYPTO_ERR_USER_SUPPLY;
}
