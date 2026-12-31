// mldsa87_verify_top: on-chip ML-DSA-87 (FIPS 204) signature VERIFY core.
// Design by Brian Joseph Durgin. Code by Muse.
// Verify only: no key generation, no signing.
// Parameter set ML-DSA-87: q = 8380417, n = 256, k = 8, l = 7, d = 13,
// tau = 60, beta = 120, gamma1 = 2^19, gamma2 = (q-1)/32 = 261888,
// omega = 75, ctilde length 64 bytes, pk 2592 bytes, sig 4627 bytes.
// Interface: host loads pk (sel 0), sig (sel 1), msg (sel 2), ctx (sel 3)
// byte by byte after a load_clear pulse, sets msg_len / ctx_len, pulses
// start. Pure ML-DSA (no pre-hash). done rises with valid set when the
// verdict is ready. This performs the ML-DSA-87 verification that the
// sol_lattice_envelope RTL previously took as an external auth_ok input.
// Paper/simulation RTL: one shared Keccak sponge and one shared NTT
// engine, byte-serial host port, not area or timing optimized and not
// constant-time.
`timescale 1ns/1ps
module mldsa87_verify_top (
    input  wire       clk,
    input  wire       rst,
    input  wire       load_clear,
    input  wire       load_valid,
    input  wire [1:0] load_sel,
    input  wire [7:0] load_byte,
    input  wire [8:0] msg_len,
    input  wire [7:0] ctx_len,
    input  wire       start,
    output reg        busy,
    output reg        done,
    output reg        valid
);
    function [12:0] pbase;
        input [4:0] p;
        begin
            pbase = {p, 8'd0};
        end
    endfunction

    reg [7:0] pk_buf [0:2591];
    reg [7:0] sig_buf [0:4626];
    reg [7:0] msg_buf [0:255];
    reg [7:0] ctx_buf [0:254];
    reg [11:0] ld_pk;
    reg [12:0] ld_sig;
    reg [8:0] ld_msg;
    reg [7:0] ld_ctx;

    always @(posedge clk) begin
        if (rst || load_clear) begin
            ld_pk <= 12'd0;
            ld_sig <= 13'd0;
            ld_msg <= 9'd0;
            ld_ctx <= 8'd0;
        end else if (load_valid && !busy) begin
            case (load_sel)
                2'd0: begin
                    pk_buf[ld_pk] <= load_byte;
                    ld_pk <= ld_pk + 12'd1;
                end
                2'd1: begin
                    sig_buf[ld_sig] <= load_byte;
                    ld_sig <= ld_sig + 13'd1;
                end
                2'd2: begin
                    msg_buf[ld_msg] <= load_byte;
                    ld_msg <= ld_msg + 9'd1;
                end
                default: begin
                    ctx_buf[ld_ctx] <= load_byte;
                    ld_ctx <= ld_ctx + 8'd1;
                end
            endcase
        end
    end

    reg  [12:0] top_addr;
    reg         top_wen;
    reg  [22:0] top_wdata;
    wire [12:0] eng_addr;
    wire        eng_wen;
    wire [22:0] eng_wdata;
    wire [22:0] ram_rdata;
    reg         own_ntt;
    wire [12:0] ram_addr = own_ntt ? eng_addr : top_addr;
    wire        ram_wen = own_ntt ? eng_wen : top_wen;
    wire [22:0] ram_wdata = own_ntt ? eng_wdata : top_wdata;
    poly_ram ram (.clk(clk), .addr(ram_addr), .wen(ram_wen), .wdata(ram_wdata), .rdata(ram_rdata));

    reg         ntt_start;
    reg         ntt_inverse;
    reg  [12:0] ntt_base;
    wire        ntt_busy;
    wire        ntt_done;
    ntt_engine ntt_eng (
        .clk(clk), .rst(rst), .start(ntt_start), .inverse(ntt_inverse), .base(ntt_base),
        .busy(ntt_busy), .done(ntt_done), .ram_addr(eng_addr), .ram_wen(eng_wen),
        .ram_wdata(eng_wdata), .ram_rdata(ram_rdata)
    );

    reg         sp_start;
    reg  [1:0]  sp_mode;
    reg         sp_in_valid;
    reg  [7:0]  sp_in_byte;
    wire        sp_in_ready;
    reg         sp_absorb_done;
    wire        sp_out_valid;
    wire [7:0]  sp_out_byte;
    reg         sp_out_ready;
    reg         sp_finish;
    wire        sp_busy;
    shake_sponge sponge (
        .clk(clk), .rst(rst), .start(sp_start), .mode(sp_mode),
        .in_valid(sp_in_valid), .in_byte(sp_in_byte), .in_ready(sp_in_ready),
        .absorb_done(sp_absorb_done), .out_valid(sp_out_valid), .out_byte(sp_out_byte),
        .out_ready(sp_out_ready), .finish(sp_finish), .busy(sp_busy)
    );

    function [3:0] use_hint;
        input [22:0] r;
        input h;
        reg signed [31:0] rs;
        reg signed [31:0] r0s;
        reg [31:0] r0raw;
        reg signed [31:0] diff;
        reg [31:0] r1;
        begin
            rs = {9'd0, r};
            r0raw = {9'd0, r} % 32'd523776;
            r0s = (r0raw > 32'd261888) ? ($signed(r0raw) - 32'sd523776) : $signed(r0raw);
            diff = rs - r0s;
            if (diff == 32'sd8380416) begin
                r1 = 32'd0;
                r0s = r0s - 32'sd1;
            end else begin
                r1 = diff / 32'sd523776;
            end
            if (!h)
                use_hint = r1[3:0];
            else if (r0s > 32'sd0)
                use_hint = (r1 + 32'd1) % 32'd16;
            else
                use_hint = (r1 + 32'd15) % 32'd16;
        end
    endfunction

    localparam S_IDLE    = 6'd0;
    localparam S_ZU      = 6'd1;
    localparam S_NTT_L   = 6'd2;
    localparam S_NTT_W   = 6'd3;
    localparam S_ZNTT_N  = 6'd4;
    localparam S_HP_INIT = 6'd5;
    localparam S_HP_OFF  = 6'd6;
    localparam S_HP_IDX  = 6'd7;
    localparam S_HP_TAIL = 6'd8;
    localparam S_TU      = 6'd9;
    localparam S_TNTT_N  = 6'd10;
    localparam S_F_START = 6'd11;
    localparam S_F_FEED  = 6'd12;
    localparam S_F_PAD   = 6'd13;
    localparam S_F_SQZ   = 6'd14;
    localparam S_SB_PAD  = 6'd15;
    localparam S_SB_SIGN = 6'd16;
    localparam S_SB_ZERO = 6'd17;
    localparam S_SB_DRAW = 6'd18;
    localparam S_C2RAM   = 6'd19;
    localparam S_WZ      = 6'd20;
    localparam S_SA_PAD  = 6'd21;
    localparam S_SA_PARSE = 6'd22;
    localparam S_SA_WR   = 6'd23;
    localparam S_PW_A    = 6'd24;
    localparam S_PW_B    = 6'd25;
    localparam S_PW_C    = 6'd26;
    localparam S_PW_D    = 6'd27;
    localparam S_PW_W1   = 6'd39;
    localparam S_PW_W2   = 6'd40;
    localparam S_FW_RW   = 6'd41;
    localparam S_MAC_N   = 6'd28;
    localparam S_SUBM_S  = 6'd29;
    localparam S_INTT_N  = 6'd30;
    localparam S_FW_RA   = 6'd31;
    localparam S_FW_RB   = 6'd32;
    localparam S_FW_PRES = 6'd33;
    localparam S_FW_PAD  = 6'd34;
    localparam S_DONE    = 6'd35;
    localparam S_MU_SET  = 6'd36;
    localparam S_SB_SET  = 6'd37;
    localparam S_FIN_SET = 6'd38;

    localparam JOB_TR = 3'd0;
    localparam JOB_MU = 3'd1;
    localparam JOB_RHOIJ = 3'd2;
    localparam JOB_CT = 3'd3;
    localparam JOB_MU64 = 3'd4;
    localparam JOB_FINAL = 3'd5;

    reg [5:0] state;
    reg [5:0] ret_state;
    reg fail;
    reg cmp_fail;

    reg [2:0] pj;
    reg [3:0] pi;
    reg [8:0] cn;
    reg [22:0] aval;
    reg [22:0] bval;

    reg [2:0] job;
    reg [15:0] feed_idx;
    reg [15:0] feed_total;
    reg [15:0] out_idx;
    reg [15:0] out_total;
    reg chain;
    reg [7:0] tr_buf [0:63];
    reg [7:0] mu_buf [0:63];

    reg [255:0] hint_bits [0:7];
    reg [6:0] hp_off_cur;
    reg [6:0] hp_off_prev;
    reg [6:0] hp_pos;
    reg [7:0] hp_prev_b;
    reg hp_first;

    reg [22:0] cpoly [0:255];
    reg [63:0] signs_reg;
    reg [3:0] sign_cnt;
    reg [8:0] sb_i;
    reg [5:0] sb_bits;

    reg [15:0] sa_grp;
    reg [1:0] sa_g;
    reg [8:0] sa_cnt;
    reg [22:0] sa_cand_r;

    reg pw_mode;
    reg [5:0] after_pw;

    reg [9:0] fw_fp;
    reg [3:0] fw_w1a;

    function [7:0] feed_at;
        input [15:0] idx;
        begin
            case (job)
                JOB_TR: feed_at = pk_buf[idx[11:0]];
                JOB_MU: begin
                    if (idx < 16'd64)
                        feed_at = tr_buf[idx[5:0]];
                    else if (idx == 16'd64)
                        feed_at = 8'd0;
                    else if (idx == 16'd65)
                        feed_at = {1'b0, ctx_len};
                    else if (idx < 16'd66 + {8'd0, ctx_len})
                        feed_at = ctx_buf[idx - 16'd66];
                    else
                        feed_at = msg_buf[idx - 16'd66 - {8'd0, ctx_len}];
                end
                JOB_RHOIJ: begin
                    if (idx < 16'd32)
                        feed_at = pk_buf[idx[4:0]];
                    else if (idx == 16'd32)
                        feed_at = {5'd0, pj};
                    else
                        feed_at = {4'd0, pi[3:0]};
                end
                JOB_CT: feed_at = sig_buf[idx[5:0]];
                JOB_MU64: feed_at = mu_buf[idx[5:0]];
                default: feed_at = 8'd0;
            endcase
        end
    endfunction

    wire [15:0] zu_off = 16'd64 + {7'd0, pj} * 16'd640 + ({4'd0, cn} * 16'd20) / 16'd8;
    wire [3:0] zu_bit = cn[0] ? 4'd4 : 4'd0;
    wire [23:0] zu_word = {sig_buf[zu_off + 16'd2], sig_buf[zu_off + 16'd1], sig_buf[zu_off]};
    wire [19:0] zu_val = (zu_word >> zu_bit) & 20'hFFFFF;
    wire signed [31:0] zu_z = 32'sd524288 - {12'd0, zu_val};
    wire zu_bad = (zu_z >= 32'sd524168) || (zu_z <= -32'sd524168);
    wire [22:0] zu_mod = zu_z[31] ? (zu_z + 32'sd8380417) : zu_z[22:0];

    wire [15:0] tu_off = 16'd32 + {6'd0, pi} * 16'd320 + ({4'd0, cn} * 16'd10) / 16'd8;
    wire [3:0] tu_bit = {cn[1:0], 1'b0};
    wire [15:0] tu_w16 = {pk_buf[tu_off + 16'd1], pk_buf[tu_off]};
    wire [9:0] tu_val = (tu_w16 >> tu_bit) & 10'h3FF;

    wire [12:0] pw_asrc = pw_mode ? pbase(5'd24) : pbase(5'd25);
    wire [12:0] pw_bsrc = pw_mode ? pbase(5'd8 + {1'b0, pi[2:0]}) : pbase({2'd0, pj});
    wire [45:0] pw_prod = aval * bval;
    wire [22:0] pw_prod_mod = pw_prod % 23'd8380417;
    wire [23:0] pw_sum = ram_rdata + pw_prod_mod;
    wire [22:0] pw_mac = (pw_sum >= 24'd8380417) ? (pw_sum - 24'd8380417) : pw_sum[22:0];
    wire [22:0] pw_sub = (ram_rdata >= pw_prod_mod) ? (ram_rdata - pw_prod_mod) : (ram_rdata + 23'd8380417 - pw_prod_mod);

    wire [22:0] sa_cand = {sp_out_byte[6:0], sa_grp[15:8], sa_grp[7:0]};

    integer hi2;

    always @(posedge clk) begin
        if (rst) begin
            state <= S_IDLE;
            busy <= 1'b0;
            done <= 1'b0;
            valid <= 1'b0;
            own_ntt <= 1'b0;
            top_wen <= 1'b0;
            ntt_start <= 1'b0;
            sp_start <= 1'b0;
            sp_in_valid <= 1'b0;
            sp_absorb_done <= 1'b0;
            sp_out_ready <= 1'b0;
            sp_finish <= 1'b0;
            fail <= 1'b0;
            cmp_fail <= 1'b0;
        end else begin
            ntt_start <= 1'b0;
            sp_start <= 1'b0;
            sp_absorb_done <= 1'b0;
            sp_finish <= 1'b0;
            top_wen <= 1'b0;
            case (state)
                S_IDLE: begin
                    busy <= 1'b0;
                    done <= 1'b0;
                    if (start) begin
                        busy <= 1'b1;
                        valid <= 1'b0;
                        fail <= 1'b0;
                        cmp_fail <= 1'b0;
                        pj <= 3'd0;
                        cn <= 9'd0;
                        state <= S_ZU;
                    end
                end
                S_ZU: begin
                    top_addr <= pbase({2'd0, pj}) + {4'd0, cn};
                    top_wen <= 1'b1;
                    top_wdata <= zu_mod;
                    if (zu_bad)
                        fail <= 1'b1;
                    if (cn == 9'd255) begin
                        cn <= 9'd0;
                        if (pj == 3'd6) begin
                            if (fail || zu_bad) begin
                                state <= S_DONE;
                            end else begin
                                pj <= 3'd0;
                                ntt_base <= pbase(5'd0);
                                ntt_inverse <= 1'b0;
                                ret_state <= S_ZNTT_N;
                                state <= S_NTT_L;
                            end
                        end else begin
                            pj <= pj + 3'd1;
                        end
                    end else begin
                        cn <= cn + 9'd1;
                    end
                end
                S_NTT_L: begin
                    own_ntt <= 1'b1;
                    ntt_start <= 1'b1;
                    state <= S_NTT_W;
                end
                S_NTT_W: begin
                    if (ntt_done) begin
                        own_ntt <= 1'b0;
                        state <= ret_state;
                    end
                end
                S_ZNTT_N: begin
                    if (pj == 3'd6) begin
                        state <= S_HP_INIT;
                    end else begin
                        pj <= pj + 3'd1;
                        ntt_base <= pbase({2'd0, pj} + 5'd1);
                        ntt_inverse <= 1'b0;
                        ret_state <= S_ZNTT_N;
                        state <= S_NTT_L;
                    end
                end
                S_HP_INIT: begin
                    for (hi2 = 0; hi2 < 8; hi2 = hi2 + 1)
                        hint_bits[hi2] <= 256'd0;
                    pi <= 4'd0;
                    hp_off_prev <= 7'd0;
                    state <= S_HP_OFF;
                end
                S_HP_OFF: begin
                    hp_off_cur <= sig_buf[16'd4619 + {9'd0, pi[2:0]}];
                    if ((sig_buf[16'd4619 + {9'd0, pi[2:0]}] < {1'b0, hp_off_prev}) ||
                        (sig_buf[16'd4619 + {9'd0, pi[2:0]}] > 8'd75))
                        fail <= 1'b1;
                    hp_pos <= hp_off_prev;
                    hp_first <= 1'b1;
                    state <= S_HP_IDX;
                end
                S_HP_IDX: begin
                    if (hp_pos < hp_off_cur) begin
                        if (!hp_first && (sig_buf[16'd4544 + {9'd0, hp_pos}] <= hp_prev_b))
                            fail <= 1'b1;
                        hint_bits[pi[2:0]][sig_buf[16'd4544 + {9'd0, hp_pos}]] <= 1'b1;
                        hp_prev_b <= sig_buf[16'd4544 + {9'd0, hp_pos}];
                        hp_first <= 1'b0;
                        hp_pos <= hp_pos + 7'd1;
                    end else begin
                        hp_off_prev <= hp_off_cur;
                        if (pi == 4'd7) begin
                            hp_pos <= hp_off_cur;
                            state <= S_HP_TAIL;
                        end else begin
                            pi <= pi + 4'd1;
                            state <= S_HP_OFF;
                        end
                    end
                end
                S_HP_TAIL: begin
                    if (hp_pos < 7'd75) begin
                        if (sig_buf[16'd4544 + {9'd0, hp_pos}] != 8'd0)
                            fail <= 1'b1;
                        hp_pos <= hp_pos + 7'd1;
                    end else begin
                        if (fail) begin
                            state <= S_DONE;
                        end else begin
                            pi <= 4'd0;
                            cn <= 9'd0;
                            state <= S_TU;
                        end
                    end
                end
                S_TU: begin
                    top_addr <= pbase(5'd8 + {1'b0, pi[2:0]}) + {4'd0, cn};
                    top_wen <= 1'b1;
                    top_wdata <= {tu_val, 13'd0};
                    if (cn == 9'd255) begin
                        cn <= 9'd0;
                        if (pi == 4'd7) begin
                            pi <= 4'd0;
                            ntt_base <= pbase(5'd8);
                            ntt_inverse <= 1'b0;
                            ret_state <= S_TNTT_N;
                            state <= S_NTT_L;
                        end else begin
                            pi <= pi + 4'd1;
                        end
                    end else begin
                        cn <= cn + 9'd1;
                    end
                end
                S_TNTT_N: begin
                    if (pi == 4'd7) begin
                        job <= JOB_TR;
                        sp_mode <= 2'd1;
                        feed_total <= 16'd2592;
                        out_total <= 16'd64;
                        chain <= 1'b0;
                        ret_state <= S_MU_SET;
                        state <= S_F_START;
                    end else begin
                        pi <= pi + 4'd1;
                        ntt_base <= pbase(5'd9 + {2'd0, pi[2:0]});
                        ntt_inverse <= 1'b0;
                        ret_state <= S_TNTT_N;
                        state <= S_NTT_L;
                    end
                end
                S_MU_SET: begin
                    job <= JOB_MU;
                    sp_mode <= 2'd1;
                    feed_total <= 16'd66 + {8'd0, ctx_len} + {7'd0, msg_len};
                    out_total <= 16'd64;
                    chain <= 1'b0;
                    ret_state <= S_SB_SET;
                    state <= S_F_START;
                end
                S_SB_SET: begin
                    job <= JOB_CT;
                    sp_mode <= 2'd1;
                    feed_total <= 16'd64;
                    chain <= 1'b1;
                    ret_state <= S_SB_PAD;
                    state <= S_F_START;
                end
                S_F_START: begin
                    sp_start <= 1'b1;
                    feed_idx <= 16'd0;
                    out_idx <= 16'd0;
                    state <= S_F_FEED;
                end
                S_F_FEED: begin
                    if (sp_in_valid && sp_in_ready) begin
                        if (feed_idx == feed_total - 16'd1) begin
                            sp_in_valid <= 1'b0;
                            if (chain) begin
                                state <= ret_state;
                            end else begin
                                state <= S_F_PAD;
                            end
                        end else begin
                            feed_idx <= feed_idx + 16'd1;
                            sp_in_valid <= 1'b1;
                            sp_in_byte <= feed_at(feed_idx + 16'd1);
                        end
                    end else begin
                        sp_in_valid <= (feed_idx < feed_total);
                        sp_in_byte <= feed_at(feed_idx);
                    end
                end
                S_F_PAD: begin
                    sp_in_valid <= 1'b0;
                    sp_absorb_done <= 1'b1;
                    if (sp_in_ready)
                        state <= S_F_SQZ;
                end
                S_F_SQZ: begin
                    sp_out_ready <= 1'b1;
                    if (sp_out_valid && sp_out_ready) begin
                        if (job == JOB_TR)
                            tr_buf[out_idx[5:0]] <= sp_out_byte;
                        else if (job == JOB_MU)
                            mu_buf[out_idx[5:0]] <= sp_out_byte;
                        else if (job == JOB_FINAL) begin
                            if (sp_out_byte != sig_buf[out_idx[11:0]])
                                cmp_fail <= 1'b1;
                        end
                        out_idx <= out_idx + 16'd1;
                        if (out_idx == out_total - 16'd1) begin
                            sp_out_ready <= 1'b0;
                            sp_finish <= 1'b1;
                            state <= ret_state;
                        end
                    end
                end
                S_SB_PAD: begin
                    sp_absorb_done <= 1'b1;
                    sign_cnt <= 4'd0;
                    sb_i <= 9'd196;
                    sb_bits <= 6'd0;
                    if (sp_in_ready)
                        state <= S_SB_SIGN;
                end
                S_SB_SIGN: begin
                    sp_out_ready <= 1'b1;
                    if (sp_out_valid && sp_out_ready) begin
                        signs_reg[8*sign_cnt +: 8] <= sp_out_byte;
                        sign_cnt <= sign_cnt + 4'd1;
                        if (sign_cnt == 4'd7) begin
                            sp_out_ready <= 1'b0;
                            cn <= 9'd0;
                            state <= S_SB_ZERO;
                        end
                    end
                end
                S_SB_ZERO: begin
                    sp_out_ready <= 1'b0;
                    cpoly[cn] <= 23'd0;
                    if (cn == 9'd255) begin
                        cn <= 9'd0;
                        state <= S_SB_DRAW;
                    end else begin
                        cn <= cn + 9'd1;
                    end
                end
                S_SB_DRAW: begin
                    sp_out_ready <= 1'b1;
                    if (sp_out_valid && sp_out_ready) begin
                        if (sp_out_byte <= sb_i[7:0]) begin
                            cpoly[sb_i] <= cpoly[sp_out_byte];
                            cpoly[sp_out_byte] <= signs_reg[sb_bits] ? 23'd8380416 : 23'd1;
                            sb_bits <= sb_bits + 6'd1;
                            if (sb_i == 9'd255) begin
                                sp_out_ready <= 1'b0;
                                sp_finish <= 1'b1;
                                cn <= 9'd0;
                                state <= S_C2RAM;
                            end else begin
                                sb_i <= sb_i + 9'd1;
                            end
                        end
                    end
                end
                S_C2RAM: begin
                    top_addr <= pbase(5'd24) + {4'd0, cn};
                    top_wen <= 1'b1;
                    top_wdata <= cpoly[cn];
                    if (cn == 9'd255) begin
                        cn <= 9'd0;
                        ntt_base <= pbase(5'd24);
                        ntt_inverse <= 1'b0;
                        pi <= 4'd0;
                        ret_state <= S_WZ;
                        state <= S_NTT_L;
                    end else begin
                        cn <= cn + 9'd1;
                    end
                end
                S_WZ: begin
                    top_addr <= pbase(5'd16 + {1'b0, pi[2:0]}) + {4'd0, cn};
                    top_wen <= 1'b1;
                    top_wdata <= 23'd0;
                    if (cn == 9'd255) begin
                        cn <= 9'd0;
                        pj <= 3'd0;
                        job <= JOB_RHOIJ;
                        sp_mode <= 2'd0;
                        feed_total <= 16'd34;
                        chain <= 1'b1;
                        ret_state <= S_SA_PAD;
                        state <= S_F_START;
                    end else begin
                        cn <= cn + 9'd1;
                    end
                end
                S_SA_PAD: begin
                    sp_absorb_done <= 1'b1;
                    sa_g <= 2'd0;
                    sa_cnt <= 9'd0;
                    if (sp_in_ready)
                        state <= S_SA_PARSE;
                end
                S_SA_PARSE: begin
                    sp_out_ready <= 1'b1;
                    if (sp_out_valid && sp_out_ready) begin
                        if (sa_g == 2'd2) begin
                            if (sa_cand < 23'd8380417) begin
                                sa_cand_r <= sa_cand;
                                sp_out_ready <= 1'b0;
                                state <= S_SA_WR;
                            end else begin
                                sa_g <= 2'd0;
                            end
                        end else begin
                            sa_grp[8*sa_g +: 8] <= sp_out_byte;
                            sa_g <= sa_g + 2'd1;
                        end
                    end
                end
                S_SA_WR: begin
                    top_addr <= pbase(5'd25) + {4'd0, sa_cnt};
                    top_wen <= 1'b1;
                    top_wdata <= sa_cand_r;
                    sa_g <= 2'd0;
                    if (sa_cnt == 9'd255) begin
                        sp_finish <= 1'b1;
                        pw_mode <= 1'b0;
                        cn <= 9'd0;
                        after_pw <= S_MAC_N;
                        state <= S_PW_A;
                    end else begin
                        sa_cnt <= sa_cnt + 9'd1;
                        state <= S_SA_PARSE;
                    end
                end
                S_PW_A: begin
                    top_addr <= pw_asrc + {4'd0, cn};
                    state <= S_PW_W1;
                end
                S_PW_W1: begin
                    top_addr <= pw_bsrc + {4'd0, cn};
                    state <= S_PW_B;
                end
                S_PW_B: begin
                    top_addr <= pbase(5'd16 + {1'b0, pi[2:0]}) + {4'd0, cn};
                    aval <= ram_rdata;
                    state <= S_PW_W2;
                end
                S_PW_W2: begin
                    bval <= ram_rdata;
                    state <= S_PW_D;
                end
                S_PW_D: begin
                    top_addr <= pbase(5'd16 + {1'b0, pi[2:0]}) + {4'd0, cn};
                    top_wen <= 1'b1;
                    top_wdata <= pw_mode ? pw_sub : pw_mac;
                    if (cn == 9'd255) begin
                        cn <= 9'd0;
                        state <= after_pw;
                    end else begin
                        cn <= cn + 9'd1;
                        state <= S_PW_A;
                    end
                end
                S_MAC_N: begin
                    if (pj == 3'd6) begin
                        state <= S_SUBM_S;
                    end else begin
                        pj <= pj + 3'd1;
                        job <= JOB_RHOIJ;
                        sp_mode <= 2'd0;
                        feed_total <= 16'd34;
                        chain <= 1'b1;
                        ret_state <= S_SA_PAD;
                        state <= S_F_START;
                    end
                end
                S_SUBM_S: begin
                    pw_mode <= 1'b1;
                    cn <= 9'd0;
                    after_pw <= S_INTT_N;
                    ntt_base <= pbase(5'd16 + {1'b0, pi[2:0]});
                    ntt_inverse <= 1'b1;
                    ret_state <= S_INTT_N;
                    state <= S_PW_A;
                end
                S_INTT_N: begin
                    if (pw_mode) begin
                        pw_mode <= 1'b0;
                        state <= S_NTT_L;
                    end else if (pi == 4'd7) begin
                        state <= S_FIN_SET;
                    end else begin
                        pi <= pi + 4'd1;
                        cn <= 9'd0;
                        state <= S_WZ;
                    end
                end
                S_FIN_SET: begin
                    job <= JOB_MU64;
                    sp_mode <= 2'd1;
                    feed_total <= 16'd64;
                    chain <= 1'b1;
                    fw_fp <= 10'd0;
                    ret_state <= S_FW_RA;
                    state <= S_F_START;
                end
                S_FW_RA: begin
                    top_addr <= pbase(5'd16 + {2'd0, fw_fp[9:7]}) + {1'b0, fw_fp[6:0], 1'b0};
                    state <= S_FW_RW;
                end
                S_FW_RW: begin
                    top_addr <= pbase(5'd16 + {2'd0, fw_fp[9:7]}) + {1'b0, fw_fp[6:0], 1'b1};
                    state <= S_FW_RB;
                end
                S_FW_RB: begin
                    top_addr <= pbase(5'd16 + {2'd0, fw_fp[9:7]}) + {1'b0, fw_fp[6:0], 1'b1};
                    fw_w1a <= use_hint(ram_rdata, hint_bits[fw_fp[9:7]][{fw_fp[6:0], 1'b0}]);
                    state <= S_FW_PRES;
                end
                S_FW_PRES: begin
                    sp_in_valid <= 1'b1;
                    sp_in_byte <= {use_hint(ram_rdata, hint_bits[fw_fp[9:7]][{fw_fp[6:0], 1'b1}]), fw_w1a};
                    if (sp_in_valid && sp_in_ready) begin
                        sp_in_valid <= 1'b0;
                        if (fw_fp == 10'd1023) begin
                            state <= S_FW_PAD;
                        end else begin
                            fw_fp <= fw_fp + 10'd1;
                            state <= S_FW_RA;
                        end
                    end
                end
                S_FW_PAD: begin
                    sp_absorb_done <= 1'b1;
                    job <= JOB_FINAL;
                    out_idx <= 16'd0;
                    out_total <= 16'd64;
                    ret_state <= S_DONE;
                    if (sp_in_ready)
                        state <= S_F_SQZ;
                end
                S_DONE: begin
                    busy <= 1'b0;
                    done <= 1'b1;
                    valid <= !fail && !cmp_fail;
                    state <= S_IDLE;
                end
                default: state <= S_IDLE;
            endcase
        end
    end
endmodule
