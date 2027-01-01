// chip_bridge.cpp - see chip_bridge.h. Every protocol here is a direct port
// of the filed Verilog testbench harness tasks so the co-simulation drives
// the chip model exactly the way the chip's own benches do.
#include "chip_bridge.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "Vgalactus255_top.h"
#include "Vq9_advisory_failclosed.h"
#include "verilated.h"

// TB_ENTROPY from galactus255-selfcontained-ci-2026-12-30/tb/g255_test_params.vh
static const uint32_t TB_ENTROPY[4] = {0x44556677u, 0x00112233u, 0x89abcdefu, 0x01234567u};

Chip::Chip(const std::string& vec_op_dir, const std::string& c1_vectors_dir)
    : vec_op(vec_op_dir), c1_vec(c1_vectors_dir) {
    top = new Vgalactus255_top;
    q9 = new Vq9_advisory_failclosed;
    top->clk = 0;
    top->rst = 1;
    top->bus_we = 0;
    top->bus_addr = 0;
    top->bus_wdata = 0;
    top->tok_present = 1;
    top->tok_miso = 0;
    top->entropy_in[0] = TB_ENTROPY[0];
    top->entropy_in[1] = TB_ENTROPY[1];
    top->entropy_in[2] = TB_ENTROPY[2];
    top->entropy_in[3] = TB_ENTROPY[3];
    top->glitch_volt = 0;
    top->glitch_clk = 0;
    top->glitch_temp = 0;
    top->mesh_ok = 1;
    top->rx_valid = 0;
    top->rx_data = 0;
    top->rx_last = 0;
    top->hb_tick = 0;
    top->sec_tick = 0;
    for (int i = 0; i < 8; i++) top->adc_data[i] = 0;
    top->adc_valid = 0;
    top->eval();
    q9->clk = 0;
    q9->reset_n = 0;
    q9->req_valid = 0;
    q9->adv_valid = 0;
    q9->adv_data = 0;
    q9->adv_checksum = 0;
    q9->adv_error = 0;
    q9->eval();
}

Chip::~Chip() {
    delete top;
    delete q9;
}

void Chip::tick(int n) {
    for (int i = 0; i < n; i++) {
        bool miso = top->tok_miso != 0;
        top->clk = 1;
        top->eval();
        tok.update(top->tok_cs_n != 0, top->tok_sclk != 0, top->tok_mosi != 0, miso);
        top->tok_miso = miso ? 1 : 0;
        top->clk = 0;
        top->eval();
        tok.update(top->tok_cs_n != 0, top->tok_sclk != 0, top->tok_mosi != 0, miso);
        top->tok_miso = miso ? 1 : 0;
        // DAC monitor (port of the harness always-block at negedge clk:
        // expected sample on a channel is dac_exp[ch] + dac_n[ch])
        uint16_t dv = top->dac_valid;
        if (dv) {
            for (int ch = 0; ch < 16; ch++) {
                if (dv & (1u << ch)) {
                    uint32_t word = top->dac_data[ch >> 1];
                    uint16_t sample = (uint16_t)((ch & 1) ? (word >> 16) : (word & 0xFFFFu));
                    if (sample != (uint16_t)(dac_exp[ch] + dac_n[ch])) dac_bad += 1;
                    dac_n[ch] += 1;
                }
            }
        }
        cycles += 1;
    }
}

void Chip::boot() {
    top->rst = 1;
    tick(3);
    top->rst = 0;
    tick(3);
    // Q9 wrapper: active-low reset
    q9->reset_n = 0;
    q9->clk = 0; q9->eval();
    q9->clk = 1; q9->eval();
    q9->clk = 0; q9->eval();
    q9->reset_n = 1;
    q9->clk = 1; q9->eval();
    q9->clk = 0; q9->eval();
}

uint32_t Chip::rd(uint8_t a) {
    top->bus_addr = a;
    top->eval();
    return top->bus_rdata;
}

uint32_t Chip::rd_late(uint8_t a) {
    top->bus_addr = a;
    tick(2);
    return top->bus_rdata;
}

void Chip::wr(uint8_t a, uint32_t d) {
    top->bus_we = 1;
    top->bus_addr = a;
    top->bus_wdata = d;
    tick(1);
    top->bus_we = 0;
    top->bus_addr = 0;
    top->bus_wdata = 0;
    top->eval();
}

void Chip::cr_wait() {
    idle(2);
    uint64_t guard = 0;
    while (top->crypto_busy) {
        idle(64);
        guard += 64;
        if (guard > 2000000000ULL) break; // log-level timeout guard only
    }
    idle(2);
    cres = (int)((rd(R_CR_STATUS) >> 4) & 0xFu);
}

