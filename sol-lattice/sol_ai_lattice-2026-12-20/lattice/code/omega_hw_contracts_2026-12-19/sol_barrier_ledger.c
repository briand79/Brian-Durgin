#include "sol_barrier_ledger.h"
#include <string.h>
static void fnv1a_step(uint8_t out[8], const uint8_t prev[8], const sol_envelope_t *env) {
    uint64_t h = 0xcbf29ce484222325ULL;
    for (size_t i = 0; i < 8U; ++i) { h ^= prev[i]; h *= 0x100000001b3ULL; }
    h ^= env->seq; h *= 0x100000001b3ULL;
    h ^= env->epoch; h *= 0x100000001b3ULL;
    h ^= env->src_addr; h *= 0x100000001b3ULL;
    h ^= env->dst_addr; h *= 0x100000001b3ULL;
    for (size_t i = 0; i < sizeof(env->payload); ++i) { h ^= env->payload[i]; h *= 0x100000001b3ULL; }
    for (size_t i = 0; i < 8U; ++i) out[i] = (uint8_t)(h >> (i * 8U));
}
bool sol_route_valid(const sol_envelope_t *env) {
    if (env == NULL) return false;
    if (env->udp_port != SOL_UDP_PORT_RECORD) return false;
    if (env->src_addr == SOL_ANCHOR_ADDR || env->dst_addr == SOL_ANCHOR_ADDR) return false;
    if (env->src_addr == SOL_LOOPBACK_ACT || env->dst_addr == SOL_LOOPBACK_ACT) return false;
    if (env->src_addr > 255U || env->dst_addr > 255U) return false;
    return true;
}
bool sol_accept_envelope(sol_ledger_state_t *st, const sol_envelope_t *env, uint8_t out_hash[8]) {
    if (st == NULL || out_hash == NULL) return false;
    if (st->all_stop_latched) return false;
    if (!sol_route_valid(env)) return false;
    if (env->epoch < st->epoch) return false;
    if (env->epoch == st->epoch && env->seq <= st->last_seq) return false;
    fnv1a_step(out_hash, st->prev_hash, env);
    st->epoch = env->epoch;
    st->last_seq = env->seq;
    memcpy(st->prev_hash, out_hash, 8U);
    return true;
}
void sol_all_stop(sol_ledger_state_t *st) {
    if (st != NULL) st->all_stop_latched = true;
}
bool sol_clear_all_stop(sol_ledger_state_t *st, bool quorum_met, bool tests_pass, bool congress_authorised) {
    if (st == NULL) return false;
    if (!quorum_met || !tests_pass || !congress_authorised) return false;
    st->all_stop_latched = false;
    return true;
}
