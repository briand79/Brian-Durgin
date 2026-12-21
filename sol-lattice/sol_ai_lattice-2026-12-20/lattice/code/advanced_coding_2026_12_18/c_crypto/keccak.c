#include "keccak.h"

#include <string.h>

static const uint64_t keccak_rc[24] = {
    0x0000000000000001ULL, 0x0000000000008082ULL, 0x800000000000808aULL,
    0x8000000080008000ULL, 0x000000000000808bULL, 0x0000000080000001ULL,
    0x8000000080008081ULL, 0x8000000000008009ULL, 0x000000000000008aULL,
    0x0000000000000088ULL, 0x0000000080008009ULL, 0x000000008000000aULL,
    0x000000008000808bULL, 0x800000000000008bULL, 0x8000000000008089ULL,
    0x8000000000008003ULL, 0x8000000000008002ULL, 0x8000000000000080ULL,
    0x000000000000800aULL, 0x800000008000000aULL, 0x8000000080008081ULL,
    0x8000000000008080ULL, 0x0000000080000001ULL, 0x8000000080008008ULL
};

static const int keccak_rho[25] = {
    0, 1, 62, 28, 27,
    36, 44, 6, 55, 20,
    3, 10, 43, 25, 39,
    41, 45, 15, 21, 8,
    18, 2, 61, 56, 14
};

static uint64_t rotl64(uint64_t x, int n)
{
    if (n == 0) {
        return x;
    }
    return (x << n) | (x >> (64 - n));
}

static void keccak_f1600(uint64_t state[25])
{
    int round;
    int x;
    int y;
    int i;
    for (round = 0; round < 24; round++) {
        uint64_t c[5];
        uint64_t d[5];
        uint64_t b[25];
        for (x = 0; x < 5; x++) {
            c[x] = state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^
                   state[x + 20];
        }
        for (x = 0; x < 5; x++) {
            d[x] = c[(x + 4) % 5] ^ rotl64(c[(x + 1) % 5], 1);
        }
        for (y = 0; y < 5; y++) {
            for (x = 0; x < 5; x++) {
                state[x + 5 * y] ^= d[x];
            }
        }
        for (y = 0; y < 5; y++) {
            for (x = 0; x < 5; x++) {
                int dest = y + 5 * ((2 * x + 3 * y) % 5);
                b[dest] = rotl64(state[x + 5 * y], keccak_rho[x + 5 * y]);
            }
        }
        for (y = 0; y < 5; y++) {
            for (x = 0; x < 5; x++) {
                state[x + 5 * y] = b[x + 5 * y] ^
                    ((~b[((x + 1) % 5) + 5 * y]) & b[((x + 2) % 5) + 5 * y]);
            }
        }
        state[0] ^= keccak_rc[round];
        for (i = 0; i < 5; i++) {
            c[i] = 0;
            d[i] = 0;
        }
        for (i = 0; i < 25; i++) {
            b[i] = 0;
        }
    }
}

static void shake_init(shake_ctx *ctx, size_t rate)
{
    memset(ctx, 0, sizeof(*ctx));
    ctx->rate = rate;
    ctx->pos = 0;
    ctx->squeezing = 0;
}

void shake128_init(shake_ctx *ctx)
{
    shake_init(ctx, 168);
}

void shake256_init(shake_ctx *ctx)
{
    shake_init(ctx, 136);
}

void shake_absorb(shake_ctx *ctx, const uint8_t *data, size_t len)
{
    size_t i;
    if (ctx->squeezing) {
        return;
    }
    for (i = 0; i < len; i++) {
        ctx->state[ctx->pos / 8] ^=
            (uint64_t)data[i] << (8 * (ctx->pos % 8));
        ctx->pos++;
        if (ctx->pos == ctx->rate) {
            keccak_f1600(ctx->state);
            ctx->pos = 0;
        }
    }
}

static void shake_finalize(shake_ctx *ctx)
{
    ctx->state[ctx->pos / 8] ^= (uint64_t)0x1f << (8 * (ctx->pos % 8));
    ctx->state[(ctx->rate - 1) / 8] ^=
        (uint64_t)0x80 << (8 * ((ctx->rate - 1) % 8));
    keccak_f1600(ctx->state);
    ctx->pos = 0;
    ctx->squeezing = 1;
}

void shake_squeeze(shake_ctx *ctx, uint8_t *out, size_t len)
{
    size_t i;
    if (!ctx->squeezing) {
        shake_finalize(ctx);
    }
    for (i = 0; i < len; i++) {
        if (ctx->pos == ctx->rate) {
            keccak_f1600(ctx->state);
            ctx->pos = 0;
        }
        out[i] = (uint8_t)(ctx->state[ctx->pos / 8] >> (8 * (ctx->pos % 8)));
        ctx->pos++;
    }
}

void shake_zeroize(shake_ctx *ctx)
{
    volatile uint8_t *p = (volatile uint8_t *)ctx;
    size_t i;
    for (i = 0; i < sizeof(*ctx); i++) {
        p[i] = 0;
    }
}
