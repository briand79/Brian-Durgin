#ifndef BOARD_FIXES_H
#define BOARD_FIXES_H
#include <stddef.h>
#include <stdint.h>
uint16_t bf_checksum(const uint8_t *data, size_t len);
int bf_eth_build(uint8_t *out, size_t cap, const uint8_t dst[6], const uint8_t src[6], uint16_t type, const uint8_t *payload, size_t len);
int bf_ipv4_udp_build(uint8_t *out, size_t cap, const uint8_t src[4], const uint8_t dst[4], uint16_t sport, uint16_t dport, const uint8_t *payload, size_t len);
int bf_wg_header(uint8_t out[16], uint32_t receiver, uint64_t counter);
int bf_replay_accept(uint64_t *high, uint64_t window[32], uint64_t counter);
int bf_ccid_build(uint8_t *out, size_t cap, uint8_t kind, uint8_t slot, uint8_t seq, const uint8_t *payload, size_t len);
int bf_se050_frame(uint8_t *out, size_t cap, const uint8_t *payload, size_t len);
int bf_se050_parse(const uint8_t *frame, size_t len, const uint8_t **payload, size_t *payload_len);
#endif
