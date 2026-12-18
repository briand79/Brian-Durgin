#ifndef SECURE_UPDATE_H
#define SECURE_UPDATE_H

#include "bootloader.h"
#include "mldsa87.h"
#include "firmware_types.h"

typedef enum {
    FW_UPDATE_IDLE = 0,
    FW_UPDATE_RECEIVING,
    FW_UPDATE_VERIFYING,
    FW_UPDATE_READY_TO_APPLY,
    FW_UPDATE_APPLIED,
    FW_UPDATE_REJECTED
} fw_update_state_t;

typedef fw_status_t (*fw_signature_verify_fn)(void *ctx, const uint8_t *image, size_t image_len,
                                              const uint8_t *signature, size_t signature_len);

typedef struct {
    uint32_t version;
    uint32_t image_len;
    uint8_t expected_hash[FW_HASH_LEN];
    uint32_t quorum_approvals;
    uint32_t quorum_total;
    bool tests_passed;
} fw_update_manifest_t;

typedef struct {
    fw_update_state_t state;
    fw_update_manifest_t manifest;
    fw_signature_verify_fn verify_fn;
    void *verify_ctx;
    uint32_t current_version;
    fw_status_t last_error;
} fw_secure_update_t;

typedef struct {
    const uint8_t *public_key;
    size_t public_key_len;
    const uint8_t *context;
    size_t context_len;
} fw_mldsa87_verifier_t;

fw_status_t fw_signature_verify_mldsa87(void *ctx, const uint8_t *image, size_t image_len,
                                        const uint8_t *signature, size_t signature_len);
fw_status_t fw_secure_update_init(fw_secure_update_t *update, uint32_t current_version,
                                  fw_signature_verify_fn verify_fn, void *verify_ctx);
fw_status_t fw_secure_update_begin(fw_secure_update_t *update);
fw_status_t fw_secure_update_submit(fw_secure_update_t *update,
                                    const fw_update_manifest_t *manifest,
                                    const uint8_t *image, size_t image_len,
                                    const uint8_t *signature, size_t signature_len);
fw_status_t fw_secure_update_apply(fw_secure_update_t *update, fw_bootloader_t *boot,
                                   const uint8_t *image, size_t image_len);
fw_status_t fw_secure_update_abort(fw_secure_update_t *update);

#endif
