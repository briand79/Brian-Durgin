// tb_board_eth_wrapper: checks galactus255_board_eth mux and paced Ethernet delivery into the board.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
`timescale 1ns/1ps
`default_nettype none
module tb_board_eth_wrapper;
    reg clk12 = 0, rmii_clk = 0, rst_n = 0, eth_select = 0;
    always #41.667 clk12 = ~clk12;
    always #10 rmii_clk = ~rmii_clk;
    reg rmii_crs_dv = 0; reg [1:0] rmii_rxd = 0;
    reg [7:0] rx_data = 0; reg rx_valid = 0, rx_last = 0;
    wire rx_busy;
    wire [31:0] c_ok, c_crc, c_ip, c_port, c_sol0; wire [15:0] c_drops;
    galactus255_board_eth dut (
        .clk12(clk12), .rst_n(rst_n), .uart_rx(1'b1), .uart_tx(), .led_n(),
        .tok_sclk(), .tok_mosi(), .tok_miso(1'b1), .tok_cs_n(), .tok_present(1'b0),
        .glitch_volt(1'b0), .glitch_clk(1'b0), .glitch_temp(1'b0), .mesh_ok(1'b1),
        .rx_data(rx_data), .rx_valid(rx_valid), .rx_last(rx_last), .rx_busy(rx_busy),
        .alert_irq(), .frozen_o(), .all_stop_o(), .zeroize_o(),
        .dac_bus(), .dac_ch(), .dac_strobe(), .adc_bus(16'd0), .adc_ch(4'd0), .adc_strobe(1'b0),
        .trig_ch(), .trig_strobe(),
        .rmii_clk(rmii_clk), .rmii_crs_dv(rmii_crs_dv), .rmii_rxd(rmii_rxd), .eth_select(eth_select),
        .eth_frames_ok(c_ok), .eth_frames_bad_crc(c_crc), .eth_frames_bad_ip(c_ip),
        .eth_frames_bad_port(c_port), .eth_sol0_dropped(c_sol0), .eth_fifo_drops(c_drops));

    integer checks = 0, fails = 0;
    integer base, base_l, i, ok, j;
    reg [7:0] frame [0:2047]; integer flen;
    reg [7:0] env [0:2047]; integer envlen;
    reg [7:0] cap [0:4095]; integer cap_n = 0; integer cap_lasts = 0;
    always @(posedge clk12) begin
        if (dut.u_board.rxv_q) begin
            cap[cap_n] = dut.u_board.rxd_q;
            cap_n = cap_n + 1;
            if (dut.u_board.rxl_q) cap_lasts = cap_lasts + 1;
        end
    end
    task check; input cond; input [8*80-1:0] name; begin
        checks = checks + 1;
        if (cond) $display("PASS %0s", name); else begin fails = fails + 1; $display("FAIL %0s", name); end
    end endtask
    function [31:0] crc_step; input [31:0] c; input [7:0] d; integer i; reg [31:0] x; begin
        x = c ^ {24'd0, d};
        for (i = 0; i < 8; i = i + 1) x = x[0] ? ((x >> 1) ^ 32'hEDB88320) : (x >> 1);
        crc_step = x; end
    endfunction
    task build; input [7:0] src; input [7:0] dst; input [7:0] flags; input [31:0] sip; input [31:0] dip; input integer plen;
        integer i; integer ip_total, udp_total; reg [31:0] c, sum; reg [15:0] csum;
        begin
            envlen = 29 + plen;
            env[0]="G"; env[1]="2"; env[2]="5"; env[3]="5"; env[4]=1; env[5]=flags; env[6]=0; env[7]=0;
            env[8]=0; env[9]=0; env[10]=((17+plen)>>8)&8'hFF; env[11]=(17+plen)&8'hFF;
            env[12]=src; env[13]=dst; env[14]=0; env[15]=0; env[16]=0; env[17]=7;
            env[18]=8'hA1; env[19]=8'hB2; env[20]=8'hC3; env[21]=8'hD4; env[22]=0; env[23]=30;
            env[24]=0; env[25]=0; env[26]=0; env[27]=100; env[28]=8'h80;
            for (i = 0; i < plen; i = i + 1) env[29+i] = (i*5+1)&8'hFF;
            udp_total = 8 + envlen; ip_total = 20 + udp_total;
            frame[0]=8'hFF; frame[1]=8'hFF; frame[2]=8'hFF; frame[3]=8'hFF; frame[4]=8'hFF; frame[5]=8'hFF;
            frame[6]=8'h02; frame[7]=8'h42; frame[8]=8'hD7; frame[9]=8'h11; frame[10]=8'h22; frame[11]=8'h33;
            frame[12]=8'h08; frame[13]=8'h00; frame[14]=8'h45; frame[15]=0;
            frame[16]=ip_total>>8; frame[17]=ip_total&8'hFF; frame[18]=8'h12; frame[19]=8'h34;
            frame[20]=8'h40; frame[21]=0; frame[22]=64; frame[23]=17; frame[24]=0; frame[25]=0;
            frame[26]=sip[31:24]; frame[27]=sip[23:16]; frame[28]=sip[15:8]; frame[29]=sip[7:0];
            frame[30]=dip[31:24]; frame[31]=dip[23:16]; frame[32]=dip[15:8]; frame[33]=dip[7:0];
            sum = 0; for (i = 14; i < 34; i = i + 2) sum = sum + {16'd0, frame[i], frame[i+1]};
            while (sum[31:16] != 0) sum = {16'd0, sum[15:0]} + {16'd0, sum[31:16]};
            csum = ~sum[15:0]; frame[24]=csum[15:8]; frame[25]=csum[7:0];
            frame[34]=8'hC4; frame[35]=8'h50; frame[36]=8'hC4; frame[37]=8'h4F;
            frame[38]=udp_total>>8; frame[39]=udp_total&8'hFF; frame[40]=0; frame[41]=0;
            for (i = 0; i < envlen; i = i + 1) frame[42+i] = env[i];
            flen = 42 + envlen;
            c = 32'hFFFFFFFF; for (i = 0; i < flen; i = i + 1) c = crc_step(c, frame[i]); c = ~c;
            frame[flen]=c[7:0]; frame[flen+1]=c[15:8]; frame[flen+2]=c[23:16]; frame[flen+3]=c[31:24];
            flen = flen + 4;
        end
    endtask
    task sb; input [7:0] b; begin
        rmii_rxd = b[1:0]; @(posedge rmii_clk); #1;
        rmii_rxd = b[3:2]; @(posedge rmii_clk); #1;
        rmii_rxd = b[5:4]; @(posedge rmii_clk); #1;
        rmii_rxd = b[7:6]; @(posedge rmii_clk); #1;
    end endtask
    task send_eth; integer i; begin
        @(negedge rmii_clk); rmii_crs_dv = 1;
        for (i = 0; i < 7; i = i + 1) sb(8'h55);
        sb(8'hD5);
        for (i = 0; i < flen; i = i + 1) sb(frame[i]);
        @(negedge rmii_clk); rmii_crs_dv = 0; rmii_rxd = 0;
        repeat (40) @(posedge rmii_clk);
    end endtask
    task send_raw_env; integer i; begin
        for (i = 0; i < envlen; i = i + 1) begin
            @(negedge clk12); rx_data = env[i]; rx_last = (i == envlen - 1); rx_valid = 1;
            repeat (4) @(negedge clk12);
            rx_valid = 0;
            repeat (4) @(negedge clk12);
        end
    end endtask
    task check_cap; input [8*80-1:0] name; begin
        ok = (cap_n - base == envlen) && (cap_lasts - base_l == 1);
        for (j = 0; j < envlen; j = j + 1) if (cap[base + j] !== env[j]) ok = 0;
        check(ok, name);
    end endtask
    initial begin
        repeat (10) @(posedge clk12);
        rst_n = 1;
        repeat (50) @(posedge clk12);
        eth_select = 0;
        base = cap_n; base_l = cap_lasts;
        build(8'd1, 8'd2, 8'h00, 32'hC0A80801, 32'hC0A80802, 6);
        send_raw_env;
        repeat (20) @(posedge clk12);
        check_cap("eth_select=0: raw parallel pins reach board rx capture");
        base = cap_n; base_l = cap_lasts;
        send_eth;
        repeat (3000) @(posedge clk12);
        check(cap_n == base, "eth_select=0: Ethernet frame ignored by board");
        eth_select = 1;
        repeat (50) @(posedge rmii_clk);
        base = cap_n; base_l = cap_lasts;
        build(8'd1, 8'd255, 8'h04, 32'hC0A80801, 32'h0AF600FF, 10);
        send_eth;
        repeat (3000) @(posedge clk12);
        check_cap("eth_select=1: Node 255 ALL-STOP Ethernet envelope reaches board capture");
        base = cap_n; base_l = cap_lasts;
        build(8'd3, 8'd4, 8'h00, 32'hC0A80803, 32'hC0A80804, 4);
        send_raw_env;
        repeat (20) @(posedge clk12);
        check(cap_n == base, "eth_select=1: raw parallel pins ignored");
        base = cap_n; base_l = cap_lasts;
        build(8'd3, 8'd4, 8'h00, 32'h00000000, 32'hC0A80804, 4);
        send_eth;
        repeat (3000) @(posedge clk12);
        check(cap_n == base && c_sol0 == 1, "eth_select=1: Sol 0 frame dropped before board");
        $display("TB_BOARD_ETH_WRAPPER RESULT checks=%0d passed=%0d failed=%0d", checks, checks - fails, fails);
        $finish;
    end
endmodule
`default_nettype wire
