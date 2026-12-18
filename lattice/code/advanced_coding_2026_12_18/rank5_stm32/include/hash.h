#ifndef HASH_H
#define HASH_H

#include "firmware_types.h"

typedef struct {
    uint32_t state[8];
    uint64_t bit_len;
    uint8_t block[64];
    size_t block_len;
} fw_sha256_t;

void fw_sha256_init(fw_sha256_t *ctx);
void fw_sha256_update(fw_sha256_t *ctx, const uint8_t *data, size_t len);
void fw_sha256_final(fw_sha256_t *ctx, uint8_t out[FW_HASH_LEN]);
fw_status_t fw_sha256(const uint8_t *data, size_t len, uint8_t out[FW_HASH_LEN]);
bool fw_hash_equal(const uint8_t a[FW_HASH_LEN], const uint8_t b[FW_HASH_LEN]);
uint32_t fw_crc32(const uint8_t *data, size_t len);

#endif
