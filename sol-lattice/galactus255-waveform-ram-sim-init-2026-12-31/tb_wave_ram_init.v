// SPDX-License-Identifier: CERN-OHL-S-2.0
//
// Regression bench for fuzz-fault finding 3: reading WAVE_DATA (0x1B) before
// any waveform upload returned X in simulation because the per-channel
// waveform banks in qubit_pulse_sequencer are uninitialized memory.
//
// Two builds:
//   control  (no define)   : the bench must observe X on uart_tx, proving the
//                            finding still reproduces without the fix.
//   fixed    (-DWAVE_INIT) : the bench zero-initializes all 16 banks x 256
//                            words from the testbench before the read, the
//                            simulation-only initialization the finding calls
//                            for, and the read must return 32'h00000000 with
//                            zero X cycles on uart_tx.
//
// The initialization is testbench-side on purpose: the RTL files are the
// protected design of record (hash-locked by the HIL suite), and on real
// hardware the banks are written by upload or zeroed by the sequencer zero
// path before use. Nothing here changes the RTL.
`timescale 1ns/1ps
module tb_wave_ram_init;
    localparam integer CPB = 12;
    localparam real HALF = 10.416667;

    reg clk = 0;
    always #HALF clk = ~clk;
    reg rst_n = 0;
    reg urx = 1, tokp = 0, miso = 0, gv = 0, gc = 0, gt = 0, mesh = 1;
    reg [7:0] rxd = 0;
    reg rxv = 0, rxl = 0;
    wire [7:0] led_n;
    wire utx, sclk, mosi, csn, rxb, airq, fz, as, zo, dacs, trigs;
    wire [15:0] dacb, adcb;
    wire [3:0] dacc, adcc, trigc;
    wire adcs;

    galactus255_board #(.CORE_MHZ(48), .BAUD(4000000)) dut (
        .clk12(clk), .rst_n(rst_n), .uart_rx(urx), .uart_tx(utx), .led_n(led_n),
        .tok_sclk(sclk), .tok_mosi(mosi), .tok_miso(miso), .tok_cs_n(csn), .tok_present(tokp),
        .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt), .mesh_ok(mesh),
        .rx_data(rxd), .rx_valid(rxv), .rx_last(rxl), .rx_busy(rxb), .alert_irq(airq),
        .frozen_o(fz), .all_stop_o(as), .zeroize_o(zo), .dac_bus(dacb), .dac_ch(dacc), .dac_strobe(dacs),
        .adc_bus(adcb), .adc_ch(adcc), .adc_strobe(adcs), .trig_ch(trigc), .trig_strobe(trigs));

    reg [7:0] txq [0:4095];
    integer tx_wr = 0, tx_rd = 0;
    reg [7:0] rb_tmp;
    integer kd;
    initial begin
        forever begin
            @(negedge utx);
            if (rst_n === 1'b1 && dut.rst === 1'b0) begin
                repeat (CPB + CPB/2) @(posedge clk);
                for (kd = 0; kd < 8; kd = kd + 1) begin rb_tmp[kd] = utx; repeat (CPB) @(posedge clk); end
                repeat (CPB/2) @(posedge clk);
                txq[tx_wr % 4096] = rb_tmp; tx_wr = tx_wr + 1;
            end
        end
    end

    reg monitor_on = 0;
    integer x_cycles = 0;
    always @(posedge clk) begin
        if (monitor_on && utx === 1'bx) x_cycles = x_cycles + 1;
    end

    task ticks(input integer count); begin repeat (count) @(negedge clk); end endtask

    task send_byte(input [7:0] b);
        integer z;
        begin
            @(negedge clk); urx = 0; repeat (CPB) @(negedge clk);
            for (z = 0; z < 8; z = z + 1) begin urx = b[z]; repeat (CPB) @(negedge clk); end
            urx = 1; repeat (CPB) @(negedge clk);
        end
    endtask

    task get_tx(output [7:0] b, output reg ok, input integer limit);
        integer w;
        begin
            w = 0;
            while (tx_rd == tx_wr && w < limit) begin @(negedge clk); w = w + 1; end
            if (tx_rd == tx_wr) begin ok = 0; b = 8'hxx; end
            else begin ok = 1; b = txq[tx_rd % 4096]; tx_rd = tx_rd + 1; end
        end
    endtask

    task bus_write(input [7:0] a, input [31:0] d, output reg ok);
        reg [7:0] ack;
        begin
            send_byte(8'h57); send_byte(a);
            send_byte(d[31:24]); send_byte(d[23:16]); send_byte(d[15:8]); send_byte(d[7:0]);
            get_tx(ack, ok, CPB*40);
            if (ok && ack !== 8'h4B) ok = 0;
        end
    endtask

    task bus_read(input [7:0] a, output [31:0] d, output reg ok);
        reg [7:0] b0, b1, b2, b3; reg o0, o1, o2, o3;
        begin
            send_byte(8'h52); send_byte(a);
            get_tx(b0, o0, CPB*40); get_tx(b1, o1, CPB*40); get_tx(b2, o2, CPB*40); get_tx(b3, o3, CPB*40);
            d = {b0, b1, b2, b3}; ok = o0 & o1 & o2 & o3;
        end
    endtask

    genvar ginit;
    generate for (ginit = 0; ginit < 16; ginit = ginit + 1) begin : g_wave_init
        integer wi;
        initial begin
`ifdef WAVE_INIT
            for (wi = 0; wi < 256; wi = wi + 1)
                dut.u_top.u_seq.g_ch[ginit].bank[wi] = 16'd0;
`endif
        end
    end endgenerate

    reg okw, okr;
    reg [31:0] wave_val;
    initial begin
        rst_n = 0;
        ticks(40);
        rst_n = 1;
        ticks(40);
        bus_write(8'h1A, 32'd0, okw);
        monitor_on = 1;
        bus_read(8'h1B, wave_val, okr);
        ticks(CPB*20);
        monitor_on = 0;
        $display("WAVE_WRITE_OK %0d", okw);
        $display("WAVE_READ_OK %0d", okr);
        $display("WAVE_READ_VALUE %h", wave_val);
        $display("WAVE_X_CYCLES %0d", x_cycles);
`ifdef WAVE_INIT
        if (okw && okr && wave_val === 32'h00000000 && x_cycles == 0)
            $display("RESULT PASS");
        else
            $display("RESULT FAIL");
`else
        if (x_cycles > 0)
            $display("RESULT PASS");
        else
            $display("RESULT FAIL");
`endif
        $finish;
    end
endmodule
