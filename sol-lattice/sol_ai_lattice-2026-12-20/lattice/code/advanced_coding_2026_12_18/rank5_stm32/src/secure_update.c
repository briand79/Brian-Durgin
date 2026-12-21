#include "secure_update.h"

#include <string.h>

#include "hash.h"
#include "zeroize.h"

fw_status_t fw_signature_verify_mldsa87(void *ctx, const uint8_t *image, size_t image_len,
                                        const uint8_t *signature, size_t signature_len)
{
    const fw_mldsa87_verifier_t *verifier = (const fw_mldsa87_verifier_t *)ctx;

    if (image == NULL || image_len == 0u || signature == NULL || signature_len == 0u) {
        return FW_ERR_SIGNATURE;
    }
    if (verifier == NULL || verifier->public_key == NULL || verifier->public_key_len == 0u) {
        return FW_ERR_USER_SUPPLY;
    }
    if (verifier->public_key_len != FW_MLDSA87_PK_LEN ||
        signature_len != FW_MLDSA87_SIG_LEN ||
        verifier->context_len > FW_MLDSA87_CTX_MAX_LEN ||
        (verifier->context == NULL && verifier->context_len > 0u)) {
        return FW_ERR_SIGNATURE;
    }
    return fw_mldsa87_verify(verifier->public_key, verifier->public_key_len, image, image_len,
                             verifier->context, verifier->context_len, signature, signature_len);
}

fw_status_t fw_secure_update_init(fw_secure_update_t *update, uint32_t current_version,
                                  fw_signature_verify_fn verify_fn, void *verify_ctx)
{
    if (update == NULL) {
        return FW_ERR_INVALID;
    }
    memset(update, 0, sizeof(*update));
    update->state = FW_UPDATE_IDLE;
    update->verify_fn = verify_fn;
    update->verify_ctx = verify_ctx;
    update->current_version = current_version;
    update->last_error = FW_OK;
    return FW_OK;
}

fw_status_t fw_secure_update_begin(fw_secure_update_t *update)
{
    if (update == NULL) {
        return FW_ERR_INVALID;
    }
    if (update->state != FW_UPDATE_IDLE && update->state != FW_UPDATE_REJECTED &&
        update->state != FW_UPDATE_APPLIED) {
        return FW_ERR_STATE;
    }
    memset(&update->manifest, 0, sizeof(update->manifest));
    update->state = FW_UPDATE_RECEIVING;
    update->last_error = FW_OK;
    return FW_OK;
}

static fw_status_t fw_secure_update_reject(fw_secure_update_t *update, fw_status_t error)
{
    update->state = FW_UPDATE_REJECTED;
    update->last_error = error;
    return error;
}

fw_status_t fw_secure_update_submit(fw_secure_update_t *update,
                                    const fw_update_manifest_t *manifest,
                                    const uint8_t *image, size_t image_len,
                                    const uint8_t *signature, size_t signature_len)
{
    uint8_t digest[FW_HASH_LEN];
    fw_status_t status;
    bool hash_matches;

    if (update == NULL || manifest == NULL || image == NULL || image_len == 0u ||
        image_len > FW_SLOT_IMAGE_MAX) {
        return FW_ERR_INVALID;
    }
    if (update->state != FW_UPDATE_RECEIVING) {
        return FW_ERR_STATE;
    }
    update->manifest = *manifest;
    update->state = FW_UPDATE_VERIFYING;
    if (manifest->image_len != image_len) {
        return fw_secure_update_reject(update, FW_ERR_INVALID);
    }
    if (manifest->version <= update->current_version) {
        return fw_secure_update_reject(update, FW_ERR_ROLLBACK_VERSION);
    }
    status = fw_sha256(image, image_len, digest);
    if (status != FW_OK) {
        return fw_secure_update_reject(update, status);
    }
    hash_matches = fw_hash_equal(digest, manifest->expected_hash);
    fw_zeroize(digest, sizeof(digest));
    if (!hash_matches) {
        return fw_secure_update_reject(update, FW_ERR_HASH);
    }
    if (signature == NULL || signature_len == 0u) {
        return fw_secure_update_reject(update, FW_ERR_SIGNATURE);
    }
    if (update->verify_fn == NULL) {
        return fw_secure_update_reject(update, FW_ERR_USER_SUPPLY);
    }
    status = update->verify_fn(update->verify_ctx, image, image_len, signature, signature_len);
    if (status != FW_OK) {
        return fw_secure_update_reject(update, status);
    }
    if (manifest->quorum_total != FW_QUORUM_TOTAL ||
        manifest->quorum_approvals < FW_QUORUM_REQUIRED ||
        manifest->quorum_approvals > manifest->quorum_total) {
        return fw_secure_update_reject(update, FW_ERR_QUORUM);
    }
    if (!manifest->tests_passed) {
        return fw_secure_update_reject(update, FW_ERR_TEST_GATE);
    }
    update->state = FW_UPDATE_READY_TO_APPLY;
    update->last_error = FW_OK;
    return FW_OK;
}

fw_status_t fw_secure_update_apply(fw_secure_update_t *update, fw_bootloader_t *boot,
                                   const uint8_t *image, size_t image_len)
{
    fw_slot_t target;
    fw_status_t status;
    uint8_t digest[FW_HASH_LEN];
    bool hash_matches;

    if (update == NULL || boot == NULL || image == NULL || image_len == 0u) {
        return FW_ERR_INVALID;
    }
    if (update->state != FW_UPDATE_READY_TO_APPLY) {
        return FW_ERR_STATE;
    }
    if (image_len != update->manifest.image_len) {
        return fw_secure_update_reject(update, FW_ERR_INVALID);
    }
    status = fw_sha256(image, image_len, digest);
    if (status != FW_OK) {
        return fw_secure_update_reject(update, status);
    }
    hash_matches = fw_hash_equal(digest, update->manifest.expected_hash);
    fw_zeroize(digest, sizeof(digest));
    if (!hash_matches) {
        return fw_secure_update_reject(update, FW_ERR_HASH);
    }
    target = fw_bootloader_other_slot(boot->active);
    status = fw_bootloader_install(boot, target, update->manifest.version, image, image_len);
    if (status != FW_OK) {
        return fw_secure_update_reject(update, status);
    }
    status = fw_bootloader_set_pending(boot, target);
    if (status != FW_OK) {
        return fw_secure_update_reject(update, status);
    }
    update->current_version = update->manifest.version;
    update->state = FW_UPDATE_APPLIED;
    update->last_error = FW_OK;
    return FW_OK;
}

fw_status_t fw_secure_update_abort(fw_secure_update_t *update)
{
    if (update == NULL) {
        return FW_ERR_INVALID;
    }
    memset(&update->manifest, 0, sizeof(update->manifest));
    update->state = FW_UPDATE_IDLE;
    update->last_error = FW_OK;
    return FW_OK;
}
