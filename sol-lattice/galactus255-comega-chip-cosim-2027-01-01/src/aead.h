// aead.h - ChaCha20-Poly1305 AEAD (RFC 8439) seal/open for the co-simulation
// bridge. The host side of the Sol Lattice seals datagrams with this exact
// construction; the chip side (sol_lattice_aead_rx + aead_chacha20_poly1305)
// verifies them on the RTL. Used here with the public TEST key of record
// only (galactus255-selfcontained-ci-2026-12-30/tb/g255_test_params.vh).
// The bridge proves this implementation against the filed bench vectors by
// reproducing them byte for byte before it seals anything of its own.
#ifndef COSIM_AEAD_H
#define COSIM_AEAD_H

#include <cstdint>
#include <cstring>
#include <vector>

namespace aead {

static inline uint32_t rotl32(uint32_t x, int n) { return (x << n) | (x >> (32 - n)); }
static inline uint32_t load32le(const uint8_t* p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}
static inline void store32le(uint8_t* p, uint32_t v) {
    p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24);
}
static inline void store64le(uint8_t* p, uint64_t v) {
    for (int i = 0; i < 8; i++) p[i] = (uint8_t)(v >> (8 * i));
}

#define QR(a, b, c, d) do { \
    a += b; d ^= a; d = rotl32(d, 16); \
    c += d; b ^= c; b = rotl32(b, 12); \
    a += b; d ^= a; d = rotl32(d, 8);  \
    c += d; b ^= c; b = rotl32(b, 7); } while (0)

static inline void chacha_block(const uint8_t key[32], const uint8_t nonce[12],
                                uint32_t counter, uint8_t out[64]) {
    static const char kSigma[] = "expand 32-byte k";
    uint32_t st[16];
    for (int i = 0; i < 4; i++) st[i] = load32le((const uint8_t*)kSigma + 4 * i);
    for (int i = 0; i < 8; i++) st[4 + i] = load32le(key + 4 * i);
    st[12] = counter;
    for (int i = 0; i < 3; i++) st[13 + i] = load32le(nonce + 4 * i);
    uint32_t w[16];
    memcpy(w, st, sizeof(w));
    for (int r = 0; r < 10; r++) {
        QR(w[0], w[4], w[8],  w[12]); QR(w[1], w[5], w[9],  w[13]);
        QR(w[2], w[6], w[10], w[14]); QR(w[3], w[7], w[11], w[15]);
        QR(w[0], w[5], w[10], w[15]); QR(w[1], w[6], w[11], w[12]);
        QR(w[2], w[7], w[8],  w[13]); QR(w[3], w[4], w[9],  w[14]);
    }
    for (int i = 0; i < 16; i++) store32le(out + 4 * i, w[i] + st[i]);
}

static inline void chacha_xor(const uint8_t key[32], const uint8_t nonce[12],
                              uint32_t counter, const uint8_t* in, uint8_t* out, size_t len) {
    uint8_t block[64];
    size_t off = 0;
    while (off < len) {
        chacha_block(key, nonce, counter++, block);
        size_t n = (len - off < 64) ? (len - off) : 64;
        for (size_t i = 0; i < n; i++) out[off + i] = in[off + i] ^ block[i];
        off += n;
    }
}

