// WS2 follow-through STRENGTHENED COPY of aead_chacha20_poly1305_formal.v (C6 package of record).
// Identical to the filed harness except two auxiliary assertions added in the FORMAL
// section (marked inline). The five filed claims are unchanged, verbatim.
// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// aead_chacha20_poly1305: RFC 8439 AEAD_CHACHA20_POLY1305 decrypt-and-verify engine working on a
// byte buffer (sync-read RAM port). Computes the tag over AAD (<= 16 bytes) and ciphertext,
// compares it in constant time with tag_in, and only if it matches decrypts in place.
// Unauthenticated plaintext is never written.
`default_nettype none
module aead_chacha20_poly1305 (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [255:0] key,
    input  wire [95:0]  nonce,
    input  wire [10:0]  aad_off,
    input  wire [4:0]   aad_len,
    input  wire [10:0]  ct_off,
    input  wire [10:0]  ct_len,
    input  wire [127:0] tag_in,
    output reg  [10:0]  buf_addr,
    input  wire [7:0]   buf_rdata,
    output reg          buf_we,
    output reg  [7:0]   buf_wdata,
    output wire         busy,
    output reg          done,
    output reg          tag_ok,
    output reg  [127:0] tag_calc
);
    localparam S_IDLE=4'd0, S_OTK=4'd1, S_LA=4'd2, S_LD=4'd3, S_ABS=4'd4, S_CT=4'd5, S_LEN=4'd6,
               S_FIN=4'd7, S_WTAG=4'd8, S_KS=4'd9, S_DA=4'd10, S_DR=4'd11, S_DW=4'd12, S_DONE=4'd13, S_LW=4'd14;
    reg [3:0] st, ret;
    reg [255:0] k_q; reg [95:0] n_q; reg [10:0] aoff, coff, clen, pos; reg [4:0] alen; reg [127:0] tin;
    reg [127:0] blkv; reg [4:0] li, ln; reg [10:0] lbase;
    reg cc_start; reg [31:0] cc_ctr; wire cc_done; wire [511:0] cc_out; wire cc_busy;
    reg [511:0] ks; reg [5:0] kb;
    reg p_init, p_abs, p_fin; reg [127:0] p_blk; wire p_ready, p_tv; wire [127:0] p_tag;
    chacha20_core u_cc(.clk(clk),.rst(rst),.start(cc_start),.key(k_q),.counter(cc_ctr),.nonce(n_q),
                       .done(cc_done),.block_out(cc_out),.busy(cc_busy));
    poly1305_core u_p(.clk(clk),.rst(rst),.init(p_init),.key(cc_out[255:0]),.absorb(p_abs),.blk(p_blk),
                      .blk_len(5'd16),.finish(p_fin),.ready(p_ready),.tag_valid(p_tv),.tag(p_tag));
    wire [10:0] rem = clen - pos;
    assign busy = (st != S_IDLE);
    always @(posedge clk) begin
        done <= 1'b0; cc_start <= 1'b0; p_init <= 1'b0; p_abs <= 1'b0; p_fin <= 1'b0; buf_we <= 1'b0;
        if (rst) begin
            st <= S_IDLE; ret <= S_IDLE; tag_ok <= 1'b0; tag_calc <= 0; buf_addr <= 0; buf_wdata <= 0;
            k_q <= 0; n_q <= 0; aoff <= 0; coff <= 0; clen <= 0; pos <= 0; alen <= 0; tin <= 0;
            blkv <= 0; li <= 0; ln <= 0; lbase <= 0; cc_ctr <= 0; ks <= 0; kb <= 0; p_blk <= 0;
        end else case (st)
            S_IDLE: if (start) begin
                k_q <= key; n_q <= nonce; aoff <= aad_off; alen <= aad_len; coff <= ct_off; clen <= ct_len;
                tin <= tag_in; tag_ok <= 1'b0; cc_ctr <= 32'd0; cc_start <= 1'b1; st <= S_OTK;
            end
            S_OTK: if (cc_done) begin
                p_init <= 1'b1; pos <= 11'd0;
                if (alen != 5'd0) begin lbase <= aoff; ln <= alen; li <= 5'd0; blkv <= 128'd0; ret <= S_CT; st <= S_LA; end
                else st <= S_CT;
            end
            // ---- load up to 16 bytes, zero padded, little-endian into blkv, then absorb ----
            S_LA: begin buf_addr <= lbase + {6'd0, li}; st <= S_LW; end
            S_LW: st <= S_LD;
            S_LD: begin blkv[{li[3:0], 3'b000} +: 8] <= buf_rdata; li <= li + 5'd1; st <= (li + 5'd1 == ln) ? S_ABS : S_LA; end
            S_ABS: if (p_ready) begin p_blk <= blkv; p_abs <= 1'b1; st <= ret; end
            S_CT: if (p_ready && !p_abs) begin
                if (pos < clen) begin
                    lbase <= coff + pos; ln <= (rem >= 11'd16) ? 5'd16 : rem[4:0]; li <= 5'd0;
                    blkv <= 128'd0; pos <= pos + 11'd16; ret <= S_CT; st <= S_LA;
                end else st <= S_LEN;
            end
            S_LEN: if (p_ready && !p_abs) begin
                p_blk <= {53'd0, clen, 59'd0, alen}; p_abs <= 1'b1; st <= S_FIN;
            end
            S_FIN: if (p_ready && !p_abs) begin p_fin <= 1'b1; st <= S_WTAG; end
            S_WTAG: if (p_tv) begin
                tag_calc <= p_tag;
                tag_ok <= ~|(p_tag ^ tin);                    // constant-time compare (all 128 bits)
                if (~|(p_tag ^ tin) && clen != 11'd0) begin pos <= 11'd0; cc_ctr <= 32'd1; cc_start <= 1'b1; st <= S_KS; end
                else st <= S_DONE;
            end
            S_KS: if (cc_done) begin ks <= cc_out; kb <= 6'd0; st <= S_DA; end
            S_DA: begin buf_addr <= coff + pos; st <= S_DR; end
            S_DR: st <= S_DW;
            S_DW: begin
                buf_we <= 1'b1; buf_wdata <= buf_rdata ^ ks[{kb, 3'b000} +: 8];
                pos <= pos + 11'd1; kb <= kb + 6'd1;
                if (pos + 11'd1 == clen) st <= S_DONE;
                else if (kb == 6'd63) begin cc_ctr <= cc_ctr + 32'd1; cc_start <= 1'b1; st <= S_KS; end
                else st <= S_DA;
            end
            S_DONE: begin done <= 1'b1; st <= S_IDLE; end
            default: st <= S_IDLE;
        endcase
    end
`ifdef FORMAL
    initial begin
        st = 4'd0; ret = 4'd0; tag_ok = 1'b0; tag_calc = 128'd0;
        buf_addr = 11'd0; buf_wdata = 8'd0; buf_we = 1'b0; done = 1'b0;
        k_q = 256'd0; n_q = 96'd0; aoff = 11'd0; coff = 11'd0; clen = 11'd0;
        pos = 11'd0; alen = 5'd0; tin = 128'd0; blkv = 128'd0;
        li = 5'd0; ln = 5'd0; lbase = 11'd0; cc_ctr = 32'd0;
        ks = 512'd0; kb = 6'd0; p_blk = 128'd0;
        cc_start = 1'b0; p_init = 1'b0; p_abs = 1'b0; p_fin = 1'b0;
    end
    reg f_first;
    reg f_past_valid;
    reg f_reset_done;
    reg f_tag_verified;
    reg [3:0] h_st;
    reg h_rst;
    reg h_tag_ok;
    reg h_p_tv;
    reg [127:0] h_p_tag;
    reg [127:0] h_tin;
    initial begin
        f_first = 1'b1;
        f_past_valid = 1'b0;
        f_reset_done = 1'b0;
        f_tag_verified = 1'b0;
        h_st = 4'd0;
        h_rst = 1'b0;
        h_tag_ok = 1'b0;
        h_p_tv = 1'b0;
        h_p_tag = 128'd0;
        h_tin = 128'd0;
    end
    always @(*) begin
        if (f_first) assume (rst);
    end
    always @(posedge clk) begin
        f_first <= 1'b0;
        f_past_valid <= 1'b1;
        if (rst) f_reset_done <= 1'b1;
        if (rst) f_tag_verified <= 1'b0;
        else if (st == S_IDLE && start) f_tag_verified <= 1'b0;
        else if (st == S_WTAG && p_tv) f_tag_verified <= (p_tag == tin);
        h_st <= st;
        h_rst <= rst;
        h_tag_ok <= tag_ok;
        h_p_tv <= p_tv;
        h_p_tag <= p_tag;
        h_tin <= tin;
        if (f_reset_done && !rst) begin
            // WS2 follow-through auxiliary invariants (scaffolding, not claims):
            // the decrypt-path states S_KS/S_DA/S_DR/S_DW are reachable only
            // through a passed S_WTAG tag comparison, and tag_ok /
            // f_tag_verified hold that result until the next run. The filed
            // claims are not k-inductive without them: the stub cc_done is
            // anyseq and can stall in S_KS for any finite window, so the step
            // counterexample parks in S_KS with tag_ok clear and completes a
            // buffer write after the window ends.
            assert (st != S_KS && st != S_DA && st != S_DR && st != S_DW || tag_ok);
            assert (st != S_KS && st != S_DA && st != S_DR && st != S_DW || f_tag_verified);
            assert (!buf_we || h_tag_ok);
            assert (tag_ok == f_tag_verified);
        end
        if (f_past_valid && !h_rst) begin
            // WS2 follow-through auxiliary invariants, second set (same
            // invariants as above but under this block's gate): the filed
            // assertions mix two gates -- the buf_we / tag_ok equality
            // assertions sit under (f_reset_done && !rst) while the done
            // assertions sit under (f_past_valid && !h_rst). In an induction
            // step the state is arbitrary, f_reset_done can stay clear
            // (no reset in the window), and then tag_ok and f_tag_verified
            // can disagree forever on the decrypt path: both registers have
            // identical update rules, so their equality is inductive, and
            // with the decrypt-path invariants below the done&&tag_ok claim
            // closes. Scaffolding only; the filed claims are unchanged.
            assert (tag_ok == f_tag_verified);
            // The return-state register ret is only ever loaded with S_CT
            // (and reset to S_IDLE): S_ABS jumps to ret, so without this
            // invariant the step counterexample parks in S_ABS with
            // ret == S_DW and p_ready held low (anyseq stall), then enters
            // the decrypt path with tag_ok clear when p_ready rises.
            assert (ret == S_IDLE || ret == S_CT);
            assert (st != S_KS && st != S_DA && st != S_DR && st != S_DW || tag_ok);
            assert (st != S_KS && st != S_DA && st != S_DR && st != S_DW || f_tag_verified);
            if (h_st == S_WTAG && h_p_tv) begin
                assert (tag_ok == (h_p_tag == h_tin));
            end
            if (done) begin
                assert (h_st == S_DONE);
            end
            if (done && tag_ok) begin
                assert (f_tag_verified);
            end
            if (h_st == S_DONE) begin
                assert (done);
            end
        end
        cover (f_reset_done && buf_we);
        cover (f_reset_done && done && tag_ok);
        cover (f_reset_done && done && !tag_ok);
    end
`endif
endmodule
`default_nettype wire
