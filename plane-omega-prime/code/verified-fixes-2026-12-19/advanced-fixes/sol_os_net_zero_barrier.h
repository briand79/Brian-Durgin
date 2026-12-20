#ifndef SOL_OS_NET_ZERO_BARRIER_H
#define SOL_OS_NET_ZERO_BARRIER_H
#include "sol_bottom_layers.h"
#define SOL_MAX_TASKS 32
#define SOL_MAX_NONCES 256
typedef struct { const char *name; int act; sol_band_t band; sol_law_t law; } sol_task_t;
typedef struct { int source_act; int destination_act; sol_law_t law; const unsigned char *payload; size_t payload_len; unsigned long nonce; int port; int key_user_supply; uint64_t simulation_tag; } sol_envelope_t;
typedef struct { int act; sol_ledger_t *ledger; sol_driver_t *network; sol_task_t tasks[SOL_MAX_TASKS]; size_t task_count; unsigned long seen[SOL_MAX_NONCES]; size_t seen_count; unsigned long dispatched[SOL_MAX_NONCES]; size_t dispatched_count; } sol_os_t;
sol_status_t sol_os_init(sol_os_t *os, int act, sol_ledger_t *ledger, sol_driver_t *network);
sol_status_t sol_os_register_task(sol_os_t *os, const char *name, int act, sol_law_t law);
sol_status_t sol_os_make_envelope_simulation(sol_os_t *os, int destination_act, sol_law_t law, const unsigned char *payload, size_t len, unsigned long nonce, sol_envelope_t *out);
sol_status_t sol_os_dispatch_simulation(sol_os_t *os, const sol_envelope_t *env, size_t *out_ledger_index);
typedef struct { sol_sector_t sector; int prefix; int act; sol_band_t band; int control; int scada; int observation_only; } sol_zero_barrier_record_t;
sol_status_t sol_zero_barrier_route(sol_sector_t sector, int prefix, sol_zero_barrier_record_t *out);
sol_status_t sol_zero_barrier_accept(int act, int control, int scada);
sol_status_t sol_postal_prefix(const char *value, int *out_prefix);
sol_status_t sol_telephone_prefix(const char *value, int *out_prefix);
#endif
