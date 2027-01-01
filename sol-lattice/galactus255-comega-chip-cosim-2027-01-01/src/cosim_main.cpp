// cosim_main.cpp - full-stack co-simulation driver: the Plane Base Omega C
// core (C Omega side, driven through the same library interface the C Omega
// command console uses) acting WITH the simulated chip (the Verilated
// galactus255_top wired board top + Q9 advisory wrapper) through the bridge
// in chip_bridge.cpp.
//
// The scenario is data, not code: scenario.txt lists steps, actions and
// checks; this driver executes them in order, prints every action and every
// check with its actual value, and reports PASS/FAIL per step. Any step that
// behaves contrary to the designs is left exactly as observed - a finding.
//
// Honest labels: this is a co-simulation of the designs on one host. The chip
// is its RTL model, not silicon. Nothing is flashed. Test keys and filed
// test vectors only; no real keys exist here (hardware key material is
// USER_SUPPLY by design and the C core reports exactly that).
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <sstream>
#include <string>
#include <vector>

#include "aead.h"
#include "chip_bridge.h"
#include "verilated.h"
#include "Vgalactus255_top.h"

extern "C" {
#include "sol_bottom_layers.h"
#include "sol_os_net_zero_barrier.h"
#include "sol_hw_trust.h"
#include "sol_plane_base_omega.h"
}

// TB_AEAD_KEY from g255_test_params.vh (public test key of record). The
// chip's key store holds this key byte-reversed (keystore.hex offset 0
// starts c5 01 4f ...), and the AEAD engine consumes it in key-store order,
// so the host side seals with the key in key-store byte order.
static const uint8_t TB_AEAD_KEY[32] = {
    0x87, 0x4e, 0xd3, 0xe1, 0x3a, 0xf6, 0x60, 0x1a, 0xc2, 0xb4, 0x69, 0x11,
    0x04, 0x23, 0xcc, 0x71, 0x5a, 0xdb, 0x21, 0x53, 0xd0, 0xbb, 0x06, 0x79,
    0x64, 0x69, 0xfa, 0x04, 0xd0, 0x4f, 0x01, 0xc5};

static void chip_aead_key(uint8_t out[32]) {
    for (int i = 0; i < 32; i++) out[i] = TB_AEAD_KEY[31 - i];
}

static Chip* g_chip = nullptr;

// ---------------------------------------------------------------- C side state
static sol_driver_registry_t g_reg;
static sol_driver_t* g_net = nullptr;
static sol_ledger_t g_ledger;
static sol_os_t g_os;
static sol_plane_base_t g_base;
static sol_hw_trust_t g_trust;
static sol_envelope_t g_env;
static bool g_have_env = false;
static uint32_t g_q9_word = 0;
static bool g_have_q9_word = false;
static uint32_t g_last_q9_out = 0;
static Chip::Q9Result g_last_q9;

// AEAD self-test facts reused by SEND_BCAST_OWN
static uint32_t g_tok_src = 0, g_tok_seq = 0, g_tok_envnonce = 0;
static bool g_selftest_done = false;
static uint64_t g_max_aead_nonce = 0;
static std::string g_out_bcast_path;

// ---------------------------------------------------------------- log plumbing
static int g_pass = 0, g_fail = 0;
static int g_step = 0, g_step_fail0 = 0;

static void logf_(const char* fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    vprintf(fmt, ap);
    va_end(ap);
    fflush(stdout);
}

// The C library has no status-name helper; names follow sol_lattice.h order.
static const char* status_name(sol_status_t st) {
    static const char* names[] = {
        "SOL_OK", "SOL_ERR_ARG", "SOL_ERR_SOL", "SOL_ERR_LOOPBACK",
        "SOL_ERR_ACT", "SOL_ERR_LAW", "SOL_ERR_CONTROL", "SOL_ERR_REPLAY",
        "SOL_ERR_STATE", "SOL_ERR_CAPACITY", "SOL_ERR_DIGEST",
        "SOL_ERR_ROLLBACK", "SOL_ERR_USER_SUPPLY", "SOL_ERR_HARDWARE"};
    int v = (int)st;
    if (v < 0 || v >= (int)(sizeof(names) / sizeof(names[0]))) return "SOL_ERR_UNKNOWN";
    return names[v];
}

