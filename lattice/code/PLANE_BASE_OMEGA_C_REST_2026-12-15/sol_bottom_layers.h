#ifndef SOL_BOTTOM_LAYERS_H
#define SOL_BOTTOM_LAYERS_H
#include "sol_lattice.h"
#define SOL_MAX_DRIVERS 16
#define SOL_MAX_LEDGER 256
typedef struct { const char *name; int version; int act; const unsigned char *payload; size_t payload_len; uint64_t digest; int signature_user_supply; } sol_boot_image_t;
typedef struct { int minimum_version; int failures; int booted_version; int booted_act; } sol_bootloader_t;
sol_status_t sol_boot_image_make(sol_boot_image_t *img, const char *name, int version, int act, const unsigned char *payload, size_t len);
sol_status_t sol_bootloader_verify_real(sol_bootloader_t *bl, const sol_boot_image_t *img);
sol_status_t sol_bootloader_boot_simulation(sol_bootloader_t *bl, const sol_boot_image_t *img);
typedef enum { SOL_FW_OFF=0, SOL_FW_RUNNING, SOL_FW_STOPPED, SOL_FW_ZEROIZED } sol_fw_state_t;
typedef struct { int act; sol_fw_state_t state; char slot; unsigned long watchdog_ticks; int all_stop; int zeroized; } sol_firmware_t;
sol_status_t sol_firmware_init(sol_firmware_t *fw, int act);
sol_status_t sol_firmware_start(sol_firmware_t *fw);
sol_status_t sol_firmware_tick(sol_firmware_t *fw);
sol_status_t sol_firmware_stage_update(sol_firmware_t *fw, char slot);
sol_status_t sol_firmware_all_stop(sol_firmware_t *fw);
sol_status_t sol_firmware_zeroize(sol_firmware_t *fw);
typedef enum { SOL_DRIVER_NETWORK_UDP=0, SOL_DRIVER_RECORD_ONLY } sol_driver_kind_t;
typedef struct { const char *name; sol_driver_kind_t kind; int act; int ready; int port; unsigned long sent_simulation; unsigned long records; } sol_driver_t;
typedef struct { sol_driver_t drivers[SOL_MAX_DRIVERS]; size_t count; } sol_driver_registry_t;
sol_status_t sol_driver_registry_add(sol_driver_registry_t *reg, const char *name, sol_driver_kind_t kind, int act, sol_driver_t **out);
sol_driver_t *sol_driver_registry_get(sol_driver_registry_t *reg, const char *name);
sol_status_t sol_network_send_simulation(sol_driver_t *drv, int destination_act, const unsigned char *payload, size_t len);
sol_status_t sol_record_driver_record(sol_driver_t *drv, int control, int scada);
typedef struct { uint64_t previous; uint64_t digest; int source_act; int destination_act; int law; int port; } sol_ledger_entry_t;
typedef struct { sol_ledger_entry_t entries[SOL_MAX_LEDGER]; size_t count; size_t capacity; uint64_t head; } sol_ledger_t;
sol_status_t sol_ledger_init(sol_ledger_t *ledger, size_t capacity);
sol_status_t sol_ledger_append(sol_ledger_t *ledger, int source_act, int destination_act, sol_law_t law, int control, int scada, size_t *out_index);
int sol_ledger_verify(const sol_ledger_t *ledger);
#endif