// Poly1305, 5x26-bit limbs (public construction, RFC 8439 section 2.5).
struct Poly1305 {
    uint32_t r[5], h[5], pad[4];
    void init(const uint8_t key[32]) {
        uint32_t t0 = load32le(key + 0), t1 = load32le(key + 4),
                 t2 = load32le(key + 8), t3 = load32le(key + 12);
        r[0] = t0 & 0x3ffffff;
        r[1] = ((t0 >> 26) | (t1 << 6)) & 0x3ffff03;
        r[2] = ((t1 >> 20) | (t2 << 12)) & 0x3ffc0ff;
        r[3] = ((t2 >> 14) | (t3 << 18)) & 0x3f03fff;
        r[4] = (t3 >> 8) & 0x00fffff;
        h[0] = h[1] = h[2] = h[3] = h[4] = 0;
        for (int i = 0; i < 4; i++) pad[i] = load32le(key + 16 + 4 * i);
    }
    void block(const uint8_t* m, size_t len, bool last_partial) {
        uint32_t t0 = 0, t1 = 0, t2 = 0, t3 = 0;
        uint8_t buf[16];
        memset(buf, 0, sizeof(buf));
        memcpy(buf, m, len);
        if (!last_partial) {
            // full 16-byte block: the appended 0x01 bit lands in limb 4
        } else {
            buf[len] = 0x01;
        }
        t0 = load32le(buf + 0); t1 = load32le(buf + 4);
        t2 = load32le(buf + 8); t3 = load32le(buf + 12);
        h[0] += t0 & 0x3ffffff;
        h[1] += ((t0 >> 26) | (t1 << 6)) & 0x3ffffff;
        h[2] += ((t1 >> 20) | (t2 << 12)) & 0x3ffffff;
        h[3] += ((t2 >> 14) | (t3 << 18)) & 0x3ffffff;
        h[4] += ((t3 >> 8) & 0x3ffffff) + (last_partial ? 0u : (1u << 24));
        const uint32_t r0 = r[0], r1 = r[1], r2 = r[2], r3 = r[3], r4 = r[4];
        const uint32_t s1 = r1 * 5, s2 = r2 * 5, s3 = r3 * 5, s4 = r4 * 5;
        uint64_t d0 = (uint64_t)h[0] * r0 + (uint64_t)h[1] * s4 + (uint64_t)h[2] * s3 +
                      (uint64_t)h[3] * s2 + (uint64_t)h[4] * s1;
        uint64_t d1 = (uint64_t)h[0] * r1 + (uint64_t)h[1] * r0 + (uint64_t)h[2] * s4 +
                      (uint64_t)h[3] * s3 + (uint64_t)h[4] * s2;
        uint64_t d2 = (uint64_t)h[0] * r2 + (uint64_t)h[1] * r1 + (uint64_t)h[2] * r0 +
                      (uint64_t)h[3] * s4 + (uint64_t)h[4] * s3;
        uint64_t d3 = (uint64_t)h[0] * r3 + (uint64_t)h[1] * r2 + (uint64_t)h[2] * r1 +
                      (uint64_t)h[3] * r0 + (uint64_t)h[4] * s4;
        uint64_t d4 = (uint64_t)h[0] * r4 + (uint64_t)h[1] * r3 + (uint64_t)h[2] * r2 +
                      (uint64_t)h[3] * r1 + (uint64_t)h[4] * r0;
        uint32_t c;
        c = (uint32_t)(d0 >> 26); h[0] = (uint32_t)d0 & 0x3ffffff; d1 += c;
        c = (uint32_t)(d1 >> 26); h[1] = (uint32_t)d1 & 0x3ffffff; d2 += c;
        c = (uint32_t)(d2 >> 26); h[2] = (uint32_t)d2 & 0x3ffffff; d3 += c;
        c = (uint32_t)(d3 >> 26); h[3] = (uint32_t)d3 & 0x3ffffff; d4 += c;
        c = (uint32_t)(d4 >> 26); h[4] = (uint32_t)d4 & 0x3ffffff; h[0] += c * 5;
        c = h[0] >> 26; h[0] &= 0x3ffffff; h[1] += c;
    }
    void finish(uint8_t tag[16]) {
        uint32_t h0 = h[0], h1 = h[1], h2 = h[2], h3 = h[3], h4 = h[4];
        uint32_t c;
        c = h1 >> 26; h1 &= 0x3ffffff; h2 += c;
        c = h2 >> 26; h2 &= 0x3ffffff; h3 += c;
        c = h3 >> 26; h3 &= 0x3ffffff; h4 += c;
        c = h4 >> 26; h4 &= 0x3ffffff; h0 += c * 5;
        c = h0 >> 26; h0 &= 0x3ffffff; h1 += c;
        // g = h + 5 - 2^130
        uint32_t g0 = h0 + 5; c = g0 >> 26; g0 &= 0x3ffffff;
        uint32_t g1 = h1 + c; c = g1 >> 26; g1 &= 0x3ffffff;
        uint32_t g2 = h2 + c; c = g2 >> 26; g2 &= 0x3ffffff;
        uint32_t g3 = h3 + c; c = g3 >> 26; g3 &= 0x3ffffff;
        uint32_t g4 = h4 + c - (1u << 26);
        // if h >= p then g4 did not borrow (top bit 0) and the mask selects g;
        // if h < p then g4 wrapped (top bit 1) and the mask keeps h
        uint32_t mask = (g4 & 0x80000000u) ? 0u : 0xffffffffu;
        uint32_t nmask = ~mask;
        h0 = (h0 & nmask) | (g0 & mask);
        h1 = (h1 & nmask) | (g1 & mask);
        h2 = (h2 & nmask) | (g2 & mask);
        h3 = (h3 & nmask) | (g3 & mask);
        h4 = (h4 & nmask) | (g4 & mask);
        uint32_t f0 = (h0) | (h1 << 26);
        uint32_t f1 = (h1 >> 6) | (h2 << 20);
        uint32_t f2 = (h2 >> 12) | (h3 << 14);
        uint32_t f3 = (h3 >> 18) | (h4 << 8);
        uint64_t acc;
        acc = (uint64_t)f0 + pad[0]; f0 = (uint32_t)acc;
        acc = (uint64_t)f1 + pad[1] + (acc >> 32); f1 = (uint32_t)acc;
        acc = (uint64_t)f2 + pad[2] + (acc >> 32); f2 = (uint32_t)acc;
        acc = (uint64_t)f3 + pad[3] + (acc >> 32); f3 = (uint32_t)acc;
        store32le(tag + 0, f0); store32le(tag + 4, f1);
        store32le(tag + 8, f2); store32le(tag + 12, f3);
    }
};