// Track the highest AEAD outer nonce among packets actually sent, so a
// packet sealed by the bridge itself always uses a fresh one.
static void note_sent_packet(const std::vector<uint8_t>& pkt) {
    if (pkt.size() >= 24) {
        uint64_t n = 0;
        for (int i = 0; i < 8; i++) n = (n << 8) | pkt[16 + i]; // low 64 bits of the 96-bit nonce
        // Nonces of record are small counters in the last 4 bytes; take them whole:
        uint64_t full = 0;
        for (int i = 0; i < 12; i++) full = full * 256 + pkt[12 + i];
        (void)n;
        if (full > g_max_aead_nonce) g_max_aead_nonce = full;
    }
}

// ---------------------------------------------------------------- DO actions
static std::string do_c_boot() {
    sol_status_t st;
    memset(&g_reg, 0, sizeof(g_reg)); // same setup as the C package's own runner
    st = sol_driver_registry_add(&g_reg, "network", SOL_DRIVER_NETWORK_UDP, 1, &g_net);
    if (st != SOL_OK) return status_name(st);
    st = sol_ledger_init(&g_ledger, 16);
    if (st != SOL_OK) return status_name(st);
    st = sol_os_init(&g_os, 1, &g_ledger, g_net);
    if (st != SOL_OK) return status_name(st);
    st = sol_plane_base_init(&g_base);
    if (st != SOL_OK) return status_name(st);
    sol_hw_trust_init_user_supply(&g_trust);
    logf_("  C core: os act=%d, driver '%s' port=%d, ledger capacity=%u\n",
          g_os.act, g_net->name, SOL_UDP_PORT, (unsigned)g_ledger.capacity);
    logf_("  C core: hardware key ready = %d (0 by design: key material is "
          "USER_SUPPLY; no real keys exist in this simulation)\n",
          sol_hw_trust_key_ready(&g_trust));
    return "SOL_OK";
}

static std::string do_aead_selftest() {
    bool ok = true;
    uint8_t key[32];
    chip_aead_key(key);
    const char* names[3] = {"t_ok", "c_seq", "c_final"};
    for (int i = 0; i < 3; i++) {
        std::vector<uint8_t> pkt = Chip::read_hex_bytes(g_chip->vec_op + "/pkt_" + names[i] + ".hex");
        std::vector<uint8_t> body;
        bool verified = aead::open(key, pkt.data(), pkt.size(), &body);
        std::vector<uint8_t> resealed;
        if (verified) resealed = aead::seal(key, pkt.data(), pkt.data() + 12, body.data(), body.size());
        bool same = verified && resealed == pkt;
        logf_("  bridge AEAD: pkt_%s tag %s, re-sealed bytes %s the filed vector\n",
              names[i], verified ? "VERIFIES" : "DOES NOT VERIFY",
              same ? "IDENTICAL to" : "DIFFER from");
        if (!same) ok = false;
        if (i == 0 && verified && body.size() >= 17) {
            // envelope body layout (env_pkt.vh build_pkt, bytes 12.. of the
            // plaintext datagram): src, dst, seq[4] BE, nonce[4] BE,
            // ttl[2] BE, issued[4] BE, eff, payload...
            g_tok_src = body[0];
            g_tok_seq = ((uint32_t)body[2] << 24) | ((uint32_t)body[3] << 16) |
                        ((uint32_t)body[4] << 8) | body[5];
            g_tok_envnonce = ((uint32_t)body[6] << 24) | ((uint32_t)body[7] << 16) |
                             ((uint32_t)body[8] << 8) | body[9];
            logf_("  bridge AEAD: pkt_t_ok envelope body: src=%u dst=%u seq=%u "
                  "envelope-nonce=0x%08x ttl=%u issued=%u eff=0x%02x\n",
                  body[0], body[1], g_tok_seq, g_tok_envnonce,
                  ((unsigned)body[10] << 8) | body[11],
                  ((unsigned)body[12] << 24) | ((unsigned)body[13] << 16) |
                      ((unsigned)body[14] << 8) | body[15],
                  body[16]);
        }
    }
    std::vector<uint8_t> bcast = Chip::read_hex_bytes(g_chip->vec_op + "/pkt_c_bcast.hex");
    bool bcast_ok = aead::open(key, bcast.data(), bcast.size(), nullptr);
    logf_("  bridge AEAD: filed pkt_c_bcast does %s under the test key of "
          "record (it is the red-team campaign's attacker-key forgery, so the "
          "bridge seals its own genuine broadcast in step 6 instead)\n",
          bcast_ok ? "VERIFY (unexpected)" : "NOT verify");
    if (bcast_ok) ok = false;
    g_selftest_done = true;
    return ok ? "REPRODUCED" : "FAILED";
}

