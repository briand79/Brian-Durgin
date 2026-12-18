#include "hash.h"

#include <string.h>

#include "zeroize.h"

static const uint32_t fw_sha256_k[64] = {
    0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u, 0x3956c25bu, 0x59f111f1u, 0x923f82a4u,
    0xab1c5ed5u, 0xd807aa98u, 0x12835b01u, 0x243185beu, 0x550c7dc3u, 0x72be5d74u, 0x80deb1feu,
    0x9bdc06a7u, 0xc19bf174u, 0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu, 0x2de92c6fu,
    0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau, 0x983e5152u, 0xa831c66du, 0xb00327c8u, 0xbf597fc7u,
    0xc6e00bf3u, 0xd5a79147u, 0x06ca6351u, 0x14292967u, 0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu,
    0x53380d13u, 0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u, 0xa2bfe8a1u, 0xa81a664bu,
    0xc24b8b70u, 0xc76c51a3u, 0xd192e819u, 0xd6990624u, 0xf40e3585u, 0x106aa070u, 0x19a4c116u,
    0x1e376c08u, 0x2748774cu, 0x34b0bcb5u, 0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu, 0x682e6ff3u,
    0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u, 0x90befffau, 0xa4506cebu, 0xbef9a3f7u,
    0xc67178f2u
};

static uint32_t fw_rotr(uint32_t value, uint32_t bits)
{
    return (value >> bits) | (value << (32u - bits));
}

static void fw_sha256_compress(fw_sha256_t *ctx, const uint8_t block[64])
{
    uint32_t w[64];
    uint32_t a;
    uint32_t b;
    uint32_t c;
    uint32_t d;
    uint32_t e;
    uint32_t f;
    uint32_t g;
    uint32_t h;
    size_t i;

    for (i = 0; i < 16u; i++) {
        w[i] = ((uint32_t)block[i * 4u] << 24) | ((uint32_t)block[i * 4u + 1u] << 16) |
               ((uint32_t)block[i * 4u + 2u] << 8) | (uint32_t)block[i * 4u + 3u];
    }
    for (i = 16u; i < 64u; i++) {
        uint32_t s0 = fw_rotr(w[i - 15u], 7u) ^ fw_rotr(w[i - 15u], 18u) ^ (w[i - 15u] >> 3);
        uint32_t s1 = fw_rotr(w[i - 2u], 17u) ^ fw_rotr(w[i - 2u], 19u) ^ (w[i - 2u] >> 10);
        w[i] = w[i - 16u] + s0 + w[i - 7u] + s1;
    }
    a = ctx->state[0];
    b = ctx->state[1];
    c = ctx->state[2];
    d = ctx->state[3];
    e = ctx->state[4];
    f = ctx->state[5];
    g = ctx->state[6];
    h = ctx->state[7];
    for (i = 0; i < 64u; i++) {
        uint32_t big_s1 = fw_rotr(e, 6u) ^ fw_rotr(e, 11u) ^ fw_rotr(e, 25u);
        uint32_t choose = (e & f) ^ ((~e) & g);
        uint32_t temp1 = h + big_s1 + choose + fw_sha256_k[i] + w[i];
        uint32_t big_s0 = fw_rotr(a, 2u) ^ fw_rotr(a, 13u) ^ fw_rotr(a, 22u);
        uint32_t majority = (a & b) ^ (a & c) ^ (b & c);
        uint32_t temp2 = big_s0 + majority;
        h = g;
        g = f;
        f = e;
        e = d + temp1;
        d = c;
        c = b;
        b = a;
        a = temp1 + temp2;
    }
    ctx->state[0] += a;
    ctx->state[1] += b;
    ctx->state[2] += c;
    ctx->state[3] += d;
    ctx->state[4] += e;
    ctx->state[5] += f;
    ctx->state[6] += g;
    ctx->state[7] += h;
    fw_zeroize(w, sizeof(w));
}

