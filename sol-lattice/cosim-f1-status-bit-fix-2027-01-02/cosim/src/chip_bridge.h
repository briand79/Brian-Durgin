// chip_bridge.h - the co-simulation bridge: drives the Verilated chip model
// (galactus255_top, the PR #147 wired board top, plus the Q9 advisory
// fail-closed wrapper) from the host side, exactly the way the filed
// testbench harness (galactus255-selfcontained-ci-2026-12-30/tb/
// top_harness.vh) drives it in Icarus: same register bus protocol, same
// CRAM provisioning files, same operator-token sessions, same packet
// vectors. The C core side calls into this bridge; the bridge is the only
// thing that touches the chip model's pins.
#ifndef COSIM_CHIP_BRIDGE_H
#define COSIM_CHIP_BRIDGE_H

#include <cstdint>
#include <string>
#include <vector>

#include "token_model.h"

class Vgalactus255_top;
class Vq9_advisory_failclosed;

// Register map (galactus255-selfcontained-ci-2026-12-30/REGISTER_MAP.md,
// plus the ML-DSA-87 host window added by the PR #147 wired top).
enum Reg : uint8_t {
    R_ID = 0x00, R_VER = 0x01, R_NODE = 0x02, R_STATUS = 0x03, R_CTRL = 0x04,
    R_OPER = 0x05,
    R_TASK_ID = 0x08, R_TASK_EFF = 0x09, R_TASK_PC = 0x0A, R_TASK_MASK = 0x0B,
    R_TASK_Q = 0x0C, R_TASK_FLAGS = 0x0D, R_TASK_SUBMIT = 0x0E,
    R_GATE_VERDICT = 0x0F, R_GATE_PASS = 0x10, R_GATE_DENY = 0x11,
    R_GATE_FINAL = 0x12, R_RESUME_Q = 0x13, R_SUBMIT_BP = 0x14,
    R_IMEM_ADDR = 0x18, R_IMEM_DATA = 0x19, R_WAVE_SEL = 0x1A, R_WAVE_DATA = 0x1B,
    R_SEQ_STATUS = 0x1C,
    R_KEY_ADDR = 0x24, R_KEY_DATA = 0x25, R_KEY_STATUS = 0x26,
    R_RT_STATUS = 0x28, R_RT_COUNT = 0x29, R_RT_LAST = 0x2A, R_RT_RATE = 0x2B,
    R_RT_DRIFT_LIM = 0x2C, R_DIAG_DRIFT = 0x2D, R_RT_GLITCH = 0x2E, R_RT_COAL = 0x2F,
    R_LG_COUNT = 0x30, R_LG_STATUS = 0x31, R_LG_RD_IDX = 0x32,
    R_LG_HASH0 = 0x33, R_LG_REC0 = 0x3B, R_LG_TIP0 = 0x40,
    R_ENV_LAST = 0x50, R_ENV_ACC = 0x51, R_ENV_REF = 0x52, R_HB_STATUS = 0x53,
    R_HB_PEER = 0x54, R_NOW_S = 0x55, R_ENV_CFG = 0x56, R_ENV_SEQ = 0x57,
    R_CR_CMD = 0x60, R_CR_STATUS = 0x61, R_CRAM_ADDR = 0x62, R_CRAM_DATA = 0x63,
    R_OP_CMD = 0x64, R_SIG_LEN = 0x65, R_VOTE_MEMBER = 0x66,
    R_ROUND_PARAMS = 0x67, R_VOTES = 0x68, R_ROUND = 0x69, R_AUTH_CTR = 0x6A,
    R_AUTH_CNT = 0x6B, R_AEAD_CNT = 0x79, R_AEAD_REF = 0x7A, R_VOTE_CNT = 0x7B,
    R_APPROVAL = 0x7C, R_CRAM_NEXT = 0x7E,
    R_ML_CTRL = 0x90, R_ML_LOAD = 0x91, R_ML_LEN = 0x92, R_ML_STATUS = 0x93
};

// STATUS bits (REGISTER_MAP.md)
enum StatusBit {
    S_BUSY = 0, S_FAULT = 1, S_FROZEN = 2, S_ALLSTOP = 3, S_ZEROIZED = 4,
    S_WITHDRAWN = 5, S_LFULL = 6, S_VOK = 7, S_VDONE = 8, S_CFGREF = 9,
    S_WRREF = 10, S_KEYNZ = 11, S_MESH = 12, S_ZBUSY = 13, S_BPRESS = 14
};

struct Chip {
    Vgalactus255_top* top = nullptr;
    Vq9_advisory_failclosed* q9 = nullptr;
    TokenModel tok;
    std::string vec_op;   // CI tb/vec/op directory (provisioning + packets)
    std::string c1_vec;   // C1 ML-DSA-87 vectors directory
    uint64_t cycles = 0;
    int n_crcmd = 0;
    int cres = -1;        // last crypto command result (CR_STATUS[7:4])
    int tb_round = 0, tb_purpose = 0;
    int dac_n[16] = {0};
    int dac_bad = 0;
    uint16_t dac_exp[16] = {0};

    Chip(const std::string& vec_op_dir, const std::string& c1_vectors_dir);
    ~Chip();

    void tick(int n = 1);
    void idle(int n) { tick(n); }
    void boot();

    uint32_t rd(uint8_t a);
    uint32_t rd_late(uint8_t a);
    void wr(uint8_t a, uint32_t d);
    void ctrl(uint32_t bits) { wr(R_CTRL, bits); idle(4); }

    // Crypto engine / operator token / quorum (ports of the harness tasks)
    void cr_wait();
    int cr_cmd(int c);
    bool cram_load(const std::string& path, uint32_t base, int n);
    int crypto_seal();
    int op_auth(uint32_t cmd);
    int approve(int id) { return op_auth(((uint32_t)id << 8) | 0x06u); }
    int open_round(int p);
    int vote(int m);
    uint32_t submit(uint8_t id, uint8_t eff, int crit, uint8_t pc, uint16_t mask);
    void wait_seq();
    void load_baseline();

    // Envelope link
    uint32_t send_bytes(const std::vector<uint8_t>& pkt);
    uint32_t send_pkt(const char* name);

    // ML-DSA-87 host window (port of the PR #147 bench's ml_run_verify)
    struct MlResult { bool held = false; bool valid = false; uint32_t status = 0; };
    MlResult ml_run_verify(bool tamper);

    // Q9 advisory fail-closed wrapper
    struct Q9Result {
        bool proceeded = false; bool out_valid = false; uint32_t out_data = 0;
        bool drop = false; int drop_reason = 0;
    };
    Q9Result q9_query(uint32_t data, uint8_t checksum, bool present_adv);

    // File helpers ($readmemh-style byte files and continuous-hex files)
    static std::vector<uint8_t> read_hex_bytes(const std::string& path);
    static std::vector<uint8_t> read_hex_string(const std::string& path);
};

#endif