int Chip::cr_cmd(int c) {
    wr(R_CR_CMD, (uint32_t)c);
    n_crcmd += 1;
    cr_wait();
    return cres;
}

std::vector<uint8_t> Chip::read_hex_bytes(const std::string& path) {
    std::vector<uint8_t> out;
    FILE* f = fopen(path.c_str(), "r");
    if (!f) return out;
    char tok[64];
    while (fscanf(f, "%63s", tok) == 1) out.push_back((uint8_t)strtoul(tok, nullptr, 16));
    fclose(f);
    return out;
}

std::vector<uint8_t> Chip::read_hex_string(const std::string& path) {
    std::vector<uint8_t> out;
    FILE* f = fopen(path.c_str(), "rb");
    if (!f) return out;
    std::vector<char> text;
    int ch;
    while ((ch = fgetc(f)) != EOF) {
        if ((ch >= '0' && ch <= '9') || (ch >= 'a' && ch <= 'f') || (ch >= 'A' && ch <= 'F'))
            text.push_back((char)ch);
    }
    fclose(f);
    for (size_t i = 0; i + 1 < text.size(); i += 2) {
        char pair[3] = {text[i], text[i + 1], 0};
        out.push_back((uint8_t)strtoul(pair, nullptr, 16));
    }
    return out;
}

bool Chip::cram_load(const std::string& path, uint32_t base, int n) {
    std::vector<uint8_t> bytes = read_hex_bytes(path);
    if ((int)bytes.size() < n) return false;
    wr(R_CRAM_ADDR, base);
    for (int j = 0; j < n; j++) wr(R_CRAM_DATA, bytes[j]);
    return true;
}

int Chip::crypto_seal() {
    cram_load(vec_op + "/keystore.hex", 0, 864);
    cram_load(vec_op + "/prov_sig.hex", 0x800, 1296);
    wr(R_SIG_LEN, 1296);
    return cr_cmd(1);
}

int Chip::op_auth(uint32_t cmd) {
    if (!tok.load(vec_op, "op", tok.sess + 1, cmd)) return -100;
    wr(R_OP_CMD, cmd);
    wr(R_SIG_LEN, TokenModel::OPSIG_LEN);
    int r = cr_cmd(2);
    idle(4);
    return r;
}

int Chip::open_round(int p) {
    if (p == 1) wr(R_ROUND_PARAMS, (1u << 16) | (0x10u << 8) | 0xA0u);
    else wr(R_ROUND_PARAMS, ((uint32_t)p & 3u) << 16);
    cr_cmd(3);
    tb_round = (int)rd(R_ROUND);
    tb_purpose = p;
    return tb_round;
}

int Chip::vote(int m) {
    char name[128];
    snprintf(name, sizeof(name), "/vote_r%d_p%d_m%d.hex", tb_round, tb_purpose, m);
    if (!cram_load(vec_op + name, 0x800, 2352)) return -100;
    wr(R_VOTE_MEMBER, (uint32_t)m);
    wr(R_SIG_LEN, 2352);
    return cr_cmd(4);
}

uint32_t Chip::submit(uint8_t id, uint8_t eff, int crit, uint8_t pc, uint16_t mask) {
    wr(R_TASK_ID, id);
    wr(R_TASK_EFF, eff);
    wr(R_TASK_FLAGS, crit ? 1u : 0u);
    wr(R_TASK_PC, pc);
    wr(R_TASK_MASK, mask);
    wr(R_TASK_SUBMIT, 1);
    idle(2);
    uint32_t v = rd(R_GATE_VERDICT);
    idle(20);
    v = rd(R_GATE_VERDICT);
    return v;
}

void Chip::wait_seq() {
    idle(2);
    uint64_t guard = 0;
    while (rd(R_STATUS) & 1u) {
        idle(4);
        guard += 4;
        if (guard > 1000000) break;
    }
    idle(4);
}

