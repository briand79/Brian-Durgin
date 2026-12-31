// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// lms_verify: HSS / LMS signature verification (RFC 8554, SHA-256/n=32 parameter sets,
// NIST SP 800-208). Public key, signature and message live in a byte RAM (sync read).
//   pk  = u32 L || u32 lms_type || u32 ots_type || I[16] || T[1][32]          (60 bytes)
//   sig = u32 Nspk || (lms_sig || lms_pub) * Nspk || lms_sig
// Supports L = 1..8, LMS types 5..9 (H5..H25), LM-OTS types 1..4 (W1..W8). Strict length
// checks: the signature must consume exactly sig_len bytes.
// err: 0 ok, 1 bad L/Nspk, 2 bad pk type, 3 type mismatch, 4 length, 5 q out of range, 6 root mismatch
`default_nettype none
module lms_verify (
    input  wire        clk,
    input  wire        rst,
    input  wire        start,
    input  wire [12:0] pk_off,
    input  wire [12:0] sig_off,
    input  wire [12:0] sig_len,
    input  wire [12:0] msg_off,
    input  wire [12:0] msg_len,
    output reg  [12:0] ram_addr,
    input  wire [7:0]  ram_rdata,
    output wire        busy,
    output reg         done,
    output reg         ok,
    output reg  [3:0]  err
);
    // ---------------- main FSM states ----------------
    localparam M_IDLE=5'd0, M_HDR=5'd1, M_HDR2=5'd2, M_HCHK=5'd3, M_PK=5'd4, M_PKDEC=5'd5, M_SH=5'd6,
               M_SHCHK=5'd7, M_STCHK=5'd9, M_Q=5'd10, M_QW=5'd11, M_CK=5'd12, M_KB=5'd13,
               M_Y=5'd14, M_YS=5'd15, M_CH=5'd16, M_CHW=5'd17, M_ZF=5'd18, M_KW=5'd19, M_LEAF=5'd20,
               M_LEAFW=5'd21, M_PATH=5'd22, M_PATHH=5'd23, M_PATHW=5'd24, M_CMP=5'd25, M_DONE=5'd26,
               M_READ=5'd27, M_FEED=5'd28;
    // feed kinds
    localparam K_MESG=3'd0, K_CHAIN=3'd1, K_LEAF=3'd2, K_INTR=3'd3, K_PBLC=3'd4, K_ZF=3'd5;
    reg [4:0]  st, rret;
    // read sub-op
    reg [12:0] rbase; reg [5:0] ri, rn; reg rph; reg [447:0] rsh;
    // feed sub-op
    reg [2:0]  fkind; reg ftgt; reg [12:0] fk, flen; reg flast_en; reg fph; reg [12:0] fmo;
    // working registers
    reg [3:0]  L, lv_left; reg [31:0] nspk_r;
    reg [12:0] cur_pk, cur_sig, end_off, mo, ml;
    reg [31:0] pubtype, otstype; reg [127:0] I; reg [255:0] T1, C, Qd, tmp, pathr;
    reg [31:0] q; reg [3:0] w; reg [8:0] p; reg [3:0] ls; reg [4:0] h;
    reg [15:0] lms_len; reg [271:0] S; reg [15:0] cks; reg [8:0] cku; reg [255:0] cq;
    reg [8:0] ci; reg [7:0] cj; reg [32:0] node; reg [4:0] pi;
    reg [3:0] err_n;
    // ---------------- hashers ----------------
    reg a_start, b_start; wire a_rdy, b_rdy, a_done, b_done; wire [255:0] a_dig, b_dig;
    wire [7:0] fbyte; wire fvalid = (st == M_FEED) && fph;
    wire flast = flast_en && (fk == flen - 13'd1);
    sha256_stream hA(.clk(clk),.rst(rst),.start(a_start),.in_valid(fvalid && !ftgt),.in_byte(fbyte),.in_last(flast),
                     .finish_empty(1'b0),.in_ready(a_rdy),.done(a_done),.digest(a_dig));
    sha256_stream hB(.clk(clk),.rst(rst),.start(b_start),.in_valid(fvalid && ftgt),.in_byte(fbyte),.in_last(flast),
                     .finish_empty(1'b0),.in_ready(b_rdy),.done(b_done),.digest(b_dig));
    wire t_rdy = ftgt ? b_rdy : a_rdy;
    // ---------------- feed byte generator ----------------
    function [7:0] b32(input [255:0] v, input [4:0] idx); b32 = v[255 - {idx, 3'b000} -: 8]; endfunction
    wire [31:0] fx = (fkind == K_LEAF) ? node[31:0] : (fkind == K_INTR) ? node[32:1] : q;
    wire [15:0] fy = (fkind == K_MESG) ? 16'h8181 : (fkind == K_CHAIN) ? {7'd0, ci} :
                     (fkind == K_LEAF) ? 16'h8282 : (fkind == K_INTR) ? 16'h8383 : 16'h8080;
    wire [255:0] il = node[0] ? pathr : tmp;     // left child for the interior hash
    wire [255:0] ir = node[0] ? tmp : pathr;
    wire [12:0] fk22 = fk - 13'd22, fk23 = fk - 13'd23, fk54 = fk - 13'd54;
    reg [7:0] fb;
    always @(*) begin
        fb = 8'h00;
        if (fkind == K_ZF) fb = b32(tmp, fk[4:0]);
        else if (fk < 13'd16) fb = I[127 - {fk[3:0], 3'b000} -: 8];
        else if (fk < 13'd20) fb = fx[31 - {fk[1:0], 3'b000} -: 8];
        else if (fk < 13'd22) fb = fk[0] ? fy[7:0] : fy[15:8];
        else case (fkind)
            K_MESG:  fb = (fk < 13'd54) ? b32(C, fk22[4:0]) : ram_rdata;
            K_CHAIN: fb = (fk == 13'd22) ? cj : b32(tmp, fk23[4:0]);
            K_LEAF:  fb = b32(tmp, fk22[4:0]);
            K_INTR:  fb = (fk < 13'd54) ? b32(il, fk22[4:0]) : b32(ir, fk54[4:0]);
            default: fb = 8'h00;
        endcase
    end
    assign fbyte = fb;
    // RAM address: read sub-op or message tail of a MESG feed
    always @(*) begin
        if (st == M_FEED) ram_addr = fmo + (fk - 13'd54);
        else ram_addr = rbase + {7'd0, ri};
    end
    assign busy = (st != M_IDLE);
    // parameter decode
    wire [15:0] sig_lms_len = 16'd44 + ({7'd0, p} << 5) + ({11'd0, h} << 5);
    wire [8:0]  ymax = (9'd1 << w) - 9'd1;
    wire [7:0]  coef = S[271:264] >> (4'd8 - w);
    wire [7:0]  ckcoef = cq[255:248] >> (4'd8 - w);
    // RAM offsets (all bounded below 8192 by the length checks, so the 13-bit slices cannot wrap)
    wire [15:0] y_addr16 = {3'd0, cur_sig} + 16'd40 + {7'd0, ci} * 16'd32;
    wire [15:0] pa_addr16 = {3'd0, cur_sig} + 16'd44 + {7'd0, p} * 16'd32 + {11'd0, pi} * 16'd32;
    wire [15:0] st_addr16 = {3'd0, cur_sig} + 16'd40 + {7'd0, p} * 16'd32;
    // start helpers
    task do_read(input [12:0] base, input [5:0] n, input [4:0] r);
    begin rbase <= base; rn <= n; ri <= 6'd0; rph <= 1'b0; rret <= r; st <= M_READ; end
    endtask
    task do_feed(input t, input [2:0] kind, input [12:0] len, input le, input [4:0] r);
    begin ftgt <= t; fkind <= kind; flen <= len; fk <= 13'd0; flast_en <= le; rret <= r;
          fph <= 1'b1; st <= M_FEED; end
    endtask
    task fail(input [3:0] e); begin err_n <= e; st <= M_DONE; end endtask
    always @(posedge clk) begin
        done <= 1'b0; a_start <= 1'b0; b_start <= 1'b0;
        if (rst) begin
            st <= M_IDLE; rret <= M_IDLE; ok <= 1'b0; err <= 4'd0; err_n <= 4'd0;
            rbase <= 0; ri <= 0; rn <= 0; rph <= 0; rsh <= 0;
            fkind <= 0; ftgt <= 0; fk <= 0; flen <= 0; flast_en <= 0; fph <= 0; fmo <= 0;
            L <= 0; lv_left <= 0; nspk_r <= 0; cur_pk <= 0; cur_sig <= 0; end_off <= 0; mo <= 0; ml <= 0;
            pubtype <= 0; otstype <= 0; I <= 0; T1 <= 0; C <= 0; Qd <= 0; tmp <= 0; pathr <= 0; q <= 0;
            w <= 0; p <= 0; ls <= 0; h <= 0; lms_len <= 0; S <= 0; cks <= 0; cku <= 0; cq <= 0;
            ci <= 0; cj <= 0; node <= 0; pi <= 0;
        end else case (st)
            M_IDLE: if (start) begin ok <= 1'b0; err <= 4'd0; do_read(pk_off, 6'd4, M_HDR); end
            // ---------------- generic sub-ops ----------------
            M_READ: begin            // rph=0: address presented (ram latches); rph=1: capture
                if (!rph) rph <= 1'b1;
                else begin
                    rsh <= {rsh[439:0], ram_rdata}; ri <= ri + 6'd1; rph <= 1'b0;
                    if (ri + 6'd1 == rn) st <= rret;
                end
            end
            M_FEED: begin
                if (!fph) fph <= 1'b1;                       // RAM byte now valid for the new fk
                else if (t_rdy) begin
                    fk <= fk + 13'd1;
                    if (fk + 13'd1 == flen) begin st <= rret; fph <= 1'b0; end
                    else if (fkind == K_MESG && fk + 13'd1 >= 13'd54) fph <= 1'b0;
                end
            end
            // ---------------- HSS header ----------------
            M_HDR:  begin L <= (rsh[31:4] == 28'd0) ? rsh[3:0] : 4'd0; do_read(sig_off, 6'd4, M_HDR2); end
            M_HDR2: begin nspk_r <= rsh[31:0]; st <= M_HCHK; end
            M_HCHK: begin
                if (L < 4'd1 || L > 4'd8 || nspk_r != {28'd0, L - 4'd1}) fail(4'd1);
                else if ({1'b0, sig_off} + {1'b0, sig_len} > 14'd8192 || {1'b0, pk_off} + 14'd60 > 14'd8192 ||
                         {1'b0, msg_off} + {1'b0, msg_len} > 14'd8192) fail(4'd4);
                else begin cur_pk <= pk_off + 13'd4; cur_sig <= sig_off + 13'd4; lv_left <= L;
                           end_off <= sig_off + sig_len; st <= M_PK; end
            end
            M_PK: do_read(cur_pk, 6'd56, M_PKDEC);
            M_PKDEC: begin
                pubtype <= rsh[447:416]; otstype <= rsh[415:384]; I <= rsh[383:256]; T1 <= rsh[255:0];
                if (rsh[447:420] != 0 || rsh[419:416] < 4'd5 || rsh[419:416] > 4'd9 ||
                    rsh[415:387] != 0 || rsh[386:384] < 3'd1 || rsh[386:384] > 3'd4) fail(4'd2);
                else begin
                    h <= 5'd5 * (rsh[419:416] - 4'd4);
                    case (rsh[386:384])
                        3'd1: begin w <= 4'd1; p <= 9'd265; ls <= 4'd7; end
                        3'd2: begin w <= 4'd2; p <= 9'd133; ls <= 4'd6; end
                        3'd3: begin w <= 4'd4; p <= 9'd67;  ls <= 4'd4; end
                        default: begin w <= 4'd8; p <= 9'd34; ls <= 4'd0; end
                    endcase
                    st <= M_SH;
                end
            end
            M_SH: begin
                lms_len <= sig_lms_len;
                // length checks (16-bit arithmetic so oversize W1 signatures cannot wrap)
                if (lv_left > 4'd1 ? ({3'd0, cur_sig} + sig_lms_len + 16'd56 > {3'd0, end_off})
                                   : ({3'd0, cur_sig} + sig_lms_len != {3'd0, end_off})) fail(4'd4);
                else do_read(cur_sig, 6'd40, M_SHCHK);
            end
            M_SHCHK: begin
                q <= rsh[319:288]; C <= rsh[255:0];
                if (rsh[287:256] != otstype) fail(4'd3);
                else if ((rsh[319:288] >> h) != 32'd0) fail(4'd5);
                else do_read(st_addr16[12:0], 6'd4, M_STCHK);
            end
            M_STCHK: begin
                if (rsh[31:0] != pubtype) fail(4'd3);
                else begin
                    if (lv_left > 4'd1) begin mo <= cur_sig + lms_len[12:0]; ml <= 13'd56; end
                    else begin mo <= msg_off; ml <= msg_len; end
                    st <= M_Q;
                end
            end
            // Q = H(I || u32 q || D_MESG || C || message)
            M_Q:  begin a_start <= 1'b1; fmo <= mo; do_feed(1'b0, K_MESG, 13'd54 + ml, 1'b1, M_QW); end
            M_QW: if (a_done) begin Qd <= a_dig; cq <= a_dig; cks <= 16'd0; cku <= 9'd256 >> 0; ci <= 9'd0; st <= M_CK; end
            M_CK: begin    // checksum: sum of (2^w - 1 - coef) over the n*8/w digits of Q
                if (cku == 9'd0) begin
                    S <= {Qd, cks << ls}; b_start <= 1'b1; st <= M_KB;
                end else begin
                    cks <= cks + {8'd0, ymax[7:0]} - {8'd0, ckcoef};
                    cq <= cq << w; cku <= cku - {5'd0, w};
                end
            end
            M_KB: do_feed(1'b1, K_PBLC, 13'd22, 1'b0, M_Y);  // Kc hasher: I || q || D_PBLC
            // chains
            M_Y:  begin cj <= coef; S <= S << w; do_read(y_addr16[12:0], 6'd32, M_YS); end
            M_YS: begin tmp <= rsh[255:0]; st <= M_CH; end
            M_CH: begin
                if ({1'b0, cj} < ymax) begin a_start <= 1'b1; do_feed(1'b0, K_CHAIN, 13'd55, 1'b1, M_CHW); end
                else do_feed(1'b1, K_ZF, 13'd32, (ci == p - 9'd1), M_ZF);
            end
            M_CHW: if (a_done) begin tmp <= a_dig; cj <= cj + 8'd1; st <= M_CH; end
            M_ZF: begin
                if (ci == p - 9'd1) st <= M_KW;
                else begin ci <= ci + 9'd1; st <= M_Y; end
            end
            M_KW: if (b_done) begin tmp <= b_dig; node <= (33'd1 << h) + {1'b0, q}; st <= M_LEAF; end
            // leaf and authentication path
            M_LEAF:  begin a_start <= 1'b1; do_feed(1'b0, K_LEAF, 13'd54, 1'b1, M_LEAFW); end
            M_LEAFW: if (a_done) begin tmp <= a_dig; pi <= 5'd0; st <= M_PATH; end
            M_PATH: begin
                if (node <= 33'd1) st <= M_CMP;
                else do_read(pa_addr16[12:0], 6'd32, M_PATHH);
            end
            M_PATHH: begin pathr <= rsh[255:0]; a_start <= 1'b1; do_feed(1'b0, K_INTR, 13'd86, 1'b1, M_PATHW); end
            M_PATHW: if (a_done) begin tmp <= a_dig; node <= node >> 1; pi <= pi + 5'd1; st <= M_PATH; end
            M_CMP: begin
                if (tmp != T1) fail(4'd6);
                else if (lv_left > 4'd1) begin
                    cur_pk <= cur_sig + lms_len[12:0]; cur_sig <= cur_sig + lms_len[12:0] + 13'd56;
                    lv_left <= lv_left - 4'd1; st <= M_PK;
                end else begin err_n <= 4'd0; st <= M_DONE; end
            end
            M_DONE: begin done <= 1'b1; ok <= (err_n == 4'd0); err <= err_n; st <= M_IDLE; end
            default: st <= M_IDLE;
        endcase
    end
`ifdef FORMAL
    initial begin
        st = 5'd0; rret = 5'd0; ok = 1'b0; err = 4'd0; err_n = 4'd0;
        done = 1'b0; a_start = 1'b0; b_start = 1'b0;
        rbase = 13'd0; ri = 6'd0; rn = 6'd0; rph = 1'b0; rsh = 448'd0;
        fkind = 3'd0; ftgt = 1'b0; fk = 13'd0; flen = 13'd0; flast_en = 1'b0;
        fph = 1'b0; fmo = 13'd0;
        L = 4'd0; lv_left = 4'd0; nspk_r = 32'd0;
        cur_pk = 13'd0; cur_sig = 13'd0; end_off = 13'd0; mo = 13'd0; ml = 13'd0;
        pubtype = 32'd0; otstype = 32'd0; I = 128'd0; T1 = 256'd0; C = 256'd0;
        Qd = 256'd0; tmp = 256'd0; pathr = 256'd0; q = 32'd0;
        w = 4'd0; p = 9'd0; ls = 4'd0; h = 5'd0; lms_len = 16'd0; S = 272'd0;
        cks = 16'd0; cku = 9'd0; cq = 256'd0; ci = 9'd0; cj = 8'd0;
        node = 33'd0; pi = 5'd0;
    end
    reg f_first;
    reg f_past_valid;
    reg f_reset_done;
    reg [4:0] h_st;
    reg h_rst;
    reg [3:0] h_err_n;
    reg [3:0] h_L;
    reg [31:0] h_nspk;
    reg [447:0] h_rsh;
    reg [31:0] h_otstype;
    reg [31:0] h_pubtype;
    reg [4:0] h_h;
    reg [255:0] h_tmp;
    reg [255:0] h_T1;
    initial begin
        f_first = 1'b1;
        f_past_valid = 1'b0;
        f_reset_done = 1'b0;
        h_st = 5'd0;
        h_rst = 1'b0;
        h_err_n = 4'd0;
        h_L = 4'd0;
        h_nspk = 32'd0;
        h_rsh = 448'd0;
        h_otstype = 32'd0;
        h_pubtype = 32'd0;
        h_h = 5'd0;
        h_tmp = 256'd0;
        h_T1 = 256'd0;
    end
    always @(*) begin
        if (f_first) assume (rst);
    end
    always @(posedge clk) begin
        f_first <= 1'b0;
        f_past_valid <= 1'b1;
        if (rst) f_reset_done <= 1'b1;
        h_st <= st;
        h_rst <= rst;
        h_err_n <= err_n;
        h_L <= L;
        h_nspk <= nspk_r;
        h_rsh <= rsh;
        h_otstype <= otstype;
        h_pubtype <= pubtype;
        h_h <= h;
        h_tmp <= tmp;
        h_T1 <= T1;
        if (f_past_valid && !h_rst) begin
            if (done) begin
                assert (h_st == M_DONE);
                assert (ok == (h_err_n == 4'd0));
                if (h_err_n == 4'd2 || h_err_n == 4'd3 ||
                    h_err_n == 4'd5 || h_err_n == 4'd6) begin
                    assert (!ok);
                end
            end
            if (h_st == M_HCHK &&
                (h_L < 4'd1 || h_L > 4'd8 || h_nspk != {28'd0, h_L - 4'd1})) begin
                assert (st == M_DONE);
                assert (err_n == 4'd1);
            end
            if (h_st == M_PKDEC &&
                (h_rsh[447:420] != 28'd0 || h_rsh[419:416] < 4'd5 || h_rsh[419:416] > 4'd9 ||
                 h_rsh[415:387] != 29'd0 || h_rsh[386:384] < 3'd1 || h_rsh[386:384] > 3'd4)) begin
                assert (st == M_DONE);
                assert (err_n == 4'd2);
            end
            if (h_st == M_SHCHK && h_rsh[287:256] != h_otstype) begin
                assert (st == M_DONE);
                assert (err_n == 4'd3);
            end
            if (h_st == M_SHCHK && h_rsh[287:256] == h_otstype &&
                ((h_rsh[319:288] >> h_h) != 32'd0)) begin
                assert (st == M_DONE);
                assert (err_n == 4'd5);
            end
            if (h_st == M_STCHK && h_rsh[31:0] != h_pubtype) begin
                assert (st == M_DONE);
                assert (err_n == 4'd3);
            end
            if (h_st == M_CMP && h_tmp != h_T1) begin
                assert (st == M_DONE);
                assert (err_n == 4'd6);
            end
        end
        cover (f_reset_done && done && ok);
        cover (f_reset_done && done && !ok);
    end
`endif
endmodule
`default_nettype wire