void fw_sha256_init(fw_sha256_t *ctx)
{
    if (ctx == NULL) {
        return;
    }
    ctx->state[0] = 0x6a09e667u;
    ctx->state[1] = 0xbb67ae85u;
    ctx->state[2] = 0x3c6ef372u;
    ctx->state[3] = 0xa54ff53au;
    ctx->state[4] = 0x510e527fu;
    ctx->state[5] = 0x9b05688cu;
    ctx->state[6] = 0x1f83d9abu;
    ctx->state[7] = 0x5be0cd19u;
    ctx->bit_len = 0u;
    ctx->block_len = 0u;
    fw_zeroize(ctx->block, sizeof(ctx->block));
}

void fw_sha256_update(fw_sha256_t *ctx, const uint8_t *data, size_t len)
{
    size_t offset = 0u;

    if (ctx == NULL || (data == NULL && len > 0u)) {
        return;
    }
    ctx->bit_len += (uint64_t)len * 8u;
    while (offset < len) {
        size_t room = 64u - ctx->block_len;
        size_t take = len - offset;
        if (take > room) {
            take = room;
        }
        memcpy(ctx->block + ctx->block_len, data + offset, take);
        ctx->block_len += take;
        offset += take;
        if (ctx->block_len == 64u) {
            fw_sha256_compress(ctx, ctx->block);
            ctx->block_len = 0u;
            fw_zeroize(ctx->block, sizeof(ctx->block));
        }
    }
}

void fw_sha256_final(fw_sha256_t *ctx, uint8_t out[FW_HASH_LEN])
{
    uint64_t total_bits;
    size_t i;

    if (ctx == NULL || out == NULL) {
        return;
    }
    total_bits = ctx->bit_len;
    ctx->block[ctx->block_len] = 0x80u;
    ctx->block_len++;
    if (ctx->block_len > 56u) {
        while (ctx->block_len < 64u) {
            ctx->block[ctx->block_len] = 0u;
            ctx->block_len++;
        }
        fw_sha256_compress(ctx, ctx->block);
        ctx->block_len = 0u;
    }
    while (ctx->block_len < 56u) {
        ctx->block[ctx->block_len] = 0u;
        ctx->block_len++;
    }
    for (i = 0; i < 8u; i++) {
        ctx->block[56u + i] = (uint8_t)(total_bits >> (56u - i * 8u));
    }
    fw_sha256_compress(ctx, ctx->block);
    for (i = 0; i < 8u; i++) {
        out[i * 4u] = (uint8_t)(ctx->state[i] >> 24);
        out[i * 4u + 1u] = (uint8_t)(ctx->state[i] >> 16);
        out[i * 4u + 2u] = (uint8_t)(ctx->state[i] >> 8);
        out[i * 4u + 3u] = (uint8_t)(ctx->state[i]);
    }
    fw_zeroize(ctx, sizeof(*ctx));
}

fw_status_t fw_sha256(const uint8_t *data, size_t len, uint8_t out[FW_HASH_LEN])
{
    fw_sha256_t ctx;

    if (out == NULL || (data == NULL && len > 0u)) {
        return FW_ERR_INVALID;
    }
    fw_sha256_init(&ctx);
    fw_sha256_update(&ctx, data, len);
    fw_sha256_final(&ctx, out);
    return FW_OK;
}

bool fw_hash_equal(const uint8_t a[FW_HASH_LEN], const uint8_t b[FW_HASH_LEN])
{
    uint8_t diff = 0u;
    size_t i;

    if (a == NULL || b == NULL) {
        return false;
    }
    for (i = 0; i < FW_HASH_LEN; i++) {
        diff = (uint8_t)(diff | (uint8_t)(a[i] ^ b[i]));
    }
    return diff == 0u;
}

uint32_t fw_crc32(const uint8_t *data, size_t len)
{
    uint32_t crc = 0xffffffffu;
    size_t i;
    uint32_t bit;

    if (data == NULL && len > 0u) {
        return 0u;
    }
    for (i = 0; i < len; i++) {
        crc ^= (uint32_t)data[i];
        for (bit = 0u; bit < 8u; bit++) {
            uint32_t mask = (uint32_t)(0u - (crc & 1u));
            crc = (crc >> 1) ^ (0xedb88320u & mask);
        }
    }
    return crc ^ 0xffffffffu;
}
