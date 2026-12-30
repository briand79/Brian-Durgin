`timescale 1ns/1ps
module tb_p0_alignment;
`include "check.vh"
`include "g255_test_params.vh"
    reg clk = 0, rst = 1;
    always #5 clk = ~clk;

    reg e_rxv = 0, e_rxl = 0, e_auth = 0;
    reg [7:0] e_rxd = 0, myaddr = 8'd250;
    reg [31:0] now = 32'd100000;
    wire e_vv, e_deliver, e_astop;
    wire [7:0] e_code, e_src, e_dst, e_eff;
    wire [31:0] e_seq, e_acc, e_ref;
    sol_lattice_envelope u_env_direct (
        .clk(clk), .rst(rst), .rx_valid(e_rxv), .rx_data(e_rxd), .rx_last(e_rxl), .auth_ok(e_auth),
        .my_addr(myaddr), .now_s(now), .require_aead(1'b0), .all_stop(1'b0),
        .verdict_valid(e_vv), .verdict_code(e_code), .verdict_src(e_src), .verdict_dst(e_dst),
        .verdict_seq(e_seq), .verdict_effects(e_eff), .deliver(e_deliver), .allstop_req(e_astop),
        .accept_count(e_acc), .refuse_count(e_ref), .hb_tick(1'b0), .hb_proof(1'b0),
        .hb_peer(8'd1), .reenroll(1'b0), .hb_missed(), .route_withdrawn(), .withdraw_event());

    reg a_rxv = 0, a_rxl = 0;
    reg [7:0] a_rxd = 0, c_myaddr = 8'd250;
    wire a_ov, a_ol, a_oa, a_busy, a_evv;
    wire [7:0] a_od, a_evc;
    sol_lattice_aead_rx u_aead (
        .clk(clk), .rst(rst), .rx_valid(a_rxv), .rx_data(a_rxd), .rx_last(a_rxl),
        .key(TB_AEAD_KEY), .key_valid(1'b1), .nonce_reset(1'b0),
        .out_valid(a_ov), .out_data(a_od), .out_last(a_ol), .out_auth(a_oa), .rx_busy(a_busy),
        .ev_valid(a_evv), .ev_code(a_evc), .aead_ok_cnt(), .aead_fail_cnt(), .nonce_refused_cnt(), .rx_drop_cnt());
    wire c_vv, c_deliver, c_astop;
    wire [7:0] c_code, c_src, c_dst, c_eff;
    wire [31:0] c_seq, c_acc, c_ref;
    sol_lattice_envelope u_env_chain (
        .clk(clk), .rst(rst), .rx_valid(a_ov), .rx_data(a_od), .rx_last(a_ol), .auth_ok(a_oa),
        .my_addr(c_myaddr), .now_s(now), .require_aead(1'b1), .all_stop(1'b0),
        .verdict_valid(c_vv), .verdict_code(c_code), .verdict_src(c_src), .verdict_dst(c_dst),
        .verdict_seq(c_seq), .verdict_effects(c_eff), .deliver(c_deliver), .allstop_req(c_astop),
        .accept_count(c_acc), .refuse_count(c_ref), .hb_tick(1'b0), .hb_proof(1'b0),
        .hb_peer(8'd1), .reenroll(1'b0), .hb_missed(), .route_withdrawn(), .withdraw_event());

    reg [7:0] last_code, last_src, last_dst; reg last_deliver, last_astop;
    always @(posedge clk) begin
        #1;
        if (e_vv) begin last_code = e_code; last_src = e_src; last_dst = e_dst; last_deliver = e_deliver; last_astop = e_astop; end
    end
    reg [7:0] cl_code, cl_src, cl_dst; reg cl_deliver, cl_astop; integer cl_verdicts = 0, aead_events = 0; reg [7:0] last_aead_ev = 0;
    always @(posedge clk) begin
        #1;
        if (c_vv) begin cl_code = c_code; cl_src = c_src; cl_dst = c_dst; cl_deliver = c_deliver; cl_astop = c_astop; cl_verdicts = cl_verdicts + 1; end
        if (a_evv) begin aead_events = aead_events + 1; last_aead_ev = a_evc; end
    end

    reg [7:0] mem [0:2047];
    reg [8*255:0] fname;
    integer plen;

    task send_direct(input integer len, input a);
        integer j;
    begin
        last_code = 8'hEE; last_deliver = 0; last_astop = 0; last_src = 0; last_dst = 0;
        for (j = 0; j < len; j = j + 1) begin
            @(negedge clk); e_rxv = 1; e_rxd = mem[j]; e_rxl = (j == len - 1); e_auth = a;
        end
        @(negedge clk); e_rxv = 0; e_rxl = 0; e_auth = 0;
        repeat (4) @(negedge clk);
    end
    endtask

    task send_chain(input integer len);
        integer j, w, v0;
    begin
        cl_code = 8'hEE; cl_deliver = 0; cl_astop = 0; cl_src = 0; cl_dst = 0; v0 = cl_verdicts;
        for (j = 0; j < len; j = j + 1) begin
            @(negedge clk); a_rxv = 1; a_rxd = mem[j]; a_rxl = (j == len - 1);
        end
        @(negedge clk); a_rxv = 0; a_rxl = 0;
        w = 0;
        while (cl_verdicts == v0 && w < 200000) begin @(negedge clk); w = w + 1; end
        repeat (4) @(negedge clk);
    end
    endtask

    task load(input [8*64-1:0] name, input integer len);
    begin
        $sformat(fname, "tb/vec/p0/%0s.hex", name);
        $readmemh(fname, mem, 0, len - 1);
        plen = len;
    end
    endtask

    integer fd, n;
    reg [8*64-1:0] nm;
    integer lens [0:63];
    reg [8*64-1:0] names [0:63];
    integer nfiles = 0;
    initial begin
        fd = $fopen("tb/vec/p0/manifest.txt", "r");
        if (fd == 0) begin $display("FAIL cannot open manifest"); n_fail = n_fail + 1; end
        while (!$feof(fd)) begin
            n = $fscanf(fd, "%s %d\n", nm, plen);
            if (n == 2) begin names[nfiles] = nm; lens[nfiles] = plen; nfiles = nfiles + 1; end
        end
        $fclose(fd);
        repeat (3) @(negedge clk); rst = 0; repeat (2) @(negedge clk);

        load("plain_src255_dst250", len_of("plain_src255_dst250")); send_direct(plen, 1);
        check(last_code == 8'h00 && last_deliver && !last_astop && last_src == 8'hFF, "codec plaintext src=255 (Node 255 Science) -> node 250: ACCEPT + deliver, no all-stop");

        myaddr = 8'd255;
        load("plain_src20_dst255", len_of("plain_src20_dst255")); send_direct(plen, 1);
        check(last_code == 8'h00 && last_deliver && !last_astop && last_dst == 8'hFF, "codec plaintext dst=255 at Node 255 Science: ACCEPT + deliver, no all-stop");
        load("plain_src255_dst255", len_of("plain_src255_dst255")); send_direct(plen, 1);
        check(last_code == 8'h00 && last_deliver && !last_astop, "codec plaintext src=255 dst=255 at Node 255: ACCEPT + deliver");
        myaddr = 8'd250;
        load("plain_src20_dst255", len_of("plain_src20_dst255")); send_direct(plen, 1);
        check(last_code == 8'h02 && !last_deliver && !last_astop, "codec plaintext dst=255 at node 250: not for us, NOT an all-stop");

        load("plain_allstop_to250", len_of("plain_allstop_to250")); send_direct(plen, 1);
        check(last_code == 8'h01 && last_astop && !last_deliver, "codec plaintext flag bit 2 (0x04) authenticated: ALL-STOP request");
        load("plain_allstop_to250", len_of("plain_allstop_to250")); send_direct(plen, 0);
        check(last_code == 8'h17 && !last_astop, "plaintext flag bit 2 unauthenticated: refused, no all-stop");
        load("plain_flag_b3", len_of("plain_flag_b3")); send_direct(plen, 1);
        check(last_code == 8'h12, "flag bit 3 still reserved: refused");

        load("plain_src0_dst250", len_of("plain_src0_dst250")); send_direct(plen, 1);
        check(last_code == 8'h15 && !last_deliver, "plaintext src=0 (Sol 0): refused V_SRC");
        load("plain_src20_dst0", len_of("plain_src20_dst0")); send_direct(plen, 1);
        check(last_code == 8'h16 && !last_deliver, "plaintext dst=0 (Sol 0): refused V_DSTANCHOR");
        load("plain_allstop_dst0", len_of("plain_allstop_dst0")); send_direct(plen, 1);
        check(last_code == 8'h16 && !last_astop, "plaintext flag bit 2 with dst=0 (Sol 0): refused, no all-stop");

        c_myaddr = 8'd250;
        load("aead_src20_dst250", len_of("aead_src20_dst250")); send_chain(plen);
        check(cl_code == 8'h00 && cl_deliver && !cl_astop, "codec ChaCha20-Poly1305 AEAD src=20 dst=250 through aead_rx + envelope: ACCEPT + deliver");
        load("aead_src255_dst250", len_of("aead_src255_dst250")); send_chain(plen);
        check(cl_code == 8'h00 && cl_deliver && !cl_astop && cl_src == 8'hFF, "codec AEAD src=255 (Node 255 Science): ACCEPT + deliver, no all-stop");
        c_myaddr = 8'd255;
        load("aead_src20_dst255", len_of("aead_src20_dst255")); send_chain(plen);
        check(cl_code == 8'h00 && cl_deliver && !cl_astop && cl_dst == 8'hFF, "codec AEAD dst=255 at Node 255 Science: ACCEPT + deliver, no all-stop");
        c_myaddr = 8'd250;
        load("aead_allstop", len_of("aead_allstop")); send_chain(plen);
        check(cl_code == 8'h01 && cl_astop && !cl_deliver, "codec AEAD flag bit 2 (0x04): ALL-STOP request");
        load("aead_src0", len_of("aead_src0")); send_chain(plen);
        check(cl_code == 8'h15 && !cl_deliver, "codec AEAD src=0 (Sol 0): refused V_SRC");
        load("aead_dst0", len_of("aead_dst0")); send_chain(plen);
        check(cl_code == 8'h16 && !cl_deliver, "codec AEAD dst=0 (Sol 0): refused V_DSTANCHOR");
        load("aead_tampered", len_of("aead_tampered")); send_chain(plen);
        check(last_aead_ev == 8'h30 && aead_events > 0, "codec AEAD with flipped ciphertext byte: tag fail 0x30, not delivered");

        $display("RESULT tb_p0_alignment pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end

    function integer len_of(input [8*64-1:0] want);
        integer i;
    begin
        len_of = -1;
        for (i = 0; i < nfiles; i = i + 1) if (names[i] == want) len_of = lens[i];
    end
    endfunction
endmodule
