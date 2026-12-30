`timescale 1ns/1ps
// Board-wrapper smoke bench: UART register bridge, LEDs, token SPI idle levels, DAC/trigger TDM,
// ADC demux path. Simulation runs the core directly on clk12 (PLL only under SYNTHESIS).
module tb_galactus255_board;
    reg clk=0, rst_n=0; always #5 clk=~clk;
    localparam integer CPB = 12;
    reg urx=1, tokp=1, miso=0, gv=0, gc=0, gt=0, mesh=1, rxv=0, rxl=0, adcs=0; reg [7:0] rxd=0; reg [15:0] adcb=0; reg [3:0] adcc=0;
    wire utx, sclk, mosi, csn, rxb, airq, fz, as, zo, dacs, trigs; wire [7:0] led_n; wire [15:0] dacb; wire [3:0] dacc, trigc;
    galactus255_board #(.CORE_MHZ(48), .BAUD(4000000)) dut(.clk12(clk),.rst_n(rst_n),.uart_rx(urx),.uart_tx(utx),.led_n(led_n),
        .tok_sclk(sclk),.tok_mosi(mosi),.tok_miso(miso),.tok_cs_n(csn),.tok_present(tokp),.glitch_volt(gv),.glitch_clk(gc),
        .glitch_temp(gt),.mesh_ok(mesh),.rx_data(rxd),.rx_valid(rxv),.rx_last(rxl),.rx_busy(rxb),.alert_irq(airq),.frozen_o(fz),
        .all_stop_o(as),.zeroize_o(zo),.dac_bus(dacb),.dac_ch(dacc),.dac_strobe(dacs),.adc_bus(adcb),.adc_ch(adcc),.adc_strobe(adcs),
        .trig_ch(trigc),.trig_strobe(trigs));
    integer pass=0, fail=0, i; reg [7:0] rb; reg [31:0] word;
    task chk(input c, input [8*72-1:0] name); begin if (c===1'b1) begin pass=pass+1; $display("PASS %0s", name); end else begin fail=fail+1; $display("FAIL %0s", name); end end endtask
    task utx_byte(input [7:0] b); integer k; begin
        urx = 0; repeat(CPB) @(posedge clk);
        for (k=0;k<8;k=k+1) begin urx = b[k]; repeat(CPB) @(posedge clk); end
        urx = 1; repeat(CPB*2) @(posedge clk); end endtask
    task urx_byte(output [7:0] b); integer k; begin
        @(negedge utx); repeat(CPB + CPB/2) @(posedge clk);
        for (k=0;k<8;k=k+1) begin b[k] = utx; repeat(CPB) @(posedge clk); end end endtask
    task bus_read(input [7:0] a, output [31:0] d); begin
        fork begin utx_byte(8'h52); utx_byte(a); end
             begin urx_byte(d[31:24]); urx_byte(d[23:16]); urx_byte(d[15:8]); urx_byte(d[7:0]); end join end endtask
    task bus_write(input [7:0] a, input [31:0] d); begin
        fork begin utx_byte(8'h57); utx_byte(a); utx_byte(d[31:24]); utx_byte(d[23:16]); utx_byte(d[15:8]); utx_byte(d[7:0]); end
             urx_byte(rb); join end endtask
    initial begin
        repeat(10) @(posedge clk); rst_n = 1; repeat(20) @(posedge clk);
        bus_read(8'h00, word); chk(word == 32'h47323535, "UART bridge: read ID register = 'G255'");
        bus_read(8'h01, word); chk(word == 32'h00020000, "UART bridge: read VERSION = 2.0");
        bus_write(8'h55, 32'h0001_86A0); chk(rb == 8'h4B, "UART bridge: write acknowledged ('K')");
        bus_read(8'h55, word); chk(word == 32'h0001_86A0, "UART bridge: NOW_S write read back");
        chk(led_n[1] && led_n[3] && led_n[4], "LEDs: not sealed, not frozen, no all-stop (active-low)");
        chk(csn && !sclk, "operator-token SPI idle (cs_n high, sclk low)");
        @(negedge clk); adcb = 16'hBEEF; adcc = 4'd5; adcs = 1; @(negedge clk); adcs = 0; repeat(4) @(negedge clk);
        chk(dut.adc_data[5*16 +: 16] == 16'hBEEF, "ADC TDM demux: channel 5 sample captured");
        @(negedge clk) mesh = 0; repeat(20) @(posedge clk);
        chk(as && fz && !led_n[4], "tamper mesh pin: all-stop output + LED");
        $display("RESULT tb_galactus255_board pass=%0d fail=%0d", pass, fail);
        $finish;
    end
endmodule