static std::string do_send_bcast_own() {
    if (!g_selftest_done) return "NO_SELFTEST";
    uint64_t outer_nonce = g_max_aead_nonce + 1;
    uint32_t seq = g_tok_seq + 1000;
    uint32_t env_nonce = g_tok_envnonce + 1000;
    uint32_t issued = g_chip->rd(R_NOW_S);
    // header plen counts the whole wire datagram minus the 12-byte header,
    // as in the filed vectors (pkt_t_ok: plen 49 for a 61-byte datagram).
    uint8_t header[12] = {'G', '2', '5', '5', 1, 0x01, 0, 0, 0, 0, 0, 49};
    // envelope body layout per env_pkt.vh build_pkt (plaintext bytes 12..)
    uint8_t body[21];
    body[0] = (uint8_t)g_tok_src;      // src: the node identity used by the filed vectors
    body[1] = 0xFF;                    // dst: broadcast - the all-stop address
    body[2] = (uint8_t)(seq >> 24); body[3] = (uint8_t)(seq >> 16);
    body[4] = (uint8_t)(seq >> 8);  body[5] = (uint8_t)seq;
    body[6] = (uint8_t)(env_nonce >> 24); body[7] = (uint8_t)(env_nonce >> 16);
    body[8] = (uint8_t)(env_nonce >> 8);  body[9] = (uint8_t)env_nonce;
    body[10] = (300 >> 8) & 0xFF; body[11] = 300 & 0xFF;   // ttl 300 s
    body[12] = (uint8_t)(issued >> 24); body[13] = (uint8_t)(issued >> 16);
    body[14] = (uint8_t)(issued >> 8);  body[15] = (uint8_t)issued;
    body[16] = 0x80;                   // effects: declaration present, no Law 0/1 bits
    for (int j = 0; j < 4; j++) body[17 + j] = (uint8_t)(j ^ 0x5A);
    uint8_t nonce[12] = {0};
    for (int i = 0; i < 8; i++) nonce[11 - i] = (uint8_t)(outer_nonce >> (8 * i));
    uint8_t key[32];
    chip_aead_key(key);
    std::vector<uint8_t> pkt = aead::seal(key, header, nonce, body, sizeof(body));
    logf_("  bridge sealed its own broadcast datagram: src=%u dst=0xFF seq=%u "
          "envelope-nonce=0x%08x AEAD-nonce=%llu issued=%u eff=0x80 (test key)\n",
          body[0], seq, env_nonce, (unsigned long long)outer_nonce, issued);
    if (!g_out_bcast_path.empty()) {
        FILE* f = fopen(g_out_bcast_path.c_str(), "w");
        if (f) {
            for (uint8_t b : pkt) fprintf(f, "%02x\n", b);
            fclose(f);
            logf_("  broadcast datagram bytes written to %s\n", g_out_bcast_path.c_str());
        }
    }
    uint32_t env = g_chip->send_bytes(pkt);
    note_sent_packet(pkt);
    char buf[32];
    snprintf(buf, sizeof(buf), "ENV_0x%02X", env & 0xFFu);
    return buf;
}

