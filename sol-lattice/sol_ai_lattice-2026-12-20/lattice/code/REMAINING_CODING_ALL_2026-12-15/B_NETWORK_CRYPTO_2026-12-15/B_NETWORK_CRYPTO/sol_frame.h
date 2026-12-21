#ifndef SOL_FRAME_H
#define SOL_FRAME_H
#include <stddef.h>
#include <stdint.h>
#define SOL_UDP_PORT 50255
#define SOL_FRAME_HEADER_BYTES 42
#define SOL_FRAME_DIGEST_BYTES 32
#define SOL_FRAME_MAX_PAYLOAD 65536
#define SOL_FRAME_MAX_APPROVALS 64
#define SOL_FRAME_CRITICAL_QUORUM 7
#define SOL_ML_DSA_87_SIGNATURE_BYTES 4627
typedef enum { SOL_FRAME_OK = 0, SOL_FRAME_ERR_ARG, SOL_FRAME_ERR_MAGIC, SOL_FRAME_ERR_VERSION, SOL_FRAME_ERR_LAW, SOL_FRAME_ERR_FLAGS, SOL_FRAME_ERR_ACT, SOL_FRAME_ERR_APPROVALS, SOL_FRAME_ERR_PAYLOAD, SOL_FRAME_ERR_TRUNCATED, SOL_FRAME_ERR_SIGNATURE, SOL_FRAME_ERR_LENGTH } sol_frame_status_t;
typedef struct { uint8_t law_index; uint8_t flags; uint8_t msg_type; uint16_t source_act; uint16_t destination_act; uint16_t approval_count; uint32_t payload_len; int64_t timestamp_ms; const uint8_t *approvals; const uint8_t *payload; uint16_t signature_len; } sol_frame_view_t;
sol_frame_status_t sol_frame_parse(const uint8_t *data, size_t len, sol_frame_view_t *out);
uint16_t sol_frame_approval_at(const sol_frame_view_t *view, size_t index);
#endif
