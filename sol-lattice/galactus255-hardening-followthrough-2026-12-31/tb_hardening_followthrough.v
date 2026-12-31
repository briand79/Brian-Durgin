// tb_hardening_followthrough: RTL checks for recommendations 5 and 6 of the
// PR 107 hardening follow-through (2026-12-31).
//   Rec 5: sol_lattice_eth_udp_rx (gateway copy) requires IHL = 5; an IHL = 6
//          frame carrying IPv4 options and a valid header checksum is dropped
//          as bad IP and leaks no envelope bytes, while the IHL = 5 baseline
//          frame is delivered exactly.
//   Rec 6: sol_lattice_envelope (gateway rtl_support copy) refuses declared
//          effects bit 6 (E_PLANT_LIFE) with verdict 0x1D, same as bits 0 and 1,
//          and still accepts a clean declared envelope with verdict 0x00.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
`timescale 1ns/1ps
`default_nettype none
module tb_hardening_followthrough;
    reg rmii_clk = 1'b0;
    reg rst = 1'b1;
    reg rmii_crs_dv = 1'b0;
    reg [1:0] rmii_rxd = 2'b00;
    wire [7:0] env_rx_data;
    wire env_rx_valid, env_rx_last;
    wire [31:0] rx_frames_ok, rx_frames_bad_crc, rx_frames_bad_ip, rx_frames_bad_port;
    wire [31:0] rx_sol0_dropped, rx_frames_dropped_other, rx_frames_overflow;

    always #10 rmii_clk = ~rmii_clk;

    sol_lattice_eth_udp_rx dut (
        .rmii_clk(rmii_clk), .rst(rst), .rmii_crs_dv(rmii_crs_dv), .rmii_rxd(rmii_rxd),
        .env_rx_data(env_rx_data), .env_rx_valid(env_rx_valid), .env_rx_last(env_rx_last),
        .rx_frames_ok(rx_frames_ok), .rx_frames_bad_crc(rx_frames_bad_crc),
        .rx_frames_bad_ip(rx_frames_bad_ip), .rx_frames_bad_port(rx_frames_bad_port),
        .rx_sol0_dropped(rx_sol0_dropped), .rx_frames_dropped_other(rx_frames_dropped_other),
        .rx_frames_overflow(rx_frames_overflow));

    reg clk = 1'b0;
    always #5 clk = ~clk;
    reg erx_valid = 1'b0;
    reg [7:0] erx_data = 8'd0;
    reg erx_last = 1'b0;
    wire everdict_valid;
    wire [7:0] everdict_code, everdict_src, everdict_dst, everdict_effects;
    wire [31:0] everdict_seq, eaccept_count, erefuse_count;
    wire edeliver, eallstop_req, ewithdraw_event;
    wire [7:0] ehb_missed;
    wire eroute_withdrawn;

    sol_lattice_envelope edut (
        .clk(clk), .rst(rst), .rx_valid(erx_valid), .rx_data(erx_data), .rx_last(erx_last),
        .auth_ok(1'b1), .my_addr(8'd250), .now_s(32'd100), .require_aead(1'b0),
        .all_stop(1'b0), .verdict_valid(everdict_valid), .verdict_code(everdict_code),
        .verdict_src(everdict_src), .verdict_dst(everdict_dst), .verdict_seq(everdict_seq),
        .verdict_effects(everdict_effects), .deliver(edeliver), .allstop_req(eallstop_req),
        .accept_count(eaccept_count), .refuse_count(erefuse_count),
        .hb_tick(1'b0), .hb_proof(1'b0), .hb_peer(8'd0), .reenroll(1'b0),
        .hb_missed(ehb_missed), .route_withdrawn(eroute_withdrawn), .withdraw_event(ewithdraw_event));

    integer checks = 0, fails = 0;
    reg [7:0] frame [0:2047];
    integer flen;
    reg [7:0] env [0:2047];
    integer envlen;
    reg [7:0] got [0:65535];
    integer got_n = 0;
    integer got_lasts = 0;
    integer k;

    always @(posedge rmii_clk) begin
        if (env_rx_valid) begin
            got[got_n] = env_rx_data;
            got_n = got_n + 1;
            if (env_rx_last) got_lasts = got_lasts + 1;
        end
    end

    task check;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            if (cond) $display("PASS %0s", name);
            else begin fails = fails + 1; $display("FAIL %0s", name); end
        end
    endtask

    function [31:0] crc_step;
        input [31:0] c;
        input [7:0] d;
        integer i;
        reg [31:0] x;
        begin
            x = c ^ {24'd0, d};
            for (i = 0; i < 8; i = i + 1) x = x[0] ? ((x >> 1) ^ 32'hEDB88320) : (x >> 1);
            crc_step = x;
        end
    endfunction

    task build_env;
        input [7:0] src;
        input [7:0] dst;
        input [7:0] flags;
        input integer plen;
        integer i;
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
            env[28] = 8'h80;
            for (i = 0; i < plen; i = i + 1) env[29 + i] = (i * 7 + 3) & 8'hFF;
        end
    endtask

    task finish_frame;
        integer i;
        reg [31:0] c;
        begin
            while (flen < 60) begin frame[flen] = 8'h00; flen = flen + 1; end
            c = 32'hFFFFFFFF;
            for (i = 0; i < flen; i = i + 1) c = crc_step(c, frame[i]);
            c = ~c;
            frame[flen] = c[7:0]; frame[flen+1] = c[15:8]; frame[flen+2] = c[23:16]; frame[flen+3] = c[31:24];
            flen = flen + 4;
        end
    endtask

    task build_frame;
        input [31:0] sip;
        input [31:0] dip;
        input [15:0] dport;
        integer i;
        integer ip_total, udp_total;
        reg [31:0] sum;
        reg [15:0] csum;
        begin
            udp_total = 8 + envlen;
            ip_total = 20 + udp_total;
            frame[0]=8'hFF; frame[1]=8'hFF; frame[2]=8'hFF; frame[3]=8'hFF; frame[4]=8'hFF; frame[5]=8'hFF;
            frame[6]=8'h02; frame[7]=8'h42; frame[8]=8'hD7; frame[9]=8'h11; frame[10]=8'h22; frame[11]=8'h33;
            frame[12]=8'h08; frame[13]=8'h00;
            frame[14]=8'h45; frame[15]=8'h00;
            frame[16]=ip_total >> 8; frame[17]=ip_total & 8'hFF;
            frame[18]=8'h12; frame[19]=8'h34; frame[20]=8'h40; frame[21]=8'h00;
            frame[22]=8'd64; frame[23]=8'd17; frame[24]=8'h00; frame[25]=8'h00;
            frame[26]=sip[31:24]; frame[27]=sip[23:16]; frame[28]=sip[15:8]; frame[29]=sip[7:0];
            frame[30]=dip[31:24]; frame[31]=dip[23:16]; frame[32]=dip[15:8]; frame[33]=dip[7:0];
            sum = 0;
            for (i = 14; i < 34; i = i + 2) sum = sum + {16'd0, frame[i], frame[i+1]};
            while (sum[31:16] != 0) sum = {16'd0, sum[15:0]} + {16'd0, sum[31:16]};
            csum = ~sum[15:0];
            frame[24] = csum[15:8]; frame[25] = csum[7:0];
            frame[34]=8'hC4; frame[35]=8'h50;
            frame[36]=dport[15:8]; frame[37]=dport[7:0];
            frame[38]=udp_total >> 8; frame[39]=udp_total & 8'hFF;
            frame[40]=8'h00; frame[41]=8'h00;
            for (i = 0; i < envlen; i = i + 1) frame[42 + i] = env[i];
            flen = 42 + envlen;
            finish_frame;
        end
    endtask

    task build_frame_opts;
        input [31:0] sip;
        input [31:0] dip;
        input [15:0] dport;
        integer i;
        integer ip_total, udp_total;
        reg [31:0] sum;
        reg [15:0] csum;
        begin
            udp_total = 8 + envlen;
            ip_total = 24 + udp_total;
            frame[0]=8'hFF; frame[1]=8'hFF; frame[2]=8'hFF; frame[3]=8'hFF; frame[4]=8'hFF; frame[5]=8'hFF;
            frame[6]=8'h02; frame[7]=8'h42; frame[8]=8'hD7; frame[9]=8'h11; frame[10]=8'h22; frame[11]=8'h33;
            frame[12]=8'h08; frame[13]=8'h00;
            frame[14]=8'h46; frame[15]=8'h00;
            frame[16]=ip_total >> 8; frame[17]=ip_total & 8'hFF;
            frame[18]=8'h12; frame[19]=8'h34; frame[20]=8'h40; frame[21]=8'h00;
            frame[22]=8'd64; frame[23]=8'd17; frame[24]=8'h00; frame[25]=8'h00;
            frame[26]=sip[31:24]; frame[27]=sip[23:16]; frame[28]=sip[15:8]; frame[29]=sip[7:0];
            frame[30]=dip[31:24]; frame[31]=dip[23:16]; frame[32]=dip[15:8]; frame[33]=dip[7:0];
            frame[34]=8'h07; frame[35]=8'h04; frame[36]=8'h00; frame[37]=8'h00;
            sum = 0;
            for (i = 14; i < 38; i = i + 2) sum = sum + {16'd0, frame[i], frame[i+1]};
            while (sum[31:16] != 0) sum = {16'd0, sum[15:0]} + {16'd0, sum[31:16]};
            csum = ~sum[15:0];
            frame[24] = csum[15:8]; frame[25] = csum[7:0];
            frame[38]=8'hC4; frame[39]=8'h50;
            frame[40]=dport[15:8]; frame[41]=dport[7:0];
            frame[42]=udp_total >> 8; frame[43]=udp_total & 8'hFF;
            frame[44]=8'h00; frame[45]=8'h00;
            for (i = 0; i < envlen; i = i + 1) frame[46 + i] = env[i];
            flen = 46 + envlen;
            finish_frame;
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

    task send_frame;
        integer i;
        begin
            @(negedge rmii_clk);
            rmii_crs_dv = 1'b1;
            for (i = 0; i < 7; i = i + 1) send_byte(8'h55);
            send_byte(8'hD5);
            for (i = 0; i < flen; i = i + 1) send_byte(frame[i]);
            @(negedge rmii_clk);
            rmii_crs_dv = 1'b0;
            rmii_rxd = 2'b00;
            repeat (40) @(posedge rmii_clk);
        end
    endtask

    task wait_replay;
        begin
            repeat (1700) @(posedge rmii_clk);
        end
    endtask

    integer base_n, base_l;
    reg [31:0] c_ok, c_ip;
    task snap;
        begin
            c_ok = rx_frames_ok; c_ip = rx_frames_bad_ip;
            base_n = got_n; base_l = got_lasts;
        end
    endtask

    task expect_env;
        input [8*96-1:0] name;
        integer i;
        reg ok;
        begin
            ok = (got_n - base_n == envlen) && (got_lasts - base_l == 1);
            for (i = 0; i < envlen; i = i + 1) if (got[base_n + i] !== env[i]) ok = 0;
            check(ok, name);
        end
    endtask

    task expect_none;
        input [8*96-1:0] name;
        begin
            check(got_n == base_n && got_lasts == base_l, name);
        end
    endtask

    reg [7:0] dg [0:28];
    task send_envelope;
        input [7:0] eff;
        input [31:0] seq;
        input [31:0] nonce;
        integer i;
        begin
            dg[0] = "G"; dg[1] = "2"; dg[2] = "5"; dg[3] = "5";
            dg[4] = 8'd1; dg[5] = 8'd0; dg[6] = 8'd0; dg[7] = 8'd0;
            dg[8] = 8'd0; dg[9] = 8'd0; dg[10] = 8'd0; dg[11] = 8'd17;
            dg[12] = 8'd20; dg[13] = 8'd250;
            dg[14] = seq[31:24]; dg[15] = seq[23:16]; dg[16] = seq[15:8]; dg[17] = seq[7:0];
            dg[18] = nonce[31:24]; dg[19] = nonce[23:16]; dg[20] = nonce[15:8]; dg[21] = nonce[7:0];
            dg[22] = 8'd0; dg[23] = 8'd30;
            dg[24] = 8'd0; dg[25] = 8'd0; dg[26] = 8'd0; dg[27] = 8'd100;
            dg[28] = eff;
            for (i = 0; i < 29; i = i + 1) begin
                @(negedge clk);
                erx_data = dg[i];
                erx_valid = 1'b1;
                erx_last = (i == 28);
            end
            @(negedge clk);
            erx_valid = 1'b0;
            erx_last = 1'b0;
        end
    endtask

    reg [7:0] seen_code;
    reg seen_deliver;
    task await_verdict;
        integer w;
        begin
            seen_code = 8'hEE;
            seen_deliver = 1'b0;
            for (w = 0; w < 40; w = w + 1) begin
                @(posedge clk);
                if (everdict_valid) begin
                    seen_code = everdict_code;
                    seen_deliver = edeliver;
                    w = 40;
                end
            end
        end
    endtask

    initial begin
        repeat (5) @(posedge rmii_clk);
        rst = 1'b0;
        repeat (5) @(posedge rmii_clk);

        snap; build_env(8'd20, 8'd250, 8'h00, 6); build_frame(32'hC0A81014, 32'h0AF600FA, 16'd50255); send_frame; wait_replay;
        expect_env("IHL=5 baseline frame delivered exactly");
        check(rx_frames_ok == c_ok + 1, "IHL=5 baseline increments rx_frames_ok");

        snap; build_env(8'd20, 8'd250, 8'h00, 6); build_frame_opts(32'hC0A81014, 32'h0AF600FA, 16'd50255); send_frame; wait_replay;
        expect_none("IHL=6 IPv4 options frame leaks no envelope bytes");
        check(rx_frames_ok == c_ok, "IHL=6 options frame does not increment rx_frames_ok");
        check(rx_frames_bad_ip == c_ip + 1, "IHL=6 options frame increments rx_frames_bad_ip");

        snap; build_env(8'd20, 8'd250, 8'h00, 6); build_frame(32'hC0A81014, 32'h0AF600FA, 16'd50255); send_frame; wait_replay;
        expect_env("IHL=5 frame after options drop delivered (recovery)");

        send_envelope(8'h80, 32'd7, 32'hA1B2C3D4); await_verdict;
        check(seen_code == 8'h00 && seen_deliver, "envelope clean declared effects 0x80 accepted 0x00");
        send_envelope(8'hC0, 32'd8, 32'hA1B2C3D5); await_verdict;
        check(seen_code == 8'h1D && !seen_deliver, "envelope effects bit 6 E_PLANT_LIFE refused 0x1D");
        send_envelope(8'h82, 32'd9, 32'hA1B2C3D6); await_verdict;
        check(seen_code == 8'h1D && !seen_deliver, "envelope effects bit 1 refused 0x1D");
        send_envelope(8'h81, 32'd10, 32'hA1B2C3D7); await_verdict;
        check(seen_code == 8'h1D && !seen_deliver, "envelope effects bit 0 refused 0x1D");
        check(eaccept_count == 32'd1 && erefuse_count == 32'd3, "envelope counters accept=1 refuse=3");

        $display("TB_HARDENING_FOLLOWTHROUGH RESULT checks=%0d passed=%0d failed=%0d", checks, checks - fails, fails);
        if (fails == 0) $display("TB_HARDENING_FOLLOWTHROUGH PASS"); else $display("TB_HARDENING_FOLLOWTHROUGH FAIL");
        $finish;
    end

    initial begin
        #60000000;
        $display("TB_HARDENING_FOLLOWTHROUGH TIMEOUT");
        $finish;
    end
endmodule
`default_nettype wire
