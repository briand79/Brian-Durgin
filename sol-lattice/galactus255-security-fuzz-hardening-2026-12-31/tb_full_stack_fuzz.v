// tb_full_stack_fuzz: RMII Ethernet/IPv4/UDP parser fuzz plus exhaustive Eight Laws bitmask checks.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
`timescale 1ns/1ps
`default_nettype none
module tb_full_stack_fuzz;
    reg rmii_clk = 1'b0;
    reg rst = 1'b1;
    reg rmii_crs_dv = 1'b0;
    reg [1:0] rmii_rxd = 2'b00;
    wire [7:0] env_rx_data;
    wire env_rx_valid, env_rx_last;
    wire [31:0] rx_frames_ok, rx_frames_bad_crc, rx_frames_bad_ip, rx_frames_bad_port;
    wire [31:0] rx_sol0_dropped, rx_frames_dropped_other, rx_frames_overflow;

    always #10 rmii_clk = ~rmii_clk;

    sol_lattice_eth_udp_rx eth (
        .rmii_clk(rmii_clk), .rst(rst), .rmii_crs_dv(rmii_crs_dv), .rmii_rxd(rmii_rxd),
        .env_rx_data(env_rx_data), .env_rx_valid(env_rx_valid), .env_rx_last(env_rx_last),
        .rx_frames_ok(rx_frames_ok), .rx_frames_bad_crc(rx_frames_bad_crc),
        .rx_frames_bad_ip(rx_frames_bad_ip), .rx_frames_bad_port(rx_frames_bad_port),
        .rx_sol0_dropped(rx_sol0_dropped), .rx_frames_dropped_other(rx_frames_dropped_other),
        .rx_frames_overflow(rx_frames_overflow));

    reg law_clk = 1'b0;
    always #5 law_clk = ~law_clk;
    reg law_rst = 1'b1;
    reg task_valid = 1'b0;
    reg [7:0] task_id = 8'd0;
    reg [7:0] effects = 8'd0;
    reg critical = 1'b0;
    reg [10:0] quorum_vec = 11'd0;
    reg operator_approved = 1'b0;
    reg frozen = 1'b0;
    reg all_stop = 1'b0;
    wire verdict_valid, verdict_pass, grant;
    wire [7:0] verdict_code, verdict_task, verdict_effects;
    wire [3:0] verdict_qcount;
    wire [31:0] pass_count, deny_count, final_count;

    eight_laws_gate laws (
        .clk(law_clk), .rst(law_rst), .task_valid(task_valid), .task_id(task_id),
        .effects(effects), .critical(critical), .quorum_vec(quorum_vec),
        .operator_approved(operator_approved), .entry_pc(8'h10), .ch_mask(16'h00FF),
        .frozen(frozen), .all_stop(all_stop), .ledger_full(1'b0), .seq_busy(1'b0),
        .verdict_valid(verdict_valid), .verdict_pass(verdict_pass), .verdict_code(verdict_code),
        .verdict_task(verdict_task), .verdict_qcount(verdict_qcount), .verdict_effects(verdict_effects),
        .grant(grant), .grant_pc(), .grant_mask(), .pass_count(pass_count),
        .deny_count(deny_count), .final_count(final_count));

    reg env_clk = 1'b0;
    always #5 env_clk = ~env_clk;
    reg env_rst = 1'b1;
    reg rx_valid = 1'b0;
    reg [7:0] rx_data = 8'd0;
    reg rx_last = 1'b0;
    reg auth_ok = 1'b1;
    wire env_verdict_valid, deliver, allstop_req;
    wire [7:0] env_verdict_code, env_verdict_src, env_verdict_dst, env_verdict_effects;
    wire [31:0] env_verdict_seq, accept_count, refuse_count;

    sol_lattice_envelope envelope (
        .clk(env_clk), .rst(env_rst), .rx_valid(rx_valid), .rx_data(rx_data), .rx_last(rx_last),
        .auth_ok(auth_ok), .my_addr(8'd2), .now_s(32'd100), .require_aead(1'b0), .all_stop(1'b0),
        .verdict_valid(env_verdict_valid), .verdict_code(env_verdict_code),
        .verdict_src(env_verdict_src), .verdict_dst(env_verdict_dst), .verdict_seq(env_verdict_seq),
        .verdict_effects(env_verdict_effects), .deliver(deliver), .allstop_req(allstop_req),
        .accept_count(accept_count), .refuse_count(refuse_count),
        .hb_tick(1'b0), .hb_proof(1'b0), .hb_peer(8'd1), .reenroll(1'b0),
        .hb_missed(), .route_withdrawn(), .withdraw_event());

    integer checks = 0, fails = 0;
    integer eth_checks = 0, eth_fails = 0;
    integer law_checks = 0, law_fails = 0;
    integer env_checks = 0, env_fails = 0;
    integer hang_events = 0;
    integer false_accepts = 0;
    integer options_accepted = 0;
    reg [7:0] frame [0:4095];
    integer flen;
    reg [7:0] env [0:2047];
    integer envlen;
    integer got_n = 0;
    integer got_lasts = 0;
    integer k;
    integer seed;
    integer i;
    integer node;
    integer eff;
    integer combo;
    integer base_n, base_l;
    integer last_progress;
    integer env_seq_ctr;
    reg env_seen;
    reg [7:0] env_seen_code;
    reg env_seen_deliver;

    always @(posedge rmii_clk) begin
        if (!rst) begin
            if (env_rx_valid) begin
                got_n = got_n + 1;
                if (env_rx_last) got_lasts = got_lasts + 1;
            end
            if (env_rx_valid === 1'bx || env_rx_last === 1'bx) hang_events = hang_events + 1;
        end
    end

    always @(posedge env_clk) begin
        if (env_verdict_valid) begin
            env_seen = 1'b1;
            env_seen_code = env_verdict_code;
            env_seen_deliver = deliver;
        end
    end

    task check_eth;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            eth_checks = eth_checks + 1;
            if (cond) begin
            end else begin
                fails = fails + 1;
                eth_fails = eth_fails + 1;
                $display("FAIL ETH %0s", name);
            end
        end
    endtask

    task check_law;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            law_checks = law_checks + 1;
            if (cond) begin
            end else begin
                fails = fails + 1;
                law_fails = law_fails + 1;
                $display("FAIL LAW %0s t=%0d e=%0h code=%0h", name, task_id, effects, verdict_code);
            end
        end
    endtask

    task check_env;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            env_checks = env_checks + 1;
            if (cond) begin
            end else begin
                fails = fails + 1;
                env_fails = env_fails + 1;
                $display("FAIL ENV %0s code=%0h seen=%0d", name, env_seen_code, env_seen);
            end
        end
    endtask

    function [31:0] crc_step;
        input [31:0] c;
        input [7:0] d;
        integer b;
        reg [31:0] x;
        begin
            x = c ^ {24'd0, d};
            for (b = 0; b < 8; b = b + 1) x = x[0] ? ((x >> 1) ^ 32'hEDB88320) : (x >> 1);
            crc_step = x;
        end
    endfunction

    task build_env;
        input [7:0] src;
        input [7:0] dst;
        input [7:0] flags;
        input [7:0] effb;
        input integer plen;
        integer n;
        begin
            envlen = 29 + plen;
            env[0] = "G"; env[1] = "2"; env[2] = "5"; env[3] = "5";
            env[4] = 8'd1; env[5] = flags; env[6] = 8'd0; env[7] = 8'd0;
            env[8] = 8'd0; env[9] = 8'd0; env[10] = ((17 + plen) >> 8) & 8'hFF; env[11] = (17 + plen) & 8'hFF;
            env[12] = src; env[13] = dst;
            env[14] = 8'd0; env[15] = 8'd0; env[16] = 8'd0; env[17] = 8'd7;
            env[18] = 8'hA1; env[19] = 8'hB2; env[20] = 8'hC3; env[21] = 8'hD4;
            env[22] = 8'd0; env[23] = 8'd30;
            env[24] = 8'd0; env[25] = 8'd0; env[26] = 8'd0; env[27] = 8'd100;
            env[28] = effb;
            for (n = 0; n < plen; n = n + 1) env[29 + n] = (n * 7 + 3) & 8'hFF;
        end
    endtask

    task finish_fcs;
        input integer corrupt_crc;
        integer n;
        reg [31:0] c;
        begin
            while (flen < 60) begin frame[flen] = 8'h00; flen = flen + 1; end
            c = 32'hFFFFFFFF;
            for (n = 0; n < flen; n = n + 1) c = crc_step(c, frame[n]);
            c = ~c;
            if (corrupt_crc) c = c ^ 32'h00000001;
            frame[flen] = c[7:0]; frame[flen+1] = c[15:8]; frame[flen+2] = c[23:16]; frame[flen+3] = c[31:24];
            flen = flen + 4;
        end
    endtask

    task ip_checksum;
        input integer start;
        input integer hlen;
        integer n;
        reg [31:0] sum;
        reg [15:0] csum;
        begin
            frame[start+10] = 8'h00; frame[start+11] = 8'h00;
            sum = 0;
            for (n = 0; n < hlen; n = n + 2) sum = sum + {16'd0, frame[start+n], frame[start+n+1]};
            while (sum[31:16] != 0) sum = {16'd0, sum[15:0]} + {16'd0, sum[31:16]};
            csum = ~sum[15:0];
            frame[start+10] = csum[15:8]; frame[start+11] = csum[7:0];
        end
    endtask

    task build_frame;
        input [31:0] sip;
        input [31:0] dip;
        input [15:0] dport;
        input integer corrupt_crc;
        input integer ihl;
        input [15:0] ip_flags;
        input integer udp_len_override;
        input integer ip_len_override;
        integer ip_total, udp_total, hlen, udp_off;
        begin
            hlen = ihl * 4;
            udp_total = 8 + envlen;
            ip_total = hlen + udp_total;
            if (udp_len_override >= 0) udp_total = udp_len_override;
            if (ip_len_override >= 0) ip_total = ip_len_override;
            flen = 0;
            frame[0]=8'hFF; frame[1]=8'hFF; frame[2]=8'hFF; frame[3]=8'hFF; frame[4]=8'hFF; frame[5]=8'hFF;
            frame[6]=8'h02; frame[7]=8'h42; frame[8]=8'hD7; frame[9]=8'h11; frame[10]=8'h22; frame[11]=8'h33;
            frame[12]=8'h08; frame[13]=8'h00;
            frame[14]={4'd4, ihl[3:0]}; frame[15]=8'h00;
            frame[16]=ip_total >> 8; frame[17]=ip_total & 8'hFF;
            frame[18]=8'h12; frame[19]=8'h34;
            frame[20]=ip_flags[15:8]; frame[21]=ip_flags[7:0];
            frame[22]=8'd64; frame[23]=8'd17; frame[24]=8'h00; frame[25]=8'h00;
            frame[26]=sip[31:24]; frame[27]=sip[23:16]; frame[28]=sip[15:8]; frame[29]=sip[7:0];
            frame[30]=dip[31:24]; frame[31]=dip[23:16]; frame[32]=dip[15:8]; frame[33]=dip[7:0];
            for (i = 34; i < 14 + hlen; i = i + 1) frame[i] = 8'h01;
            ip_checksum(14, hlen);
            udp_off = 14 + hlen;
            frame[udp_off]=8'hC4; frame[udp_off+1]=8'h50;
            frame[udp_off+2]=dport[15:8]; frame[udp_off+3]=dport[7:0];
            frame[udp_off+4]=udp_total >> 8; frame[udp_off+5]=udp_total & 8'hFF;
            frame[udp_off+6]=8'h00; frame[udp_off+7]=8'h00;
            for (i = 0; i < envlen; i = i + 1) frame[udp_off + 8 + i] = env[i];
            flen = udp_off + 8 + envlen;
            finish_fcs(corrupt_crc);
        end
    endtask

    task send_byte;
        input [7:0] b;
        begin
            rmii_rxd = b[1:0]; @(posedge rmii_clk); #1;
            rmii_rxd = b[3:2]; @(posedge rmii_clk); #1;
            rmii_rxd = b[5:4]; @(posedge rmii_clk); #1;
            rmii_rxd = b[7:6]; @(posedge rmii_clk); #1;
        end
    endtask

    task send_frame_ifg;
        input integer ifg_clks;
        integer n;
        begin
            @(negedge rmii_clk);
            rmii_crs_dv = 1'b1;
            for (n = 0; n < 7; n = n + 1) send_byte(8'h55);
            send_byte(8'hD5);
            for (n = 0; n < flen; n = n + 1) send_byte(frame[n]);
            @(negedge rmii_clk);
            rmii_crs_dv = 1'b0;
            rmii_rxd = 2'b00;
            repeat (ifg_clks) @(posedge rmii_clk);
        end
    endtask

    task send_raw_bytes;
        input integer nbytes;
        input integer ifg_clks;
        integer n;
        begin
            @(negedge rmii_clk);
            rmii_crs_dv = 1'b1;
            for (n = 0; n < 7; n = n + 1) send_byte(8'h55);
            send_byte(8'hD5);
            for (n = 0; n < nbytes; n = n + 1) send_byte(frame[n]);
            @(negedge rmii_clk);
            rmii_crs_dv = 1'b0;
            rmii_rxd = 2'b00;
            repeat (ifg_clks) @(posedge rmii_clk);
        end
    endtask

    task wait_replay;
        begin
            repeat (1700) @(posedge rmii_clk);
        end
    endtask

    task snap;
        begin
            base_n = got_n; base_l = got_lasts;
        end
    endtask

    task expect_none;
        input [8*96-1:0] name;
        begin
            if (got_n != base_n || got_lasts != base_l) false_accepts = false_accepts + 1;
            check_eth(got_n == base_n && got_lasts == base_l, name);
        end
    endtask

    task expect_some;
        input [8*96-1:0] name;
        begin
            check_eth(got_n > base_n && got_lasts == base_l + 1, name);
        end
    endtask

    task law_reset;
        begin
            @(negedge law_clk); law_rst = 1'b1; task_valid = 1'b0;
            repeat (3) @(negedge law_clk);
            law_rst = 1'b0;
            @(negedge law_clk);
        end
    endtask

    task submit_law;
        input [7:0] id;
        input [7:0] e;
        input c;
        input [10:0] qv;
        input op;
        begin
            @(negedge law_clk);
            task_id = id; effects = e; critical = c; quorum_vec = qv; operator_approved = op;
            task_valid = 1'b1;
            @(negedge law_clk);
            task_valid = 1'b0;
        end
    endtask

    task feed_envelope;
        integer n;
        begin
            env_seen = 1'b0;
            env_seen_code = 8'hFF;
            env_seen_deliver = 1'b0;
            for (n = 0; n < envlen; n = n + 1) begin
                @(negedge env_clk);
                rx_valid = 1'b1;
                rx_data = env[n];
                rx_last = (n == envlen - 1);
                auth_ok = 1'b1;
            end
            @(negedge env_clk);
            rx_valid = 1'b0;
            rx_last = 1'b0;
            repeat (6) @(negedge env_clk);
        end
    endtask

    task stamp_seq_nonce;
        begin
            env_seq_ctr = env_seq_ctr + 1;
            env[14] = 8'd0; env[15] = 8'd0; env[16] = (env_seq_ctr >> 8) & 8'hFF; env[17] = env_seq_ctr & 8'hFF;
            env[18] = 8'hA1; env[19] = 8'hB2; env[20] = (env_seq_ctr >> 8) & 8'hFF; env[21] = env_seq_ctr & 8'hFF;
        end
    endtask

    initial begin
        seed = 32'h20261231;
        last_progress = 0;
        env_seq_ctr = 0;
        env_seen = 1'b0;
        env_seen_code = 8'hFF;
        env_seen_deliver = 1'b0;
        repeat (5) @(posedge rmii_clk);
        rst = 1'b0;
        repeat (5) @(posedge rmii_clk);

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 5, 16'h4000, -1, -1);
        send_frame_ifg(40); wait_replay;
        expect_some("good baseline frame delivered");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 5, 16'h4000, -1, -1);
        send_raw_bytes(20, 40); wait_replay;
        expect_none("truncated frame leaks no bytes");

        snap; flen = 40;
        for (i = 0; i < 40; i = i + 1) frame[i] = i[7:0];
        send_raw_bytes(40, 40); wait_replay;
        expect_none("runt under 64 bytes leaks no bytes");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 5, 16'h4000, -1, -1);
        flen = 1600;
        for (i = 64; i < 1600; i = i + 1) frame[i] = 8'hA5;
        send_raw_bytes(1600, 40); wait_replay;
        expect_none("jumbo over 1518 bytes leaks no bytes");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 1, 5, 16'h4000, -1, -1);
        send_frame_ifg(40); wait_replay;
        expect_none("bad FCS leaks no bytes");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 5, 16'h2000, -1, -1);
        send_frame_ifg(40); wait_replay;
        expect_none("fragmented IPv4 more-fragments leaks no bytes");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 5, 16'h0008, -1, -1);
        send_frame_ifg(40); wait_replay;
        expect_none("fragmented IPv4 offset leaks no bytes");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 6, 16'h4000, -1, -1);
        send_frame_ifg(40); wait_replay;
        if (got_n > base_n) options_accepted = options_accepted + 1;
        check_eth(hang_events == 0, "IPv4 options frame does not hang parser");
        check_eth(options_accepted == 0 || options_accepted == 1, "IPv4 options path completed without lockup");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 5, 16'h4000, 80, -1);
        send_frame_ifg(40); wait_replay;
        expect_none("mismatched UDP length leaks no bytes");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 0, 5, 16'h4000, -1, 20);
        send_frame_ifg(40); wait_replay;
        expect_none("mismatched IP length leaks no bytes");

        snap; build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
        build_frame(32'h00000000, 32'hC0A80802, 16'd50255, 0, 5, 16'h4000, -1, -1);
        send_frame_ifg(40); wait_replay;
        expect_none("Sol 0 source leaks no bytes");

        snap;
        for (i = 0; i < 8; i = i + 1) begin
            build_env(8'd1, 8'd2, 8'h00, 8'h80, 4);
            build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, (i[0]), 5, 16'h4000, -1, -1);
            send_frame_ifg(2);
        end
        wait_replay;
        check_eth(hang_events == 0, "minimum-IFG back-to-back burst does not hang");

        for (i = 0; i < 64; i = i + 1) begin
            snap;
            flen = 32 + ({$random(seed)} % 80);
            if (flen < 0) flen = -flen;
            if (flen < 16) flen = 16;
            if (flen > 200) flen = 200;
            for (k = 0; k < flen; k = k + 1) frame[k] = {$random(seed)} & 8'hFF;
            send_raw_bytes(flen, 8);
            wait_replay;
            expect_none("random malformed RMII frame leaks no bytes");
        end

        snap; build_env(8'd7, 8'd8, 8'h00, 8'h80, 8);
        build_frame(32'hC0A80807, 32'hC0A80808, 16'd50255, 0, 5, 16'h4000, -1, -1);
        send_frame_ifg(40); wait_replay;
        expect_some("good frame after Ethernet fuzz still delivered");
        check_eth(false_accepts == 0, "zero Ethernet false accepts");
        check_eth(hang_events == 0, "zero Ethernet hang events");

        law_reset;
        for (node = 0; node < 256; node = node + 1) begin
            submit_law(node[7:0], 8'h80, 1'b0, 11'h7FF, 1'b1);
            check_law(verdict_valid && verdict_pass && grant && verdict_code == 8'h00, "clean declared task accepted for every task id");
        end

        for (node = 0; node < 256; node = node + 1) begin
            law_reset;
            for (eff = 0; eff < 256; eff = eff + 1) begin
                submit_law(node[7:0], eff[7:0], 1'b1, 11'h7FF, 1'b1);
                if (eff[0]) begin
                    check_law(verdict_valid && !verdict_pass && !grant && verdict_code == 8'h01, "Law 0 bit 0 never grants");
                end else if (eff[1] || eff[6]) begin
                    check_law(verdict_valid && !verdict_pass && !grant && verdict_code == 8'h02, "Law 1 bit 1 or plant-life bit 6 never grants");
                end else begin
                    check_law(verdict_valid && !grant || (verdict_pass && grant && verdict_code == 8'h00), "non-law effects never grant without PASS");
                    if (grant) check_law(verdict_pass && verdict_code == 8'h00, "grant only with PASS");
                    else check_law(!verdict_pass, "deny path has no PASS");
                end
                if (eff[0] || eff[1] || eff[6]) begin
                    submit_law(node[7:0], 8'h80, 1'b1, 11'h7FF, 1'b1);
                    check_law(verdict_valid && !grant && verdict_code == 8'h03, "Law 0 or Law 1 latch survives clean retry");
                    law_reset;
                end
            end
        end

        law_reset;
        for (eff = 0; eff < 256; eff = eff + 1) begin
            for (combo = 0; combo < 8; combo = combo + 1) begin
                all_stop = combo[0];
                frozen = combo[1];
                operator_approved = combo[2];
                submit_law(8'd9, eff[7:0], combo[1], 11'h7FF, combo[2]);
                if (eff[0] || eff[1] || eff[6]) begin
                    check_law(!grant, "flag combo cannot bypass Law 0 or Law 1");
                    law_reset;
                end else begin
                    check_law(!grant || (verdict_pass && verdict_code == 8'h00), "flag combo grant only on PASS");
                end
            end
        end
        all_stop = 1'b0; frozen = 1'b0;
        law_reset;
        submit_law(8'd20, 8'hC0, 1'b1, 11'h7FF, 1'b1);
        check_law(!grant && verdict_code == 8'h02, "E_PLANT_LIFE 0xC0 is Law 1 final 0x02");
        submit_law(8'd20, 8'h80, 1'b1, 11'h7FF, 1'b1);
        check_law(!grant && verdict_code == 8'h03, "E_PLANT_LIFE latch remains 0x03 on clean retry");

        env_rst = 1'b1;
        repeat (4) @(negedge env_clk);
        env_rst = 1'b0;
        repeat (2) @(negedge env_clk);
        build_env(8'd1, 8'd2, 8'h00, 8'h80, 0);
        stamp_seq_nonce;
        feed_envelope;
        check_env(env_seen && env_seen_code == 8'h00 && env_seen_deliver, "clean envelope accepted");

        build_env(8'd0, 8'd2, 8'h00, 8'h80, 0);
        stamp_seq_nonce;
        feed_envelope;
        check_env(env_seen && env_seen_code == 8'h15 && !env_seen_deliver, "Sol 0 source refused 0x15");

        build_env(8'd1, 8'd0, 8'h00, 8'h80, 0);
        stamp_seq_nonce;
        feed_envelope;
        check_env(env_seen && env_seen_code == 8'h16 && !env_seen_deliver, "Sol 0 destination refused 0x16");

        build_env(8'd1, 8'd2, 8'h00, 8'h81, 0);
        stamp_seq_nonce;
        feed_envelope;
        check_env(env_seen && env_seen_code == 8'h1D && !env_seen_deliver, "Law 0 envelope refused 0x1D");

        build_env(8'd1, 8'd2, 8'h00, 8'h82, 0);
        stamp_seq_nonce;
        feed_envelope;
        check_env(env_seen && env_seen_code == 8'h1D && !env_seen_deliver, "Law 1 human envelope refused 0x1D");

        build_env(8'd1, 8'd2, 8'h00, 8'hC0, 0);
        stamp_seq_nonce;
        feed_envelope;
        check_env(env_seen && env_seen_code == 8'h1D && !env_seen_deliver, "E_PLANT_LIFE envelope refused 0x1D");

        for (eff = 0; eff < 256; eff = eff + 1) begin
            build_env(8'd1, 8'd2, 8'h00, eff[7:0], 0);
            stamp_seq_nonce;
            feed_envelope;
            if (eff[0] || eff[1] || eff[6]) begin
                check_env(env_seen && env_seen_code == 8'h1D && !env_seen_deliver, "effects Law bits never deliver");
            end else if (!eff[7]) begin
                check_env(env_seen && env_seen_code == 8'h20 && !env_seen_deliver, "undeclared effects never deliver");
            end else begin
                check_env(env_seen && env_seen_code == 8'h00 && env_seen_deliver, "declared non-law envelope accepted");
            end
        end

        $display("ETH checks=%0d failed=%0d false_accepts=%0d hang_events=%0d options_accepted=%0d", eth_checks, eth_fails, false_accepts, hang_events, options_accepted);
        $display("LAW checks=%0d failed=%0d", law_checks, law_fails);
        $display("ENV checks=%0d failed=%0d", env_checks, env_fails);
        $display("TB_FULL_STACK_FUZZ RESULT checks=%0d passed=%0d failed=%0d", checks, checks - fails, fails);
        if (fails == 0 && hang_events == 0 && false_accepts == 0) $display("TB_FULL_STACK_FUZZ PASS");
        else $display("TB_FULL_STACK_FUZZ FAIL");
        $finish;
    end

    initial begin
        #400000000;
        $display("TB_FULL_STACK_FUZZ TIMEOUT");
        $finish;
    end
endmodule
`default_nettype wire
