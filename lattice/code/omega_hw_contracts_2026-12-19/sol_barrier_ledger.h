#ifndef SOL_BARRIER_LEDGER_H
#define SOL_BARRIER_LEDGER_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define SOL_UDP_PORT_RECORD 50255U
#define SOL_ANCHOR_ADDR 0U
#define SOL_LOOPBACK_ACT 256U
typedef struct {
    uint16_t udp_port;
    uint16_t src_addr;
    uint16_t dst_addr;
    uint64_t seq;
    uint64_t epoch;
    uint8_t payload[16];
} sol_envelope_t;
typedef struct {
    uint64_t last_seq;
    uint64_t epoch;
    uint8_t prev_hash[8];
    bool all_stop_latched;
} sol_ledger_state_t;
bool sol_route_valid(const sol_envelope_t *env);
bool sol_accept_envelope(sol_ledger_state_t *st, const sol_envelope_t *env, uint8_t out_hash[8]);
void sol_all_stop(sol_ledger_state_t *st);
bool sol_clear_all_stop(sol_ledger_state_t *st, bool quorum_met, bool tests_pass, bool congress_authorised);
#endif