static std::string do_command(const std::vector<std::string>& a) {
    const std::string& c = a[0];
    if (c == "C_BOOT") return do_c_boot();
    if (c == "CHIP_BOOT") { g_chip->boot(); return "BOOTED"; }
    if (c == "AEAD_SELFTEST") return do_aead_selftest();
    if (c == "SEAL") { char b[32]; snprintf(b, sizeof(b), "CR_RESULT_%d", g_chip->crypto_seal()); return b; }
    if (c == "SET_NOW") { g_chip->wr(R_NOW_S, (uint32_t)strtoul(a[1].c_str(), nullptr, 0)); return "OK"; }
    if (c == "C_ENVELOPE") {
        static const unsigned char payload[] = "COSIM STACK DATAGRAM";
        uint64_t nonce = strtoull(a[1].c_str(), nullptr, 0);
        sol_status_t st = sol_os_make_envelope_simulation(&g_os, 16, SOL_LAW_6_TRANSPARENCY,
                                                          payload, sizeof(payload) - 1, nonce, &g_env);
        if (st == SOL_OK) {
            g_have_env = true;
            logf_("  C core composed envelope: src=%d dst=%d law=%d nonce=%llu payload=%u bytes "
                  "(C library model; wire sealing is the chip link's AEAD, exercised in the RTL)\n",
                  g_env.source_act, g_env.destination_act, g_env.law,
                  (unsigned long long)g_env.nonce, (unsigned)g_env.payload_len);
        }
        return status_name(st);
    }
    if (c == "C_DISPATCH") {
        if (!g_have_env) return "NO_ENVELOPE";
        size_t idx = 0;
        sol_status_t st = sol_os_dispatch_simulation(&g_os, &g_env, &idx);
        if (st != SOL_OK) return status_name(st);
        char b[32]; snprintf(b, sizeof(b), "LEDGER_IDX_%zu", idx); return b;
    }
    if (c == "C_LEDGER_VERIFY") return sol_ledger_verify(&g_ledger) ? "INTACT" : "BROKEN";
    if (c == "ML_VERIFY") {
        Chip::MlResult r = g_chip->ml_run_verify(a[1] == "TAMPERED");
        logf_("  chip ML-DSA-87 window: R_ML_STATUS=0x%08x busy=%d verdict-held=%d held-verdict=%s "
              "(C1 Wycheproof tc1 vector%s)\n",
              r.status, (r.status & 1) ? 1 : 0, r.held ? 1 : 0,
              r.valid ? "VALID" : "INVALID", a[1] == "TAMPERED" ? ", signature byte 100 flipped" : "");
        if (!r.held) return "NOT_HELD";
        return r.valid ? "HELD_VALID" : "HELD_INVALID";
    }
    if (c == "SEND_PKT") {
        std::vector<uint8_t> bytes = Chip::read_hex_bytes(g_chip->vec_op + "/pkt_" + a[1] + ".hex");
        uint32_t env = g_chip->send_bytes(bytes);
        note_sent_packet(bytes);
        uint32_t acc = g_chip->rd(R_ENV_ACC), ref = g_chip->rd(R_ENV_REF);
        logf_("  chip envelope: pkt_%s (%zu bytes) -> ENV_LAST=0x%08x code=0x%02x "
              "accepted_total=%u refused_total=%u\n",
              a[1].c_str(), bytes.size(), env, env & 0xFFu, acc, ref);
        char b[32]; snprintf(b, sizeof(b), "ENV_0x%02X", env & 0xFFu); return b;
    }
    if (c == "SEND_BCAST_OWN") return do_send_bcast_own();
    if (c == "LOAD_BASELINE") { g_chip->load_baseline(); return "OK"; }
    if (c == "OPEN_ROUND") { char b[32]; snprintf(b, sizeof(b), "ROUND_%d", g_chip->open_round(atoi(a[1].c_str()))); return b; }
    if (c == "VOTE") { char b[32]; snprintf(b, sizeof(b), "CR_RESULT_%d", g_chip->vote(atoi(a[1].c_str()))); return b; }
    if (c == "APPROVE") { char b[32]; snprintf(b, sizeof(b), "CR_RESULT_%d", g_chip->approve((int)strtoul(a[1].c_str(), nullptr, 0))); return b; }
    if (c == "SUBMIT_CRITICAL") {
        uint32_t v = g_chip->submit(0x10, 0xA0, 1, 0, 0x0001);
        logf_("  chip gate: GATE_VERDICT=0x%08x pass=%d quorum-count=%u code=0x%02x\n",
              v, (v >> 31) & 1, (v >> 24) & 0xF, v & 0xFFu);
        if (v & 0x80000000u) return "PASS";
        char b[32]; snprintf(b, sizeof(b), "DENY_0x%02X", v & 0xFFu); return b;
    }
    if (c == "WAIT_SEQ") { g_chip->wait_seq(); return "IDLE"; }
    if (c == "C_QUORUM") {
        int n = atoi(a[1].c_str());
        sol_status_t st = sol_hw_quorum_check(n, SOL_QUORUM_TOTAL);
        logf_("  C core quorum check: %d of %d (required %d) -> %s\n",
              n, SOL_QUORUM_TOTAL, SOL_QUORUM_REQUIRED, status_name(st));
        return status_name(st);
    }
    if (c == "C_Q9_WORD") {
        double state[9] = {1.0, 0, 0, 0, 0, 0, 0, 0, 0};
        sol_status_t st = sol_q9_diffusion_simulation(state, 0, 0);
        if (st != SOL_OK) return status_name(st);
        uint64_t digest = sol_sim_digest64((const unsigned char*)state, sizeof(state), 9u);
        g_q9_word = (uint32_t)(digest & 0xFFFFFFFFu);
        g_have_q9_word = true;
        logf_("  C core Q9 diffusion (C9 = (2/9)J9 - I9, simulation): state[0]=%.6f state[1]=%.6f; "
              "advisory word = digest low 32 bits = 0x%08x\n", state[0], state[1], g_q9_word);
        return "WORD_OK";
    }
    if (c == "Q9_QUERY") {
        if (!g_have_q9_word) return "NO_WORD";
        uint8_t cks = (uint8_t)((g_q9_word & 0xFF) ^ ((g_q9_word >> 8) & 0xFF) ^
                                ((g_q9_word >> 16) & 0xFF) ^ ((g_q9_word >> 24) & 0xFF));
        bool bad = (a[1] == "BADCKSUM");
        if (bad) cks ^= 0xFF;
        Chip::Q9Result r = g_chip->q9_query(g_q9_word, cks, true);
        g_last_q9 = r;
        g_last_q9_out = r.out_data;
        logf_("  Q9 advisory wrapper: word=0x%08x checksum=%s -> proceed=%d out_valid=%d "
              "out_data=0x%08x drop=%d drop_reason=%d (ADVISORY ONLY: the wrapper passes or "
              "drops the word; C Omega decides what to do with it)\n",
              g_q9_word, bad ? "CORRUPTED" : "ok", r.proceeded ? 1 : 0, r.out_valid ? 1 : 0,
              r.out_data, r.drop ? 1 : 0, r.drop_reason);
        if (r.out_valid) return "OUT_VALID";
        if (r.drop) {
            if (r.drop_reason == 3) return "DROPPED_MALFORMED";
            if (r.drop_reason == 1) return "DROPPED_ERROR";
            if (r.drop_reason == 2) return "DROPPED_TIMEOUT";
            return "DROPPED_OTHER";
        }
        return "NO_PROCEED";
    }
    if (c == "C_Q9_CLAIM") {
        double state[9] = {1.0, 0, 0, 0, 0, 0, 0, 0, 0};
        sol_status_t st = sol_q9_diffusion_simulation(state, 1, 0);
        logf_("  C core Q9 with a physical-hardware claim -> %s (refused: simulation only)\n",
              status_name(st));
        return status_name(st);
    }
    if (c == "C_ALL_STOP") {
        sol_status_t st = sol_plane_all_stop(&g_base);
        if (st != SOL_OK) return status_name(st);
        logf_("  C core: all_stop=%d zeroized=%d (the C model's all-stop also marks "
              "its own state zeroized; the chip side is stopped by the broadcast below)\n",
              g_base.all_stop, g_base.zeroized);
        return g_base.all_stop ? "ALL_STOP_SET" : "NOT_SET";
    }
    if (c == "C_FW_ZEROIZE") {
        sol_firmware_t fw;
        sol_status_t st = sol_firmware_init(&fw, 1);
        if (st == SOL_OK) st = sol_firmware_start(&fw);
        if (st == SOL_OK) st = sol_firmware_zeroize(&fw);
        if (st != SOL_OK) return status_name(st);
        return fw.state == SOL_FW_ZEROIZED ? "ZEROIZED" : "NOT_ZEROIZED";
    }
    if (c == "CHIP_ZEROIZE") { char b[32]; snprintf(b, sizeof(b), "CR_RESULT_%d", g_chip->cr_cmd(8)); return b; }
    if (c == "CHIP_LEDGER_VERIFY") {
        g_chip->ctrl(1);
        uint32_t st = 0;
        uint64_t guard = 0;
        do {
            g_chip->idle(4);
            st = g_chip->rd_late(R_LG_STATUS);
            guard += 4;
        } while ((((st >> 3) & 1) == 0 || ((st >> 2) & 1) != 0) && guard < 1000000);
        logf_("  chip ledger: LG_STATUS=0x%08x verify-done=%d verify-ok=%d entries=%u\n",
              st, (st >> 3) & 1, (st >> 4) & 1, g_chip->rd(R_LG_COUNT));
        return ((st >> 4) & 1) ? "INTACT" : "BROKEN";
    }
    return "UNKNOWN_COMMAND";
}

