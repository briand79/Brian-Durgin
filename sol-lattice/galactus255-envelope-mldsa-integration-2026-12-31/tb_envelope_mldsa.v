// tb_envelope_mldsa: integrated-path bench for sol_lattice_envelope_mldsa (WS1).
// Design by Brian Joseph Durgin. Code by Muse.
// One run = one ML-DSA-87 case (plusargs PK, SIG, MSG, CTX memh names, MLEN,
// CLEN, EXPECT, CASE — same convention as the C1 tb_verify bench).
// Per run, five checks:
//   1. an otherwise-valid envelope presented with NO verification at all is
//      refused V_AUTH (the real path has no external auth input any more);
//   2. the verify core's verdict for this case equals EXPECT;
//   3. after that verification, the same envelope is ACCEPTed + delivered if
//      EXPECT=1, or refused V_AUTH if EXPECT=0;
//   4. a second envelope with no new verification is refused V_AUTH
//      (the held verdict is one-shot: consumed by the first envelope);
//   5. the test override still works both ways (accept with override 1,
//      refuse with override 0) so the envelope regression can run through
//      this wrapper without a full verification per packet.
// Prints "TB_ENV_MLDSA PASS case=..." only if all five checks pass.
`timescale 1ns/1ps
module tb_envelope_mldsa;
    reg clk = 0;
    reg rst = 1;
    always #5 clk = ~clk;

    // envelope stream / config
    reg        rx_valid = 0;
    reg [7:0]  rx_data = 0;
    reg        rx_last = 0;
    reg [7:0]  my_addr = 8'd250;
    reg [31:0] now_s = 32'd100000;
    reg        require_aead = 1;
    reg        all_stop = 0;
    reg        hb_tick = 0, hb_proof = 0, reenroll = 0;
    reg [7:0]  hb_peer = 8'd1;
    // verify core host interface
    reg        v_load_clear = 0, v_load_valid = 0, v_start = 0;
    reg [1:0]  v_load_sel = 0;
    reg [7:0]  v_load_byte = 0;
    reg [8:0]  v_msg_len = 0;
    reg [7:0]  v_ctx_len = 0;
    // override
    reg        auth_override_en = 0, auth_override_val = 0;
    // outputs
    wire        verdict_valid, deliver, allstop_req, route_withdrawn, withdraw_event;
    wire [7:0]  verdict_code, verdict_src, verdict_dst, verdict_effects, hb_missed;
    wire [31:0] verdict_seq, accept_count, refuse_count;
    wire        v_busy, v_done, v_valid, auth_ready, auth_from_core;

    sol_lattice_envelope_mldsa dut (
        .clk(clk), .rst(rst),
        .rx_valid(rx_valid), .rx_data(rx_data), .rx_last(rx_last),
        .my_addr(my_addr), .now_s(now_s), .require_aead(require_aead),
        .all_stop(all_stop), .hb_tick(hb_tick), .hb_proof(hb_proof),
        .hb_peer(hb_peer), .reenroll(reenroll),
        .v_load_clear(v_load_clear), .v_load_valid(v_load_valid),
        .v_load_sel(v_load_sel), .v_load_byte(v_load_byte),
        .v_msg_len(v_msg_len), .v_ctx_len(v_ctx_len), .v_start(v_start),
        .auth_override_en(auth_override_en), .auth_override_val(auth_override_val),
        .verdict_valid(verdict_valid), .verdict_code(verdict_code),
        .verdict_src(verdict_src), .verdict_dst(verdict_dst),
        .verdict_seq(verdict_seq), .verdict_effects(verdict_effects),
        .deliver(deliver), .allstop_req(allstop_req),
        .accept_count(accept_count), .refuse_count(refuse_count),
        .hb_missed(hb_missed), .route_withdrawn(route_withdrawn),
        .withdraw_event(withdraw_event),
        .v_busy(v_busy), .v_done(v_done), .v_valid(v_valid),
        .auth_ready(auth_ready), .auth_from_core(auth_from_core)
    );

    integer fails = 0;
    task check;
        input cond;
        input [8*80-1:0] name;
        begin
            if (cond === 1'b1) $display("PASS %0s", name);
            else begin fails = fails + 1; $display("FAIL %0s", name); end
        end
    endtask

    // ---- capture envelope verdicts -------------------------------------------
    reg [7:0] last_code; reg last_deliver;
    always @(posedge clk) begin
        if (verdict_valid) begin last_code <= verdict_code; last_deliver <= deliver; end
    end

    // ---- G255 envelope builder (same framing as env_pkt.vh) -------------------
    reg [7:0] pkt [0:63];
    integer pkt_len;
    task build_good;
        input [31:0] seq;
        input [31:0] nonce;
        integer j;
        reg [31:0] plen;
        begin
            pkt_len = 37; // 29-byte header+body + 8 payload bytes
            plen = pkt_len - 12;
            pkt[0]=8'h47; pkt[1]=8'h32; pkt[2]=8'h35; pkt[3]=8'h35; // "G255"
            pkt[4]=8'd1;  pkt[5]=8'h01;                              // version, flags=AEAD
            pkt[6]=0; pkt[7]=0;                                      // reserved
            pkt[8]=plen[31:24]; pkt[9]=plen[23:16]; pkt[10]=plen[15:8]; pkt[11]=plen[7:0];
            pkt[12]=8'd20; pkt[13]=8'd250;                           // src, dst
            pkt[14]=seq[31:24]; pkt[15]=seq[23:16]; pkt[16]=seq[15:8]; pkt[17]=seq[7:0];
            pkt[18]=nonce[31:24]; pkt[19]=nonce[23:16]; pkt[20]=nonce[15:8]; pkt[21]=nonce[7:0];
            pkt[22]=0; pkt[23]=8'd30;                                // ttl 30 s
            pkt[24]=now_s[31:24]; pkt[25]=now_s[23:16]; pkt[26]=now_s[15:8]; pkt[27]=now_s[7:0];
            pkt[28]=8'h80;                                           // declared effects (DECL)
            for (j=0;j<8;j=j+1) pkt[29+j] = j[7:0] ^ 8'h5A;
        end
    endtask

    task send_pkt;
        integer j;
        begin
            last_code = 8'hEE; last_deliver = 0;
            for (j=0;j<pkt_len;j=j+1) begin
                @(negedge clk); rx_valid=1; rx_data=pkt[j]; rx_last=(j==pkt_len-1);
            end
            @(negedge clk); rx_valid=0; rx_last=0;
            repeat (4) @(negedge clk);
        end
    endtask

    // ---- verify core loading ---------------------------------------------------
    reg [7:0] pk_data [0:2591];
    reg [7:0] sig_data [0:4626];
    reg [7:0] msg_data [0:255];
    reg [7:0] ctx_data [0:254];
    task send_vbyte;
        input [1:0] sel;
        input [7:0] b;
        begin
            @(negedge clk); v_load_sel = sel; v_load_byte = b; v_load_valid = 1;
            @(negedge clk); v_load_valid = 0;
        end
    endtask

    reg [8*256:1] pk_name, sig_name, msg_name, ctx_name, case_name;
    integer mlen, clen, expect, i;
    initial begin
        if (!$value$plusargs("PK=%s", pk_name)) pk_name = "pk.memh";
        if (!$value$plusargs("SIG=%s", sig_name)) sig_name = "sig.memh";
        if (!$value$plusargs("MSG=%s", msg_name)) msg_name = "msg.memh";
        if (!$value$plusargs("CTX=%s", ctx_name)) ctx_name = "ctx.memh";
        if (!$value$plusargs("CASE=%s", case_name)) case_name = "case";
        if (!$value$plusargs("MLEN=%d", mlen)) mlen = 0;
        if (!$value$plusargs("CLEN=%d", clen)) clen = 0;
        if (!$value$plusargs("EXPECT=%d", expect)) expect = 1;
        $readmemh(pk_name, pk_data);
        $readmemh(sig_name, sig_data);
        $readmemh(msg_name, msg_data);
        $readmemh(ctx_name, ctx_data);
        repeat (4) @(posedge clk);
        @(negedge clk); rst = 0;
        repeat (2) @(negedge clk);

        // check 1: no verification performed -> V_AUTH
        build_good(32'd1, 32'hA0000001); send_pkt;
        check(last_code == 8'h17 && !last_deliver,
              "no verification at all: envelope refused V_AUTH on the real path");

        // run the ML-DSA-87 verification for this case
        @(negedge clk); v_load_clear = 1;
        @(negedge clk); v_load_clear = 0;
        for (i = 0; i < 2592; i = i + 1) send_vbyte(2'd0, pk_data[i]);
        for (i = 0; i < 4627; i = i + 1) send_vbyte(2'd1, sig_data[i]);
        for (i = 0; i < mlen; i = i + 1) send_vbyte(2'd2, msg_data[i]);
        for (i = 0; i < clen; i = i + 1) send_vbyte(2'd3, ctx_data[i]);
        @(negedge clk); v_msg_len = mlen[8:0]; v_ctx_len = clen[7:0]; v_start = 1;
        @(negedge clk); v_start = 0;
        while (!v_done) @(negedge clk);
        @(negedge clk);

        // check 2: core verdict captured into the hold register
        check(auth_ready === 1'b1 && auth_from_core === expect[0],
              "verify core verdict captured by the integration hold register");

        // check 3: envelope outcome follows the core verdict
        build_good(32'd2, 32'hA0000002); send_pkt;
        if (expect) check(last_code == 8'h00 && last_deliver,
                          "genuine signature verified by core: envelope ACCEPT + deliver");
        else        check(last_code == 8'h17 && !last_deliver,
                          "signature rejected by core: envelope refused V_AUTH");

        // check 4: verdict is one-shot
        build_good(32'd3, 32'hA0000003); send_pkt;
        check(last_code == 8'h17 && !last_deliver,
              "second envelope without a new verification: refused V_AUTH (one-shot)");

        // check 5: test override, both directions
        auth_override_en = 1; auth_override_val = 1;
        build_good(32'd4, 32'hA0000004); send_pkt;
        check(last_code == 8'h00 && last_deliver,
              "test override = 1: envelope ACCEPT + deliver (regression path)");
        auth_override_val = 0;
        build_good(32'd5, 32'hA0000005); send_pkt;
        check(last_code == 8'h17 && !last_deliver,
              "test override = 0: envelope refused V_AUTH");
        auth_override_en = 0;

        if (fails == 0) $display("TB_ENV_MLDSA PASS case=%0s expect=%0d", case_name, expect);
        else            $display("TB_ENV_MLDSA FAIL case=%0s fails=%0d", case_name, fails);
        $finish;
    end

    initial begin
        #20000000000;
        $display("TB_ENV_MLDSA TIMEOUT case=%0s", case_name);
        $finish;
    end
endmodule
