// token_model.h - C++ port of the filed SPI operator-token model
// (galactus255-selfcontained-ci-2026-12-30/tb/token_model.vh), with identical
// wire behaviour: mode-0 SPI slave; after the 37-byte request
// (0xA5, op_cmd[4], challenge[32]) it shifts out
//   status (0x5A), PIN[8], siglen[2] big-endian, signature[siglen]
// The signature bytes are the public test-only vectors in tb/vec/op/,
// loaded per session exactly as the Verilog model's tok_load does.
// TEST KEYS ONLY.
#ifndef COSIM_TOKEN_MODEL_H
#define COSIM_TOKEN_MODEL_H

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

struct TokenModel {
    static constexpr uint64_t TB_PIN = 0x3230323631323133ULL; // "20261213"
    static constexpr int OPSIG_LEN = 2512;

    uint8_t sig[8192];
    uint8_t status = 0x5A;
    uint64_t pin = TB_PIN;
    int len = OPSIG_LEN;
    int sess = 0;          // sessions seen (CS falling edges), as tok_sess
    int bi = 0, bc = 0;    // response byte index / bit count
    uint8_t ts = 0, rs = 0;
    uint8_t req[37];
    bool prev_cs_n = true, prev_sclk = false;

    TokenModel() { memset(sig, 0, sizeof(sig)); memset(req, 0, sizeof(req)); }

    uint8_t resp(int i) const {
        if (i < 37) return 0x00;
        if (i == 37) return status;
        if (i < 46) return (uint8_t)(pin >> (8 * (45 - i)));
        if (i == 46) return (uint8_t)((len >> 8) & 0xFF);
        if (i == 47) return (uint8_t)(len & 0xFF);
        return sig[i - 48];
    }

    // Port of tok_load: read <kind>_c<sess>_m<cmd as %08x>.hex from the vec dir.
    bool load(const std::string& vec_op_dir, const char* kind, int sess_no, uint32_t cmd) {
        char name[128];
        snprintf(name, sizeof(name), "%s_c%d_m%08x.hex", kind, sess_no, cmd);
        std::string path = vec_op_dir + "/" + name;
        FILE* f = fopen(path.c_str(), "r");
        if (!f) return false;
        memset(sig, 0, sizeof(sig));
        char tok[64];
        int n = 0;
        while (n < OPSIG_LEN && fscanf(f, "%63s", tok) == 1) {
            sig[n++] = (uint8_t)strtoul(tok, nullptr, 16);
        }
        fclose(f);
        len = OPSIG_LEN;
        return n == OPSIG_LEN;
    }

    // Call after every DUT evaluation with the current pin levels; drives miso.
    void update(bool cs_n, bool sclk, bool mosi, bool& miso) {
        if (prev_cs_n && !cs_n) {
            sess += 1; bi = 0; bc = 0; ts = resp(0); miso = (ts >> 7) & 1;
        }
        if (!cs_n && !prev_sclk && sclk) {
            rs = (uint8_t)((rs << 1) | (mosi ? 1 : 0));
        }
        if (!cs_n && prev_sclk && !sclk) {
            bc += 1;
            if (bc == 8) {
                if (bi < 37) req[bi] = rs;
                bi += 1; bc = 0; ts = resp(bi);
            } else {
                ts = (uint8_t)(ts << 1);
            }
            miso = (ts >> 7) & 1;
        }
        prev_cs_n = cs_n;
        prev_sclk = sclk;
    }
};

#endif