void Chip::load_baseline() {
    // Exact port of the harness load_baseline task (top_harness.vh):
    // load_wave(ch, a, d) writes R_WAVE_SEL = {ch, a} then R_WAVE_DATA = d;
    // load_imem(a, d) writes R_IMEM_ADDR = a then R_IMEM_DATA = d.
    auto load_wave = [this](int ch, int a, uint16_t d) {
        wr(R_WAVE_SEL, ((uint32_t)ch << 8) | (uint32_t)a);
        wr(R_WAVE_DATA, d);
    };
    auto load_imem = [this](int a, uint32_t d) {
        wr(R_IMEM_ADDR, (uint32_t)a);
        wr(R_IMEM_DATA, d);
    };
    for (int j = 0; j < 4; j++) load_wave(0, j, (uint16_t)(0x2000 + j));
    for (int j = 0; j < 4; j++) load_wave(3, j, (uint16_t)(0x3000 + j));
    load_imem(0, 0x10000300u);  // PLAY ch0 addr0 len4
    load_imem(1, 0xF0000000u);  // HALT
    load_imem(16, 0x10000100u); // PLAY ch0 len2
    load_imem(17, 0x90000000u); // unknown opcode 0x9
    load_imem(18, 0xF0000000u);
    load_imem(24, 0x13000300u); // PLAY ch3
    load_imem(25, 0xF0000000u);
    wr(R_KEY_ADDR, 0);
    for (int j = 0; j < 8; j++) wr(R_KEY_DATA, 0xC0DE0000u + (uint32_t)j);
    dac_exp[0] = 0x2000;
    dac_exp[3] = 0x3000;
}

uint32_t Chip::send_bytes(const std::vector<uint8_t>& pkt) {
    for (size_t j = 0; j < pkt.size(); j++) {
        top->rx_valid = 1;
        top->rx_data = pkt[j];
        top->rx_last = (j + 1 == pkt.size()) ? 1 : 0;
        top->eval();
        tick(1);
    }
    top->rx_valid = 0;
    top->rx_data = 0;
    top->rx_last = 0;
    top->eval();
    idle(2);
    uint64_t guard = 0;
    while (top->rx_busy) {
        idle(16);
        guard += 16;
        if (guard > 1000000) break;
    }
    idle(12);
    return rd(R_ENV_LAST);
}

uint32_t Chip::send_pkt(const char* name) {
    std::vector<uint8_t> bytes = read_hex_bytes(vec_op + "/pkt_" + name + ".hex");
    return send_bytes(bytes);
}

Chip::MlResult Chip::ml_run_verify(bool tamper) {
    std::vector<uint8_t> pk = read_hex_string(c1_vec + "/wycheproof_tc1_pk.hex");
    std::vector<uint8_t> sg = read_hex_string(c1_vec + "/wycheproof_tc1_sig.hex");
    const char* msg = "Hello world";
    const int msg_len = 11;
    wr(R_ML_LEN, (uint32_t)msg_len);
    wr(R_ML_CTRL, 1); // load-clear
    for (uint8_t b : pk) wr(R_ML_LOAD, (0u << 8) | b);
    for (size_t j = 0; j < sg.size(); j++) {
        uint8_t b = sg[j];
        if (tamper && j == 100) b ^= 0x01u;
        wr(R_ML_LOAD, (1u << 8) | b);
    }
    for (int j = 0; j < msg_len; j++) wr(R_ML_LOAD, (2u << 8) | (uint8_t)msg[j]);
    wr(R_ML_CTRL, 2); // start
    uint32_t st = rd(R_ML_STATUS);
    uint64_t guard = 0;
    while (!(st & 1u) && guard < 100000) { idle(1); st = rd(R_ML_STATUS); guard += 1; }
    guard = 0;
    while ((st & 1u) && guard < 20000000) { idle(16); st = rd(R_ML_STATUS); guard += 16; }
    idle(4);
    st = rd(R_ML_STATUS);
    MlResult r;
    r.status = st;
    r.held = (st & 2u) != 0;
    r.valid = (st & 4u) != 0;
    return r;
}

Chip::Q9Result Chip::q9_query(uint32_t data, uint8_t checksum, bool present_adv) {
    auto qtick = [this]() {
        q9->clk = 0; q9->eval();
        q9->clk = 1; q9->eval();
        q9->clk = 0; q9->eval();
    };
    q9->req_valid = 0;
    q9->adv_valid = 0;
    q9->adv_error = 0;
    q9->adv_data = data;
    q9->adv_checksum = checksum;
    qtick();
    q9->req_valid = 1;
    qtick();
    q9->req_valid = 0;
    if (present_adv) {
        q9->adv_valid = 1;
        qtick();
        q9->adv_valid = 0;
    }
    Q9Result r;
    for (int i = 0; i < 80; i++) {
        if (q9->proceed) {
            r.proceeded = true;
            r.out_valid = q9->out_valid != 0;
            r.out_data = q9->out_data;
            r.drop = q9->drop != 0;
            r.drop_reason = q9->drop_reason;
            break;
        }
        qtick();
    }
    qtick(); // DECIDED -> IDLE
    return r;
}
