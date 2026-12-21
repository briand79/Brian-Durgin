#ifndef KECCAK_H
#define KECCAK_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint64_t state[25];
    size_t rate;
    size_t pos;
    int squeezing;
} shake_ctx;

void shake128_init(shake_ctx *ctx);
void shake256_init(shake_ctx *ctx);
void shake_absorb(shake_ctx *ctx, const uint8_t *data, size_t len);
void shake_squeeze(shake_ctx *ctx, uint8_t *out, size_t len);
void shake_zeroize(shake_ctx *ctx);

#endif
