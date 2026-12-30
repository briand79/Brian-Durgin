`timescale 1ns/1ps
module tb_gate_short_cycle;
    localparam real CLK12_HALF = 41.666667;
    localparam real CORE_HALF = 10.416667;
    reg clk12 = 1'b0;
    reg core = 1'b0;
    reg rst_n = 1'b0;
    reg urx = 1'b1;
    reg tokp = 1'b1;
    reg miso = 1'b0;
    reg gv = 1'b0;
    reg gc = 1'b0;
    reg gt = 1'b0;
    reg mesh = 1'b1;
    reg rxv = 1'b0;
    reg rxl = 1'b0;
    reg adcs = 1'b0;
    reg [7:0] rxd = 8'h0;
    reg [15:0] adcb = 16'h0;
    reg [3:0] adcc = 4'h0;
    wire utx, sclk, mosi, csn, rxb, airq, fz, as, zo, dacs, trigs;
    wire [7:0] led_n;
    wire [15:0] dacb;
    wire [3:0] dacc, trigc;
    galactus255_board dut(.clk12(clk12), .rst_n(rst_n), .uart_rx(urx), .uart_tx(utx), .led_n(led_n),
        .tok_sclk(sclk), .tok_mosi(mosi), .tok_miso(miso), .tok_cs_n(csn), .tok_present(tokp),
        .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt), .mesh_ok(mesh), .rx_data(rxd), .rx_valid(rxv),
        .rx_last(rxl), .rx_busy(rxb), .alert_irq(airq), .frozen_o(fz), .all_stop_o(as), .zeroize_o(zo),
        .dac_bus(dacb), .dac_ch(dacc), .dac_strobe(dacs), .adc_bus(adcb), .adc_ch(adcc), .adc_strobe(adcs),
        .trig_ch(trigc), .trig_strobe(trigs));
`ifdef GATE
    always #(CLK12_HALF) clk12 = ~clk12;
    always #(CORE_HALF) core = ~core;
    initial begin
        force dut.\u_top.u_aead_rx.clk  = core;
        force dut.\u_reset.pll_lock  = 1'b1;
    end
`else
    always #(CORE_HALF) clk12 = ~clk12;
    always #(CORE_HALF) core = ~core;
`endif
    integer fd;
    integer pass = 0;
    integer fail = 0;
    integer cycles = 0;
    always @(posedge core) cycles = cycles + 1;
    task sample(input [8*40-1:0] tag);
        begin
            $fwrite(fd, "SAMPLE %0s cycle=%0d t=%0t uart_tx=%b led_n=%b cs_n=%b sclk=%b alert=%b frozen=%b all_stop=%b zeroize=%b rx_busy=%b\n",
                tag, cycles, $realtime, utx, led_n, csn, sclk, airq, fz, as, zo, rxb);
            $fflush(fd);
        end
    endtask
    task chk(input c, input [8*80-1:0] name);
        begin
            if (c === 1'b1) begin
                pass = pass + 1;
                $display("PASS %0s", name);
                $fwrite(fd, "PASS %0s\n", name);
            end else begin
                fail = fail + 1;
                $display("FAIL %0s", name);
                $fwrite(fd, "FAIL %0s\n", name);
            end
            $fflush(fd);
        end
    endtask
    initial begin
        fd = $fopen("trace_short.txt", "w");
        rst_n = 1'b0;
        repeat (10) @(posedge core);
        sample("in_reset");
        chk(as === 1'b0, "in reset: all-stop not asserted");
        rst_n = 1'b1;
        repeat (40) @(posedge core);
        sample("after_reset_release");
        chk(utx === 1'b1, "reset release: uart_tx idle high");
        chk(as === 1'b0 && fz === 1'b0, "reset release: no all-stop, not frozen");
        chk(csn === 1'b1 && sclk === 1'b0, "reset release: operator-token SPI idle");
        @(negedge core);
        adcb = 16'hBEEF;
        adcc = 4'd5;
        adcs = 1'b1;
        @(negedge core);
        adcs = 1'b0;
        repeat (8) @(negedge core);
        sample("after_adc_strobe");
        @(negedge core);
        mesh = 1'b0;
        repeat (40) @(posedge core);
        sample("after_tamper_mesh_break");
        chk(as === 1'b1 && fz === 1'b1, "tamper mesh pin: all-stop and frozen latched");
        chk(led_n[4] === 1'b0, "tamper mesh pin: all-stop LED on (active-low)");
        mesh = 1'b1;
        repeat (40) @(posedge core);
        sample("after_mesh_restored");
        chk(as === 1'b1, "tamper latch holds all-stop after mesh restored");
        $display("CYCLES %0d", cycles);
        $fwrite(fd, "CYCLES %0d\n", cycles);
        $display("RESULT tb_gate_short_cycle pass=%0d fail=%0d", pass, fail);
        $fwrite(fd, "RESULT tb_gate_short_cycle pass=%0d fail=%0d\n", pass, fail);
        $fclose(fd);
        $finish;
    end
    initial begin
        repeat (2000) @(posedge core);
        $display("TIMEOUT at 2000 core cycles");
        $finish;
    end
endmodule
