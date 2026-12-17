

#ifndef PLANE_OMEGA_BOOTLOADER_H
#define PLANE_OMEGA_BOOTLOADER_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef enum { BOOT_OK=0, BOOT_ERR_ARG, BOOT_ERR_SOL, BOOT_ERR_ACT,
               BOOT_ERR_DIGEST, BOOT_ERR_ROLLBACK, BOOT_ERR_USER_SUPPLY,
               BOOT_ERR_SIGNATURE, BOOT_ERR_LAW7, BOOT_ERR_TAMPER,
               BOOT_ERR_RECOVERY } boot_status_t;
#define BOOT_DIGEST_LEN 32
#define BOOT_MEASUREMENT_LEN 32
typedef struct {
  const char *name; uint32_t version; int act; char slot;
  const uint8_t *payload; size_t payload_len;
  uint8_t digest[BOOT_DIGEST_LEN];
  int signature_user_supply;
} boot_image_t;

typedef int (*boot_hash_fn)(const uint8_t *data, size_t len, uint8_t out[BOOT_DIGEST_LEN]);
typedef int (*boot_verify_fn)(const boot_image_t *img);
typedef struct {
  uint32_t anti_rollback_floor;
  uint32_t boot_attempts, max_attempts;
  char active_slot, pending_slot;
  uint8_t measurement[BOOT_MEASUREMENT_LEN];
  int recovery_mode, law7_authorized, tamper_latched;
  boot_hash_fn hash; boot_verify_fn verify;
} bootloader_t;
void bootloader_init(bootloader_t *bl, boot_hash_fn hash, boot_verify_fn verify);

boot_status_t bootloader_measure(bootloader_t *bl, const uint8_t stage[BOOT_DIGEST_LEN]);
boot_status_t bootloader_verify_real(bootloader_t *bl, const boot_image_t *img);
boot_status_t bootloader_boot_simulation(bootloader_t *bl, const boot_image_t *img,
                                         char *booted_slot);

boot_status_t bootloader_stage(bootloader_t *bl, const boot_image_t *img);
boot_status_t bootloader_confirm_good(bootloader_t *bl, uint32_t version);

boot_status_t bootloader_enter_recovery(bootloader_t *bl, const char *reason);

boot_status_t bootloader_law7_check(const bootloader_t *bl,
                                    int steward_enrolled, int external_authorization);
#ifdef __cplusplus
}
#endif
#endif
