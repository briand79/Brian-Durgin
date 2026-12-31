// tb_eth_udp_bridge: bit-accurate RMII driver for sol_lattice_eth_udp_rx.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
`timescale 1ns/1ps
`default_nettype none
module tb_eth_udp_bridge;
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

    task build_frame;
        input [31:0] sip;
        input [31:0] dip;
        input [15:0] dport;
        input integer corrupt_crc;
        integer i;
        integer ip_total, udp_total;
        reg [31:0] c;
        reg [31:0] sum;
        reg [15:0] csum;
        begin
            udp_total = 8 + envlen;
            ip_total = 20 + udp_total;
            flen = 0;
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
            while (flen < 60) begin frame[flen] = 8'h00; flen = flen + 1; end
            c = 32'hFFFFFFFF;
            for (i = 0; i < flen; i = i + 1) c = crc_step(c, frame[i]);
            c = ~c;
            if (corrupt_crc) c = c ^ 32'h00000001;
            frame[flen] = c[7:0]; frame[flen+1] = c[15:8]; frame[flen+2] = c[23:16]; frame[flen+3] = c[31:24];
            flen = flen + 4;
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

    reg [31:0] c_ok, c_crc, c_ip, c_port, c_sol0;
    task snap;
        begin
            c_ok = rx_frames_ok; c_crc = rx_frames_bad_crc; c_ip = rx_frames_bad_ip;
            c_port = rx_frames_bad_port; c_sol0 = rx_sol0_dropped;
            base_n = got_n; base_l = got_lasts;
        end
    endtask

    integer node;
    integer band_lo [0:5];
    integer band_hi [0:5];
    reg [23:0] band_pfx [0:5];
    integer b;
    reg [31:0] ip_a, ip_b;

    initial begin
        band_lo[0]=1;   band_hi[0]=15;  band_pfx[0]=24'hC0A808;
        band_lo[1]=16;  band_hi[1]=95;  band_pfx[1]=24'hC0A810;
        band_lo[2]=96;  band_hi[2]=165; band_pfx[2]=24'hC0A860;
        band_lo[3]=166; band_hi[3]=215; band_pfx[3]=24'h0AA800;
        band_lo[4]=216; band_hi[4]=245; band_pfx[4]=24'h0AD800;
        band_lo[5]=246; band_hi[5]=255; band_pfx[5]=24'h0AF600;
        repeat (5) @(posedge rmii_clk);
        rst = 1'b0;
        repeat (5) @(posedge rmii_clk);

        // (a) every node 1..255 as destination, source = node (n mod 255)+1 in its own band
        for (node = 1; node <= 255; node = node + 1) begin
            for (b = 0; b < 6; b = b + 1) if (node >= band_lo[b] && node <= band_hi[b]) ip_b = {band_pfx[b], node[7:0]};
            k = (node % 255) + 1;
            for (b = 0; b < 6; b = b + 1) if (k >= band_lo[b] && k <= band_hi[b]) ip_a = {band_pfx[b], k[7:0]};
            snap;
            build_env(k[7:0], node[7:0], 8'h00, node % 40);
            build_frame(ip_a, ip_b, 16'd50255, 0);
            send_frame;
            wait_replay;
            expect_env("node frame streams exact envelope bytes");
            if (rx_frames_ok != c_ok + 1) begin fails = fails + 1; $display("FAIL ok counter node %0d", node); end
            checks = checks + 1;
        end

        // (a) one representative per band, named
        snap; build_env(8'd2, 8'd1, 8'h00, 5); build_frame(32'hC0A80802, 32'hC0A80801, 16'd50255, 0); send_frame; wait_replay;
        expect_env("command band 192.168.8.2 -> 192.168.8.1");
        snap; build_env(8'd1, 8'd16, 8'h00, 9); build_frame(32'hC0A80801, 32'hC0A81010, 16'd50255, 0); send_frame; wait_replay;
        expect_env("monitoring band dst 192.168.16.16");
        snap; build_env(8'd16, 8'd96, 8'h00, 3); build_frame(32'hC0A81010, 32'hC0A86060, 16'd50255, 0); send_frame; wait_replay;
        expect_env("intervention band dst 192.168.96.96");
        snap; build_env(8'd96, 8'd168, 8'h00, 3); build_frame(32'hC0A86060, 32'h0AA800A8, 16'd50255, 0); send_frame; wait_replay;
        expect_env("restoration band dst 10.168.0.168");
        snap; build_env(8'd168, 8'd216, 8'h00, 3); build_frame(32'h0AA800A8, 32'h0AD800D8, 16'd50255, 0); send_frame; wait_replay;
        expect_env("protection band dst 10.216.0.216");
        snap; build_env(8'd216, 8'd246, 8'h00, 3); build_frame(32'h0AD800D8, 32'h0AF600F6, 16'd50255, 0); send_frame; wait_replay;
        expect_env("science band dst 10.246.0.246");
        snap; build_env(8'd1, 8'd255, 8'h00, 11); build_frame(32'hC0A80801, 32'h0AF600FF, 16'd50255, 0); send_frame; wait_replay;
        expect_env("Node 255 Science dst 10.246.0.255 delivered");
        check(env[13] == 8'hFF, "envelope dst byte is 0xFF for Node 255");
        snap; build_env(8'd255, 8'd3, 8'h00, 11); build_frame(32'h0AF600FF, 32'hC0A80803, 16'd50255, 0); send_frame; wait_replay;
        expect_env("Node 255 Science src 10.246.0.255 delivered");

        // max-size envelope 1472 bytes
        snap; build_env(8'd4, 8'd5, 8'h00, 1443); build_frame(32'hC0A80804, 32'hC0A80805, 16'd50255, 0); send_frame; wait_replay;
        expect_env("max envelope 1472 bytes delivered exactly");

        // (b) ALL-STOP flag bit 2 (0x04) passes through
        snap; build_env(8'd1, 8'd255, 8'h04, 6); build_frame(32'hC0A80801, 32'h0AF600FF, 16'd50255, 0); send_frame; wait_replay;
        expect_env("ALL-STOP flag bit 2 envelope passes to chip");
        check(got[base_n + 5] == 8'h04, "delivered flags byte keeps ALL-STOP bit 2");

        // (c) Sol 0
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'h00000000, 32'hC0A80802, 16'd50255, 0); send_frame; wait_replay;
        expect_none("Sol 0 src 0.0.0.0 leaks no bytes");
        check(rx_sol0_dropped == c_sol0 + 1, "Sol 0 src increments rx_sol0_dropped");
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'h00000000, 16'd50255, 0); send_frame; wait_replay;
        expect_none("Sol 0 dst 0.0.0.0 leaks no bytes");
        check(rx_sol0_dropped == c_sol0 + 1, "Sol 0 dst increments rx_sol0_dropped");
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80800, 32'hC0A80802, 16'd50255, 0); send_frame; wait_replay;
        expect_none("Sol 0 src 192.168.8.0 (.0) leaks no bytes");
        check(rx_sol0_dropped == c_sol0 + 1, "src .0 increments rx_sol0_dropped");
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'h0AF60000, 16'd50255, 0); send_frame; wait_replay;
        expect_none("Sol 0 dst 10.246.0.0 (.0) leaks no bytes");
        check(rx_sol0_dropped == c_sol0 + 1, "dst .0 increments rx_sol0_dropped");

        // (d) wrong-band IP
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'hC0A808C8, 16'd50255, 0); send_frame; wait_replay;
        expect_none("wrong-band dst 192.168.8.200 leaks no bytes");
        check(rx_frames_bad_ip == c_ip + 1, "wrong-band dst increments rx_frames_bad_ip");
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80832, 32'hC0A80802, 16'd50255, 0); send_frame; wait_replay;
        expect_none("wrong-band src 192.168.8.50 leaks no bytes");
        check(rx_frames_bad_ip == c_ip + 1, "wrong-band src increments rx_frames_bad_ip");
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'hC0A80001, 16'd50255, 0); send_frame; wait_replay;
        expect_none("legacy coded 192.168.0.1 (outside declared /24) leaks no bytes");
        check(rx_frames_bad_ip == c_ip + 1, "192.168.0.1 increments rx_frames_bad_ip");
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'h0AF600F5, 16'd50255, 0); send_frame; wait_replay;
        expect_none("wrong-band dst 10.246.0.245 leaks no bytes");
        check(rx_frames_bad_ip == c_ip + 1, "10.246.0.245 increments rx_frames_bad_ip");

        // (d) wrong UDP port
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'hC0A80802, 16'd50254, 0); send_frame; wait_replay;
        expect_none("wrong UDP port 50254 leaks no bytes");
        check(rx_frames_bad_port == c_port + 1, "port 50254 increments rx_frames_bad_port");
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'hC0A80802, 16'd50256, 0); send_frame; wait_replay;
        expect_none("wrong UDP port 50256 leaks no bytes");
        check(rx_frames_bad_port == c_port + 1, "port 50256 increments rx_frames_bad_port");

        // (d) corrupted CRC-32
        snap; build_env(8'd1, 8'd2, 8'h00, 4); build_frame(32'hC0A80801, 32'hC0A80802, 16'd50255, 1); send_frame; wait_replay;
        expect_none("corrupted Ethernet CRC-32 leaks no bytes");
        check(rx_frames_bad_crc == c_crc + 1, "bad CRC increments rx_frames_bad_crc");
        snap; build_env(8'd1, 8'd255, 8'h04, 20); build_frame(32'hC0A80801, 32'h0AF600FF, 16'd50255, 1); send_frame; wait_replay;
        expect_none("corrupted CRC on Node 255 ALL-STOP frame leaks no bytes");
        check(rx_frames_bad_crc == c_crc + 1, "bad CRC Node 255 increments rx_frames_bad_crc");

        // recovery: good frame after rejects still delivered
        snap; build_env(8'd7, 8'd8, 8'h00, 8); build_frame(32'hC0A80807, 32'hC0A80808, 16'd50255, 0); send_frame; wait_replay;
        expect_env("good frame after rejects delivered");

        $display("COUNTERS ok=%0d bad_crc=%0d bad_ip=%0d bad_port=%0d sol0=%0d other=%0d overflow=%0d",
            rx_frames_ok, rx_frames_bad_crc, rx_frames_bad_ip, rx_frames_bad_port, rx_sol0_dropped, rx_frames_dropped_other, rx_frames_overflow);
        $display("TB_ETH_UDP_BRIDGE RESULT checks=%0d passed=%0d failed=%0d", checks, checks - fails, fails);
        if (fails == 0) $display("TB_ETH_UDP_BRIDGE PASS"); else $display("TB_ETH_UDP_BRIDGE FAIL");
        $finish;
    end

    initial begin
        #200000000;
        $display("TB_ETH_UDP_BRIDGE TIMEOUT");
        $finish;
    end
endmodule
`default_nettype wire
