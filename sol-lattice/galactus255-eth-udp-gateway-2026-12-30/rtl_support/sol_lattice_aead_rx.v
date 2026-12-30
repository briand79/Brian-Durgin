// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// sol_lattice_aead_rx: AEAD front end for the Sol Lattice envelope (replaces the phase-1 auth_ok pin).
// Outer datagram (flags b0 = AEAD):  G255 header[12] (AAD) || nonce[12] || ciphertext || tag[16]
// The ChaCha20-Poly1305 tag is verified first (constant-time compare); only then is the payload
// decrypted in place and forwarded as  header (payload_len = ct_len) || plaintext  with auth=1.
// The 96-bit nonce (big-endian) must be strictly greater than the last accepted nonce: reuse or
// replay is refused, and the nonce state only advances on an authenticated packet.
// Non-AEAD datagrams are forwarded unchanged with auth=0 (the envelope refuses them when AEAD is
// required). Refusals: tag fail, nonce not fresh, no key (key store unsealed/zeroized), malformed.
`default_nettype none
module sol_lattice_aead_rx (
    input  wire         clk,
    input  wire         rst,
    input  wire         rx_valid,
    input  wire [7:0]   rx_data,
    input  wire         rx_last,
    input  wire [255:0] key,
    input  wire         key_valid,
    input  wire         nonce_reset,       // zeroize: forget nonce state together with the key
    output reg          out_valid,
    output reg  [7:0]   out_data,
    output reg          out_last,
    output reg          out_auth,
    output wire         rx_busy,
    output reg          ev_valid,
    output reg  [7:0]   ev_code,           // 0x30 tag fail, 0x31 nonce not fresh, 0x32 no key, 0x33 malformed, 0x34 overrun
    output reg  [15:0]  aead_ok_cnt,
    output reg  [15:0]  aead_fail_cnt,
    output reg  [15:0]  nonce_refused_cnt,
    output reg  [15:0]  rx_drop_cnt
);
    localparam S_RX=4'd0, S_CHK=4'd1, S_RA=4'd2, S_RC=4'd3, S_NCHK=4'd4, S_ENG=4'd5, S_ENGW=4'd6,
               S_EMA=4'd7, S_EMW=4'd8, S_EMD=4'd9;
    reg [3:0] st;
    reg [7:0] pbuf [0:2047]; reg [7:0] pq;
    reg [10:0] wptr, len, ri, ep, ct_len; reg ovf, aead_pkt;
    reg [95:0] nonce_rx, last_nonce; reg [127:0] tag_rx; reg nonce_seen;
    reg e_start; wire [10:0] e_addr; wire e_we, e_busy, e_done, e_ok; wire [7:0] e_wd; wire [127:0] e_tc;
    reg [10:0] ba; reg bwe; reg [7:0] bwd;
    always @(*) begin
        ba = wptr; bwe = 1'b0; bwd = rx_data;
        case (st)
            S_RX: begin ba = wptr; bwe = rx_valid && (wptr != 11'd2047); end
            S_RA, S_RC: ba = ri;
            S_ENG, S_ENGW: begin ba = e_addr; bwe = e_we; bwd = e_wd; end
            S_EMA, S_EMW, S_EMD: ba = ep;
            default: ba = wptr;
        endcase
    end
    always @(posedge clk) begin if (bwe) pbuf[ba] <= bwd; pq <= pbuf[ba]; end
    // nonce_rx holds wire byte 0 in its MSBs (big-endian, for the freshness compare); the engine
    // takes RFC 8439 byte order with byte k at [8k+7:8k]
    wire [95:0] nonce_le;
    genvar gb;
    generate for (gb = 0; gb < 12; gb = gb + 1) begin : g_nle
        assign nonce_le[8*gb +: 8] = nonce_rx[95 - 8*gb -: 8];
    end endgenerate
    aead_chacha20_poly1305 u_aead(.clk(clk),.rst(rst),.start(e_start),.key(key),.nonce(nonce_le),
        .aad_off(11'd0),.aad_len(5'd12),.ct_off(11'd24),.ct_len(ct_len),.tag_in(tag_rx),.buf_addr(e_addr),
        .buf_rdata(pq),.buf_we(e_we),.buf_wdata(e_wd),.busy(e_busy),.done(e_done),.tag_ok(e_ok),.tag_calc(e_tc));
    assign rx_busy = (st != S_RX);
    // byte that goes out at position ep (payload_len patched for decrypted packets)
    wire [31:0] new_plen = {21'd0, ct_len};
    reg [7:0] emit_b;
    always @(*) begin
        emit_b = pq;
        if (aead_pkt) case (ep)
            11'd8: emit_b = new_plen[31:24]; 11'd9: emit_b = new_plen[23:16];
            11'd10: emit_b = new_plen[15:8]; 11'd11: emit_b = new_plen[7:0];
            default: emit_b = pq;
        endcase
    end
    wire [10:0] out_len = aead_pkt ? (11'd12 + ct_len) : len;
    always @(posedge clk) begin
        out_valid <= 1'b0; out_last <= 1'b0; ev_valid <= 1'b0; e_start <= 1'b0;
        if (rst) begin
            st <= S_RX; wptr <= 0; len <= 0; ri <= 0; ep <= 0; ct_len <= 0; ovf <= 0; aead_pkt <= 0;
            nonce_rx <= 0; last_nonce <= 0; tag_rx <= 0; nonce_seen <= 0; out_data <= 0; out_auth <= 0;
            ev_code <= 0; aead_ok_cnt <= 0; aead_fail_cnt <= 0; nonce_refused_cnt <= 0; rx_drop_cnt <= 0;
        end else begin
            if (nonce_reset) begin last_nonce <= 96'd0; nonce_seen <= 1'b0; end
            if (st != S_RX && rx_valid && rx_last) rx_drop_cnt <= rx_drop_cnt + 16'd1;   // busy: datagram dropped
            case (st)
            S_RX: if (rx_valid) begin
                if (wptr == 11'd2047) ovf <= 1'b1; else wptr <= wptr + 11'd1;
                if (rx_last) begin len <= wptr + 11'd1; st <= S_CHK; end
            end
            S_CHK: begin
                wptr <= 11'd0;
                if (ovf) begin ovf <= 1'b0; ev_code <= 8'h34; ev_valid <= 1'b1; rx_drop_cnt <= rx_drop_cnt + 16'd1; st <= S_RX; end
                else begin ri <= 11'd5; st <= S_RA; aead_pkt <= 1'b0; end
            end
            // read flags byte, then nonce (12..23) and tag (len-16..len-1)
            S_RA: st <= S_RC;
            S_RC: begin
                if (ri == 11'd5) begin
                    if (!pq[0]) begin aead_pkt <= 1'b0; ep <= 11'd0; st <= S_EMA; end     // plaintext: forward, auth=0
                    else if (len < 11'd41) begin ev_code <= 8'h33; ev_valid <= 1'b1; aead_fail_cnt <= aead_fail_cnt + 16'd1; st <= S_RX; end
                    else if (!key_valid) begin ev_code <= 8'h32; ev_valid <= 1'b1; aead_fail_cnt <= aead_fail_cnt + 16'd1; st <= S_RX; end
                    else begin aead_pkt <= 1'b1; ct_len <= len - 11'd40; ri <= 11'd12; st <= S_RA; end
                end else begin
                    if (ri < 11'd24) nonce_rx <= {nonce_rx[87:0], pq};
                    else tag_rx[8*(ri - (len - 11'd16)) +: 8] <= pq;
                    if (ri == 11'd23) begin ri <= len - 11'd16; st <= S_RA; end
                    else if (ri == len - 11'd1) st <= S_NCHK;
                    else begin ri <= ri + 11'd1; st <= S_RA; end
                end
            end
            S_NCHK: begin
                if (nonce_seen && nonce_rx <= last_nonce) begin
                    ev_code <= 8'h31; ev_valid <= 1'b1; nonce_refused_cnt <= nonce_refused_cnt + 16'd1; st <= S_RX;
                end else begin e_start <= 1'b1; st <= S_ENG; end
            end
            S_ENG: st <= S_ENGW;
            S_ENGW: if (e_done) begin
                if (e_ok) begin last_nonce <= nonce_rx; nonce_seen <= 1'b1; aead_ok_cnt <= aead_ok_cnt + 16'd1; ep <= 11'd0; st <= S_EMA; end
                else begin ev_code <= 8'h30; ev_valid <= 1'b1; aead_fail_cnt <= aead_fail_cnt + 16'd1; st <= S_RX; end
            end
            // emit: header (0..11), then plaintext from offset 24 for AEAD packets
            S_EMA: st <= S_EMW;
            S_EMW: st <= S_EMD;
            S_EMD: begin
                out_valid <= 1'b1; out_data <= emit_b; out_auth <= aead_pkt;
                if ((aead_pkt && ep == 11'd23 + ct_len) || (!aead_pkt && ep == len - 11'd1) || (aead_pkt && ct_len == 11'd0 && ep == 11'd11)) begin
                    out_last <= 1'b1; st <= S_RX;
                end else begin
                    ep <= (aead_pkt && ep == 11'd11) ? 11'd24 : ep + 11'd1; st <= S_EMA;
                end
            end
            default: st <= S_RX;
            endcase
        end
    end
endmodule
`default_nettype wire