// ---------------------------------------------------------------- CHECK metrics
static const std::map<std::string, uint8_t> kRegs = {
    {"ID", R_ID}, {"VERSION", R_VER}, {"NODE", R_NODE}, {"STATUS", R_STATUS},
    {"CR_STATUS", R_CR_STATUS}, {"ENV_LAST", R_ENV_LAST}, {"ENV_ACC", R_ENV_ACC},
    {"ENV_REF", R_ENV_REF}, {"AEAD_CNT", R_AEAD_CNT}, {"AEAD_REF", R_AEAD_REF},
    {"VOTES", R_VOTES}, {"ROUND", R_ROUND}, {"ML_STATUS", R_ML_STATUS},
    {"LG_STATUS", R_LG_STATUS}, {"LG_COUNT", R_LG_COUNT}, {"GATE_VERDICT", R_GATE_VERDICT},
};

static bool parse_value(const std::string& s, uint32_t& out) {
    if (s == "WORD") {
        if (!g_have_q9_word) return false;
        out = g_q9_word;
        return true;
    }
    out = (uint32_t)strtoul(s.c_str(), nullptr, 0);
    return true;
}

// CHECK <metric...> == <value>; returns the actual value and a label.
static bool eval_check(const std::vector<std::string>& a, uint32_t& actual, std::string& label) {
    // a[0] == "CHECK"; find "=="
    size_t eq = a.size();
    for (size_t i = 1; i < a.size(); i++) if (a[i] == "==") { eq = i; break; }
    if (eq == a.size() || eq + 1 >= a.size()) return false;
    uint32_t expect = 0;
    bool is_q9data = (a[1] == "Q9_DATA");
    if (!parse_value(a[eq + 1], expect)) return false;
    if (a[1] == "RD") {
        auto it = kRegs.find(a[2]);
        if (it == kRegs.end()) return false;
        uint32_t v = g_chip->rd(it->second);
        label = "RD " + a[2];
        if (eq == 5 && a[3] == "BIT") {
            int bit = atoi(a[4].c_str());
            actual = (v >> bit) & 1u;
            label += " BIT " + a[4] + " (raw 0x" + ([&]{ char b[16]; snprintf(b, sizeof(b), "%08x", v); return std::string(b); })() + ")";
        } else if (eq == 6 && a[3] == "BITS") {
            int hi = atoi(a[4].c_str()), lo = atoi(a[5].c_str());
            actual = (v >> lo) & ((1u << (hi - lo + 1)) - 1u);
            label += " BITS " + a[4] + " " + a[5];
        } else {
            actual = v;
        }
        return true;
    }
    if (a[1] == "PIN") {
        label = "PIN " + a[2];
        if (a[2] == "sealed_o") actual = g_chip->top->sealed_o;
        else if (a[2] == "all_stop_o") actual = g_chip->top->all_stop_o;
        else if (a[2] == "zeroize_o") actual = g_chip->top->zeroize_o;
        else if (a[2] == "alert_irq") actual = g_chip->top->alert_irq;
        else if (a[2] == "frozen_o") actual = g_chip->top->frozen_o;
        else if (a[2] == "locked_o") actual = g_chip->top->locked_o;
        else return false;
        return true;
    }
    if (a[1] == "DAC") {
        int ch = atoi(a[2].c_str());
        if (ch < 0 || ch > 15) return false;
        actual = (uint32_t)g_chip->dac_n[ch];
        label = "DAC samples ch" + a[2];
        return true;
    }
    if (a[1] == "ENV_ACC") { actual = g_chip->rd(R_ENV_ACC); label = "ENV_ACC"; return true; }
    if (a[1] == "ENV_REF") { actual = g_chip->rd(R_ENV_REF); label = "ENV_REF"; return true; }
    if (a[1] == "AEAD_OK") { actual = g_chip->rd(R_AEAD_CNT) >> 16; label = "AEAD accepted count"; return true; }
    if (a[1] == "AEAD_FAIL") { actual = g_chip->rd(R_AEAD_CNT) & 0xFFFFu; label = "AEAD refused count"; return true; }
    if (a[1] == "ML_HELD") { actual = (g_chip->rd(R_ML_STATUS) >> 1) & 1u; label = "ML verdict held bit"; return true; }
    if (a[1] == "ML_VALID") { actual = (g_chip->rd(R_ML_STATUS) >> 2) & 1u; label = "ML held verdict bit"; return true; }
    if (a[1] == "VOTES_COUNT") { actual = (g_chip->rd(R_VOTES) >> 16) & 0xFu; label = "VOTES count"; return true; }
    if (a[1] == "VOTES_MET") { actual = (g_chip->rd(R_VOTES) >> 20) & 1u; label = "VOTES quorum-met bit"; return true; }
    if (a[1] == "VOTES_BMAP") { actual = g_chip->rd(R_VOTES) & 0x7FFu; label = "VOTES bitmap"; return true; }
    if (is_q9data) { actual = g_last_q9_out; label = "Q9 out_data"; return true; }
    return false;
}