static inline void poly1305_mac(const uint8_t* msg, size_t len, const uint8_t key[32], uint8_t tag[16]) {
    Poly1305 p;
    p.init(key);
    while (len >= 16) { p.block(msg, 16, false); msg += 16; len -= 16; }
    if (len) p.block(msg, len, true);
    p.finish(tag);
}

// RFC 8439 AEAD: aad || pad || ct || pad || le64(aad_len) || le64(ct_len)
static inline void aead_tag(const uint8_t key[32], const uint8_t nonce[12],
                            const uint8_t* aad, size_t aad_len,
                            const uint8_t* ct, size_t ct_len, uint8_t tag[16]) {
    uint8_t block0[64];
    chacha_block(key, nonce, 0, block0);
    std::vector<uint8_t> mac;
    mac.insert(mac.end(), aad, aad + aad_len);
    while (mac.size() % 16) mac.push_back(0);
    mac.insert(mac.end(), ct, ct + ct_len);
    while (mac.size() % 16) mac.push_back(0);
    uint8_t lens[16];
    store64le(lens, aad_len);
    store64le(lens + 8, ct_len);
    mac.insert(mac.end(), lens, lens + 16);
    poly1305_mac(mac.data(), mac.size(), block0, tag);
}

// Seal a Sol Lattice AEAD datagram: header(12, AAD, clear) || nonce(12) ||
// ciphertext(body) || tag(16). Mirrors sol_lattice_aead_rx's wire format.
static inline std::vector<uint8_t> seal(const uint8_t key[32], const uint8_t header[12],
                                        const uint8_t nonce[12],
                                        const uint8_t* body, size_t body_len) {
    std::vector<uint8_t> ct(body_len);
    if (body_len) chacha_xor(key, nonce, 1, body, ct.data(), body_len);
    uint8_t tag[16];
    aead_tag(key, nonce, header, 12, ct.data(), ct.size(), tag);
    std::vector<uint8_t> out;
    out.insert(out.end(), header, header + 12);
    out.insert(out.end(), nonce, nonce + 12);
    out.insert(out.end(), ct.begin(), ct.end());
    out.insert(out.end(), tag, tag + 16);
    return out;
}

// Open: returns true iff the tag verifies; body_out receives the plaintext body.
static inline bool open(const uint8_t key[32], const uint8_t* pkt, size_t pkt_len,
                        std::vector<uint8_t>* body_out) {
    if (pkt_len < 40) return false;
    const uint8_t* header = pkt;
    const uint8_t* nonce = pkt + 12;
    const uint8_t* ct = pkt + 24;
    size_t ct_len = pkt_len - 40;
    const uint8_t* tag = pkt + 24 + ct_len;
    uint8_t want[16];
    aead_tag(key, nonce, header, 12, ct, ct_len, want);
    uint8_t diff = 0;
    for (int i = 0; i < 16; i++) diff |= (uint8_t)(want[i] ^ tag[i]);
    if (diff != 0) return false;
    if (body_out) {
        body_out->resize(ct_len);
        if (ct_len) chacha_xor(key, nonce, 1, ct, body_out->data(), ct_len);
    }
    return true;
}

} // namespace aead

#endif
