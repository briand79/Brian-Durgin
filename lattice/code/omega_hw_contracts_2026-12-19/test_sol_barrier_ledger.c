#include "sol_barrier_ledger.h"
#include <assert.h>
#include <string.h>
int main(void) {
    sol_ledger_state_t st = {0};
    uint8_t h1[8] = {0};
    uint8_t h2[8] = {0};
    uint8_t h_bad[8] = {0};
    sol_envelope_t e1 = {SOL_UDP_PORT_RECORD, 1U, 16U, 1ULL, 1ULL, {1, 2, 3}};
    sol_envelope_t e_replay = e1;
    sol_envelope_t e_sol0 = {SOL_UDP_PORT_RECORD, SOL_ANCHOR_ADDR, 16U, 2ULL, 1ULL, {4}};
    sol_envelope_t e_dst_sol0 = {SOL_UDP_PORT_RECORD, 1U, SOL_ANCHOR_ADDR, 2ULL, 1ULL, {4}};
    sol_envelope_t e_act256 = {SOL_UDP_PORT_RECORD, SOL_LOOPBACK_ACT, 16U, 2ULL, 1ULL, {5}};
    sol_envelope_t e_dst_256 = {SOL_UDP_PORT_RECORD, 1U, SOL_LOOPBACK_ACT, 2ULL, 1ULL, {5}};
    sol_envelope_t e_rollback = {SOL_UDP_PORT_RECORD, 1U, 16U, 2ULL, 0ULL, {6}};
    sol_envelope_t e_port = {51820U, 1U, 16U, 2ULL, 1ULL, {7}};
    sol_envelope_t e2 = {SOL_UDP_PORT_RECORD, 1U, 16U, 2ULL, 1ULL, {8, 9}};
    assert(sol_accept_envelope(&st, &e1, h1));
    assert(!sol_accept_envelope(&st, &e_replay, h_bad));
    assert(!sol_accept_envelope(&st, &e_sol0, h_bad));
    assert(!sol_accept_envelope(&st, &e_dst_sol0, h_bad));
    assert(!sol_accept_envelope(&st, &e_act256, h_bad));
    assert(!sol_accept_envelope(&st, &e_dst_256, h_bad));
    assert(!sol_accept_envelope(&st, &e_rollback, h_bad));
    assert(!sol_accept_envelope(&st, &e_port, h_bad));
    assert(sol_accept_envelope(&st, &e2, h2));
    assert(memcmp(st.prev_hash, h2, 8U) == 0);
    assert(memcmp(h1, h2, 8U) != 0);
    sol_all_stop(&st);
    sol_envelope_t e3 = {SOL_UDP_PORT_RECORD, 1U, 16U, 3ULL, 1ULL, {10}};
    assert(!sol_accept_envelope(&st, &e3, h_bad));
    assert(!sol_clear_all_stop(&st, true, true, false));
    assert(sol_clear_all_stop(&st, true, true, true));
    assert(sol_accept_envelope(&st, &e3, h_bad));
    return 0;
}
