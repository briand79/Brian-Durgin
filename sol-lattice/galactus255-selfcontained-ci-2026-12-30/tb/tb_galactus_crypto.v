`timescale 1ns/1ps
// Operator chip / key store / quorum bench for galactus_crypto (test keys from
// scripts/gen_operator_vectors.py). Every signature check runs the real HSS/LMS RTL verifier.
module tb_galactus_crypto;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
`include "g255_test_params.vh"
`include "g255_anchor_pk.vh"
    reg h_cmd_we = 0, h_addr_we = 0, h_data_we = 0, h_data_re = 0; reg [3:0] h_cmd = 0; reg [12:0] h_addr = 0;
    reg [7:0] h_wdata = 0; wire [7:0] h_rdata; wire [12:0] h_addr_q; wire h_refused;
    reg [31:0] p_op_cmd = 1; reg [12:0] p_sig_len = 0, p_off = 0, p_len = 0, p_msg_off = 0, p_msg_len = 0;
    reg [3:0] p_member = 0; reg [1:0] p_purpose = 0; reg [7:0] p_task = 0, p_eff = 0;
    reg tok_present = 1, glitch = 0, zreq = 0, consume = 0;
    wire tok_sclk, tok_mosi, tok_cs_n;
    wire busy, sealed, locked, zv, zd, kv, ap, ro, evv; wire [3:0] result, lerr; wire [2:0] attempts;
    wire [255:0] akey, chal, act, dig; wire [31:0] acmd, rno, actr, evd; wire [10:0] votes; wire [1:0] rp; wire [7:0] rt, re, evc;
    wire [15:0] aok, afail, vok, vbad;
`include "token_model.vh"
    galactus_crypto #(.ANCHOR_PK(G255_ANCHOR_PK)) dut(.clk(clk),.rst(rst),.h_cmd_we(h_cmd_we),.h_cmd(h_cmd),.h_addr_we(h_addr_we),
        .h_addr(h_addr),.h_data_we(h_data_we),.h_wdata(h_wdata),.h_data_re(h_data_re),.h_rdata(h_rdata),.h_addr_q(h_addr_q),
        .h_refused(h_refused),.p_op_cmd(p_op_cmd),.p_sig_len(p_sig_len),.p_member(p_member),.p_purpose(p_purpose),
        .p_task(p_task),.p_eff(p_eff),.p_off(p_off),.p_len(p_len),.p_msg_off(p_msg_off),.p_msg_len(p_msg_len),
        .entropy_in(TB_ENTROPY),.spi_sclk(tok_sclk),.spi_mosi(tok_mosi),.spi_cs_n(tok_cs_n),.spi_miso(tok_miso),
        .tok_present(tok_present),.glitch_abort(glitch),.zeroize_req(zreq),.round_consume(consume),.busy(busy),
        .result(result),.lms_err(lerr),.sealed(sealed),.locked(locked),.attempts(attempts),.zero_verified(zv),
        .zero_done(zd),.aead_key(akey),.key_valid(kv),.auth_pulse(ap),.auth_cmd(acmd),.votes(votes),.round_open(ro),
        .round_purpose(rp),.round_task(rt),.round_eff(re),.round_no(rno),.challenge(chal),.action_id(act),.digest(dig),
        .auth_ctr(actr),.auth_ok_cnt(aok),.auth_fail_cnt(afail),.vote_ok_cnt(vok),.vote_bad_cnt(vbad),
        .ev_valid(evv),.ev_code(evc),.ev_data(evd));
    integer pass = 0, fail = 0, i, cyc, n_ap;
    reg [7:0] img [0:8191]; reg [7:0] rb; reg ok_all;
    always @(posedge clk) if (ap) n_ap = n_ap + 1;
    task chk(input c, input [8*100-1:0] name);
    begin if (c === 1'b1) begin pass = pass + 1; $display("PASS %0s", name); end
          else begin fail = fail + 1; $display("FAIL %0s (result=%0d attempts=%0d lms_err=%0d)", name, result, attempts, lerr); end end
    endtask
    task setaddr(input [12:0] a); begin @(negedge clk); h_addr = a; h_addr_we = 1; @(negedge clk); h_addr_we = 0; end endtask
    task wbyte(input [7:0] b); begin h_wdata = b; h_data_we = 1; @(negedge clk); h_data_we = 0; end endtask
    task rbyte(output [7:0] b); begin @(negedge clk); @(negedge clk); b = h_rdata; h_data_re = 1; @(negedge clk); h_data_re = 0; end endtask
    task load_file(input [8*48-1:0] fn, input [12:0] base, input integer n);
    begin $readmemh(fn, img, 0, n-1); setaddr(base); for (i = 0; i < n; i = i + 1) wbyte(img[i]); end endtask
    task load_tok_to_ram; begin setaddr(13'h800); for (i = 0; i < tok_len; i = i + 1) wbyte(tok_sig[i]); end endtask
    task cmd(input [3:0] c);
    begin @(negedge clk); h_cmd = c; h_cmd_we = 1; @(negedge clk); h_cmd_we = 0;
          cyc = 0; while (busy && cyc < 3000000) begin @(negedge clk); cyc = cyc + 1; end end
    endtask
    task opauth(input [8*24-1:0] kind, input integer sess, input [31:0] c);
    begin tok_load(kind, sess, c); p_op_cmd = c; p_sig_len = OPSIG_LEN; cmd(4'd2); end
    endtask
    task vote(input integer r, input integer p, input integer m, input integer as_member);
        reg [8*48-1:0] fn;
    begin
        $sformat(fn, "tb/vec/op/vote_r%0d_p%0d_m%0d.hex", r, p, m); load_file(fn, 13'h800, VSIG_LEN);
        p_member = as_member; p_sig_len = VSIG_LEN; cmd(4'd4);
    end
    endtask
    task round(input integer p);
    begin p_purpose = p; p_task = (p == 1) ? 8'h10 : 8'h00; p_eff = (p == 1) ? 8'hA0 : 8'h00; cmd(4'd3); end
    endtask
    initial begin
        n_ap = 0; repeat (4) @(negedge clk); rst = 0; repeat (2) @(negedge clk);
        // ---- key store, seal ----
        load_file("tb/vec/op/keystore_tampered.hex", 13'h000, 864);
        setaddr(13'h010); rbyte(rb); chk(rb == 8'h00 && h_refused, "secret key region not host-readable (reads 0, refusal flagged)");
        load_file("tb/vec/op/prov_sig.hex", 13'h800, PROV_LEN); p_sig_len = PROV_LEN;
        cmd(4'd1); chk(result == 4'd5 && !sealed && !kv, "SEAL refuses a tampered key store (anchor signature fails)");
        p_op_cmd = 1; cmd(4'd2); chk(result == 4'd1 && attempts == 0, "OP_AUTH refused while unsealed");
        load_file("tb/vec/op/keystore.hex", 13'h000, 864);
        load_file("tb/vec/op/prov_sig.hex", 13'h800, PROV_LEN); p_sig_len = PROV_LEN;
        cmd(4'd1); chk(result == 4'd0 && sealed && kv && akey == TB_AEAD_KEY, "SEAL verifies anchor HSS/LMS (H5/W8) signature, loads AEAD key");
        $display("  SEAL latency %0d cycles", cyc);
        setaddr(13'h060); wbyte(8'hEE); setaddr(13'h060); rbyte(rb);
        chk(rb == 8'h00 && h_refused, "sealed key store: host write refused, operator pk intact");
        // ---- operator authentication ----
        tok_present = 0; p_op_cmd = 1; cmd(4'd2); chk(result == 4'd2 && attempts == 0, "no operator token -> refused, no attempt consumed");
        tok_present = 1;
        n_ap = 0; opauth("op", 1, 32'h1);
        chk(result == 4'd0 && n_ap == 1 && acmd == 32'h1 && attempts == 0 && tok_sess == 1, "valid token: PIN + HSS/LMS challenge signature -> authenticated");
        chk(chal == TB_CHAL_1 && {tok_req[5], tok_req[6], tok_req[7], tok_req[8]} == TB_CHAL_1[255:224] &&
            tok_req[0] == 8'hA5 && tok_req[4] == 8'h01, "challenge = SHA-256(domain||boot nonce||ctr) sent over SPI");
        $display("  OP_AUTH latency %0d cycles", cyc);
        tok_pin = 64'h3030303030303030; n_ap = 0; opauth("op", 2, 32'h1); tok_pin = TB_PIN;
        chk(result == 4'd4 && n_ap == 0 && attempts == 1, "wrong PIN -> refused, attempt counted");
        opauth("op", 3, 32'h1); chk(result == 4'd0 && attempts == 0, "valid auth resets attempt counter");
        n_ap = 0; opauth("rogue", 4, 32'h1); chk(result == 4'd5 && n_ap == 0, "forged signature (unknown key) -> refused");
        tok_load("op", 5, 32'h1); tok_sig[100] = tok_sig[100] ^ 8'h04; p_op_cmd = 1; p_sig_len = OPSIG_LEN; cmd(4'd2);
        chk(result == 4'd5, "modified signature (1 bit) -> refused");
        opauth("op", 5, 32'h1); chk(result == 4'd5, "replayed signature from an earlier challenge -> refused");
        tok_load("op", 7, 32'h1); p_op_cmd = 32'h2; p_sig_len = OPSIG_LEN; cmd(4'd2);
        chk(result == 4'd5, "signature for a different op_cmd -> refused");
        opauth("op", 8, 32'h1); chk(result == 4'd0 && attempts == 0, "valid auth after failures");
        tok_status = 8'h00; opauth("op", 9, 32'h1); tok_status = 8'h5A; chk(result == 4'd7, "token status error -> protocol refusal");
        tok_load("op", 10, 32'h1); p_op_cmd = 1; p_sig_len = OPSIG_LEN - 1; cmd(4'd2); chk(result == 4'd7, "signature length mismatch -> protocol refusal");
        n_ap = 0; tok_load("op", 11, 32'h1); p_op_cmd = 1; p_sig_len = OPSIG_LEN;
        fork cmd(4'd2); begin repeat (2000) @(negedge clk); glitch = 1; @(negedge clk); glitch = 0; end join
        chk(result == 4'd6 && n_ap == 0, "glitch during authentication -> aborted, no auth");
        opauth("op", 12, 32'h1); chk(result == 4'd0 && attempts == 0, "valid auth");
        // ---- PIN brute force and lockout ----
        tok_pin = 64'h3131313131313131;
        for (i = 0; i < 5; i = i + 1) opauth("op", 13 + i, 32'h1);
        chk(locked && attempts == 5, "PIN brute force: locked after 5 failures");
        tok_pin = TB_PIN; n_ap = 0; opauth("op", 18, 32'h1);
        chk(result == 4'd3 && n_ap == 0 && tok_sess == 17, "locked: correct PIN refused without a token session");
        cmd(4'd5); chk(result == 4'd11 && locked, "PIN_UNLOCK without quorum refused");
        // ---- quorum ----
        round(3); chk(result == 4'd0 && ro && rno == 1 && act == TB_ACTION_R1_P3, "ROUND_OPEN derives action_id (round 1, PIN unlock)");
        vote(1, 3, 1, 1); chk(result == 4'd0 && votes == 11'h001, "valid vote member 1");
        $display("  VOTE_VERIFY latency %0d cycles", cyc);
        vote(1, 3, 1, 1); chk(result == 4'd10 && votes == 11'h001, "duplicate voter counted once");
        vote(1, 3, 2, 3); chk(result == 4'd5 && votes == 11'h001, "member 2 signature claimed as member 3 -> refused");
        p_member = 12; cmd(4'd4); chk(result == 4'd8, "member id 12 refused");
        vote(1, 3, 2, 2); vote(1, 3, 3, 3); vote(1, 3, 4, 4); vote(1, 3, 5, 5); vote(1, 3, 6, 6);
        cmd(4'd5); chk(result == 4'd11 && locked, "6 votes: quorum not met");
        vote(1, 3, 7, 7); chk(votes == 11'h07F, "7 distinct valid voters recorded");
        cmd(4'd5); chk(result == 4'd0 && !locked && attempts == 0 && !ro, "PIN_UNLOCK with 7-of-11 quorum (3 blocs) clears lockout, round consumed");
        opauth("op", 18, 32'h1); chk(result == 4'd0, "operator authenticates after quorum unlock");
        round(1); chk(rno == 2 && act == TB_ACTION_R2_P1, "round 2 (task approval)");
        vote(1, 1, 1, 1); chk(result == 4'd5, "vote replayed from round 1 -> refused");
        vote(2, 3, 1, 1); chk(result == 4'd5, "vote for another purpose -> refused");
        vote(2, 1, 1, 1); chk(result == 4'd0 && votes == 11'h001, "fresh vote accepted");
        @(negedge clk); consume = 1; @(negedge clk); consume = 0;
        vote(2, 1, 2, 2); chk(result == 4'd9, "after round consumed: no open round");
        // ---- HASH / LMS_RAW ----
        p_off = 13'h060; p_len = 60; cmd(4'd6); chk(result == 4'd0 && dig == TB_OPK_HASH, "HASH of public operator key");
        p_off = 13'h020; p_len = 16; cmd(4'd6); chk(result == 4'd12, "HASH over secret region refused");
        // ---- zeroize ----
        @(negedge clk); zreq = 1; @(negedge clk); zreq = 0;
        cyc = 0; while (!zd && cyc < 100000) begin @(negedge clk); cyc = cyc + 1; end
        repeat (3) @(negedge clk);
        chk(zd && zv && !sealed && !kv && akey == 256'd0 && votes == 0, "zeroize: keys cleared, readback scan of 8192 bytes verified zero");
        ok_all = 1; setaddr(13'h060); for (i = 0; i < 64; i = i + 1) begin rbyte(rb); if (rb !== 8'h00) ok_all = 0; end
        setaddr(13'h800); for (i = 0; i < 64; i = i + 1) begin rbyte(rb); if (rb !== 8'h00) ok_all = 0; end
        chk(ok_all, "zeroize: host readback of key store + sig buffer is zero");
        p_op_cmd = 1; cmd(4'd2); chk(result == 4'd1, "after zeroize: OP_AUTH refused (unsealed)");
        $display("RESULT tb_galactus_crypto pass=%0d fail=%0d", pass, fail);
        $finish;
    end
endmodule
