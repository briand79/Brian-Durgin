#include "sol_frame.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static void put_u16(uint8_t *p, uint16_t v) { p[0] = (uint8_t)(v >> 8); p[1] = (uint8_t)v; }
static void put_u32(uint8_t *p, uint32_t v) { p[0] = (uint8_t)(v >> 24); p[1] = (uint8_t)(v >> 16); p[2] = (uint8_t)(v >> 8); p[3] = (uint8_t)v; }
static size_t build(uint8_t *buf, uint16_t approvals, uint8_t flags, uint16_t source) {
    size_t i;
    size_t pos;
    memset(buf, 0, 512);
    memcpy(buf, "SOL1", 4);
    buf[4] = 1;
    buf[5] = 6;
    buf[6] = flags;
    buf[7] = 0;
    put_u16(buf + 8, source);
    put_u16(buf + 10, 255);
    put_u16(buf + 12, approvals);
    put_u32(buf + 14, 2);
    for (i = 0; i < approvals; i++) { put_u16(buf + SOL_FRAME_HEADER_BYTES + i * 2, (uint16_t)(i + 1)); }
    pos = SOL_FRAME_HEADER_BYTES + (size_t)approvals * 2;
    buf[pos] = 'h';
    buf[pos + 1] = 'i';
    pos += 2 + SOL_FRAME_DIGEST_BYTES;
    put_u16(buf + pos, 0);
    return pos + 2;
}
int main(void) {
    uint8_t buf[512];
    sol_frame_view_t view;
    size_t len;
    int passed = 0;
    len = build(buf, 11, 5, 1);
    assert(sol_frame_parse(buf, len, &view) == SOL_FRAME_OK);
    assert(view.approval_count == 11);
    assert(sol_frame_approval_at(&view, 10) == 11);
    passed += 3;
    len = build(buf, 32, 5, 1);
    assert(sol_frame_parse(buf, len, &view) == SOL_FRAME_OK && view.approval_count == 32);
    passed += 1;
    len = build(buf, 6, 5, 1);
    assert(sol_frame_parse(buf, len, &view) == SOL_FRAME_ERR_APPROVALS);
    passed += 1;
    len = build(buf, 11, 5, 0);
    assert(sol_frame_parse(buf, len, &view) == SOL_FRAME_ERR_ACT);
    passed += 1;
    len = build(buf, 11, 5, 256);
    assert(sol_frame_parse(buf, len, &view) == SOL_FRAME_ERR_ACT);
    passed += 1;
    len = build(buf, 11, 5, 1);
    assert(sol_frame_parse(buf, len - 1, &view) != SOL_FRAME_OK);
    passed += 1;
    assert(SOL_UDP_PORT == 50255);
    passed += 1;
    printf("C frame tests passed: %d\n", passed);
    return 0;
}