// ---------------------------------------------------------------- main
int main(int argc, char** argv) {
    std::string scenario_path, vec_op, c1_vec;
    for (int i = 1; i < argc; i++) {
        std::string k = argv[i];
        if (k == "--scenario" && i + 1 < argc) scenario_path = argv[++i];
        else if (k == "--vec-op" && i + 1 < argc) vec_op = argv[++i];
        else if (k == "--c1-vec" && i + 1 < argc) c1_vec = argv[++i];
        else if (k == "--out-bcast" && i + 1 < argc) g_out_bcast_path = argv[++i];
    }
    if (scenario_path.empty() || vec_op.empty() || c1_vec.empty()) {
        fprintf(stderr, "usage: cosim_main --scenario F --vec-op DIR --c1-vec DIR [--out-bcast F]\n");
        return 2;
    }
    FILE* sf = fopen(scenario_path.c_str(), "r");
    if (!sf) { fprintf(stderr, "cannot open scenario %s\n", scenario_path.c_str()); return 2; }

    Verilated::commandArgs(argc, argv);
    g_chip = new Chip(vec_op, c1_vec);

    logf_("================================================================\n");
    logf_("FULL-STACK CO-SIMULATION: C OMEGA CORE + GALACTUS-255 CHIP MODEL\n");
    logf_("C side : Plane Base Omega C core (library interface of record)\n");
    logf_("Chip   : galactus255_top wired board top (PR #147) + q9 advisory\n");
    logf_("         wrapper, Verilated. RTL model, NOT silicon.\n");
    logf_("Keys   : public test keys / filed test vectors only. No real keys.\n");
    logf_("================================================================\n");

    std::vector<std::string> lines;
    char buf[1024];
    while (fgets(buf, sizeof(buf), sf)) lines.push_back(buf);
    fclose(sf);

    for (const std::string& raw : lines) {
        std::string line = raw;
        size_t hash = line.find('#');
        if (hash != std::string::npos) line = line.substr(0, hash);
        std::istringstream iss(line);
        std::vector<std::string> tok;
        std::string t;
        while (iss >> t) tok.push_back(t);
        if (tok.empty()) continue;
        if (tok[0] == "STEP") {
            if (g_step > 0) logf_("@@STEP %d %s\n", g_step, (g_fail == g_step_fail0) ? "PASS" : "FAIL");
            g_step = atoi(tok[1].c_str());
            g_step_fail0 = g_fail;
            std::string title;
            for (size_t i = 2; i < tok.size(); i++) { if (i > 2) title += " "; title += tok[i]; }
            logf_("\n--- STEP %d: %s ---\n", g_step, title.c_str());
            continue;
        }
        if (tok[0] == "DO") {
            size_t eq = tok.size();
            for (size_t i = 1; i < tok.size(); i++) if (tok[i] == "=>") { eq = i; break; }
            std::vector<std::string> args(tok.begin() + 1, tok.begin() + (eq == tok.size() ? tok.size() : eq));
            std::string got = do_command(args);
            std::string desc;
            for (const auto& x : args) { if (!desc.empty()) desc += " "; desc += x; }
            if (eq == tok.size()) {
                logf_("DO %s -> %s\n", desc.c_str(), got.c_str());
            } else {
                const std::string& expect = tok[eq + 1];
                bool ok = (got == expect);
                logf_("DO %s -> %s [expected %s] %s\n", desc.c_str(), got.c_str(),
                      expect.c_str(), ok ? "PASS" : "FAIL");
                if (ok) g_pass++; else g_fail++;
            }
            continue;
        }
        if (tok[0] == "CHECK") {
            uint32_t actual = 0;
            std::string label;
            bool parsed = eval_check(tok, actual, label);
            uint32_t expect = 0;
            size_t eq = tok.size();
            for (size_t i = 1; i < tok.size(); i++) if (tok[i] == "==") { eq = i; break; }
            bool have_expect = parsed && eq != tok.size() && eq + 1 < tok.size() && parse_value(tok[eq + 1], expect);
            bool ok = have_expect && actual == expect;
            std::string desc;
            for (size_t i = 1; i < tok.size(); i++) { if (i > 1) desc += " "; desc += tok[i]; }
            logf_("CHECK %s -> actual %s = %u (0x%x) [expected %s] %s\n", desc.c_str(),
                  label.c_str(), actual, actual,
                  (eq + 1 < tok.size() ? tok[eq + 1].c_str() : "?"), ok ? "PASS" : "FAIL");
            if (ok) g_pass++; else g_fail++;
            continue;
        }
        logf_("!! unparsed scenario line: %s\n", line.c_str());
        g_fail++;
    }
    if (g_step > 0) logf_("@@STEP %d %s\n", g_step, (g_fail == g_step_fail0) ? "PASS" : "FAIL");
    logf_("\n================================================================\n");
    logf_("chip cycles simulated: %llu; crypto commands issued: %d; DAC monitor bad samples: %d\n",
          (unsigned long long)g_chip->cycles, g_chip->n_crcmd, g_chip->dac_bad);
    logf_("@@RESULT pass=%d fail=%d\n", g_pass, g_fail);
    logf_("COSIM RESULT pass=%d fail=%d\n", g_pass, g_fail);
    delete g_chip;
    return g_fail == 0 ? 0 : 1;
}
