#include "sol_frame.h"
#include <string.h>
static uint16_t read_u16(const uint8_t *p) { return (uint16_t)(((uint16_t)p[0] << 8) | p[1]); }
static uint32_t read_u32(const uint8_t *p) { return ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16) | ((uint32_t)p[2] << 8) | p[3]; }
static int64_t read_i64(const uint8_t *p) { uint64_t v = 0; int i; for (i = 0; i < 8; i++) { v = (v << 8) | p[i]; } return (int64_t)v; }
static int addressable(uint16_t act) { return act >= 1 && act <= 255; }
sol_frame_status_t sol_frame_parse(const uint8_t *data, size_t len, sol_frame_view_t *out) {
    size_t approvals_end;
    size_t payload_end;
    size_t digest_end;
    size_t i;
    size_t j;
    if (data == NULL || out == NULL) { return SOL_FRAME_ERR_ARG; }
    memset(out, 0, sizeof(*out));
    if (len < SOL_FRAME_HEADER_BYTES + SOL_FRAME_DIGEST_BYTES + 2) { return SOL_FRAME_ERR_TRUNCATED; }
    if (memcmp(data, "SOL1", 4) != 0) { return SOL_FRAME_ERR_MAGIC; }
    if (data[4] != 1) { return SOL_FRAME_ERR_VERSION; }
    out->law_index = data[5];
    out->flags = data[6];
    out->msg_type = data[7];
    if (out->law_index > 8) { return SOL_FRAME_ERR_LAW; }
    if ((out->flags & (uint8_t)~7u) != 0) { return SOL_FRAME_ERR_FLAGS; }
    if (out->msg_type > 5) { return SOL_FRAME_ERR_FLAGS; }
    out->source_act = read_u16(data + 8);
    out->destination_act = read_u16(data + 10);
    out->approval_count = read_u16(data + 12);
    out->payload_len = read_u32(data + 14);
    out->timestamp_ms = read_i64(data + 18);
    if (!addressable(out->source_act) || !addressable(out->destination_act)) { return SOL_FRAME_ERR_ACT; }
    if (out->approval_count > SOL_FRAME_MAX_APPROVALS) { return SOL_FRAME_ERR_APPROVALS; }
    if (out->payload_len > SOL_FRAME_MAX_PAYLOAD) { return SOL_FRAME_ERR_PAYLOAD; }
    approvals_end = SOL_FRAME_HEADER_BYTES + (size_t)out->approval_count * 2;
    payload_end = approvals_end + out->payload_len;
    digest_end = payload_end + SOL_FRAME_DIGEST_BYTES;
    if (len < digest_end + 2) { return SOL_FRAME_ERR_TRUNCATED; }
    out->approvals = data + SOL_FRAME_HEADER_BYTES;
    out->payload = data + approvals_end;
    for (i = 0; i < out->approval_count; i++) {
        uint16_t approver = read_u16(out->approvals + i * 2);
        if (!addressable(approver)) { return SOL_FRAME_ERR_ACT; }
        for (j = 0; j < i; j++) {
            if (read_u16(out->approvals + j * 2) == approver) { return SOL_FRAME_ERR_APPROVALS; }
        }
    }
    if ((out->flags & 1u) != 0 && out->approval_count < SOL_FRAME_CRITICAL_QUORUM) { return SOL_FRAME_ERR_APPROVALS; }
    out->signature_len = read_u16(data + digest_end);
    if (out->signature_len != 0 && out->signature_len != SOL_ML_DSA_87_SIGNATURE_BYTES) { return SOL_FRAME_ERR_SIGNATURE; }
    if (len != digest_end + 2 + out->signature_len) { return SOL_FRAME_ERR_LENGTH; }
    return SOL_FRAME_OK;
}
uint16_t sol_frame_approval_at(const sol_frame_view_t *view, size_t index) {
    if (view == NULL || index >= view->approval_count) { return 0; }
    return read_u16(view->approvals + index * 2);
}
