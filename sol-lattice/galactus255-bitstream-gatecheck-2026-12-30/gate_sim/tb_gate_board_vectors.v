`timescale 1ns/1ps
module tb_gate_board_vectors;
    localparam real CLK12_HALF = 41.666667;
    localparam real CORE_HALF = 10.416667;
    localparam real BIT_NS = 8687.5;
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
    reg [7:0] rb;
    reg [31:0] word;
    reg [31:0] status_after_sol0;
    task sample(input [8*40-1:0] tag);
        begin
            $fwrite(fd, "SAMPLE %0s t=%0t uart_tx=%b led_n=%b cs_n=%b sclk=%b alert=%b frozen=%b all_stop=%b zeroize=%b rx_busy=%b\n",
                tag, $realtime, utx, led_n, csn, sclk, airq, fz, as, zo, rxb);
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
        end
    endtask
    task utx_byte(input [7:0] b);
        integer k;
        begin
            urx = 1'b0;
            #(BIT_NS);
            for (k = 0; k < 8; k = k + 1) begin
                urx = b[k];
                #(BIT_NS);
            end
            urx = 1'b1;
            #(BIT_NS * 2);
        end
    endtask
    task urx_byte(output [7:0] b);
        integer k;
        begin
            @(negedge utx);
            #(BIT_NS + BIT_NS / 2.0);
            for (k = 0; k < 8; k = k + 1) begin
                b[k] = utx;
                #(BIT_NS);
            end
        end
    endtask
    task bus_read(input [7:0] a, output [31:0] d);
        begin
            fork
                begin
                    utx_byte(8'h52);
                    utx_byte(a);
                end
                begin
                    urx_byte(d[31:24]);
                    urx_byte(d[23:16]);
                    urx_byte(d[15:8]);
                    urx_byte(d[7:0]);
                end
            join
        end
    endtask
    task bus_write(input [7:0] a, input [31:0] d);
        begin
            fork
                begin
                    utx_byte(8'h57);
                    utx_byte(a);
                    utx_byte(d[31:24]);
                    utx_byte(d[23:16]);
                    utx_byte(d[15:8]);
                    utx_byte(d[7:0]);
                end
                urx_byte(rb);
            join
        end
    endtask
    initial begin
        fd = $fopen("trace_out.txt", "w");
        rst_n = 1'b0;
        #(CORE_HALF * 2 * 10);
        rst_n = 1'b1;
        #(CORE_HALF * 2 * 40);
        sample("after_reset_release");
        chk(utx === 1'b1, "reset release: uart_tx idle high");
        chk(rst_n === 1'b1, "reset release: rst_n high");
        chk(as === 1'b0 && fz === 1'b0, "reset release: no all-stop, not frozen");
        bus_read(8'h00, word);
        sample("after_read_id");
        $fwrite(fd, "VALUE id=%h\n", word);
        chk(word == 32'h47323535, "UART bridge: read ID register = 'G255'");
        bus_read(8'h01, word);
        $fwrite(fd, "VALUE version=%h\n", word);
        chk(word == 32'h00020000, "UART bridge: read VERSION = 2.0");
        bus_write(8'h55, 32'h000186A0);
        $fwrite(fd, "VALUE write_ack=%h\n", rb);
        chk(rb == 8'h4B, "UART bridge: write acknowledged ('K')");
        bus_read(8'h55, word);
        $fwrite(fd, "VALUE now_s=%h\n", word);
        chk(word == 32'h000186A0, "UART bridge: NOW_S write read back");
        bus_read(8'h02, word);
        $fwrite(fd, "VALUE node_default=%h\n", word);
        chk(word == 32'd250, "node address default 250");
        bus_write(8'h02, 32'd0);
        bus_read(8'h02, word);
        $fwrite(fd, "VALUE node_after_sol0=%h\n", word);
        chk(word == 32'd250, "Sol 0 refusal: node address 0 write refused, stays 250");
        bus_read(8'h03, status_after_sol0);
        $fwrite(fd, "VALUE status_after_sol0=%h\n", status_after_sol0);
        chk(status_after_sol0[9] === 1'b1, "Sol 0 refusal: cfg_refused sticky flag set");
        chk(led_n[1] && led_n[3] && led_n[4], "LEDs: not sealed, not frozen, no all-stop (active-low)");
        chk(csn && !sclk, "operator-token SPI idle (cs_n high, sclk low)");
        @(negedge core);
        adcb = 16'hBEEF;
        adcc = 4'd5;
        adcs = 1'b1;
        @(negedge core);
        adcs = 1'b0;
        repeat (8) @(negedge core);
        sample("after_adc");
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
        $display("RESULT tb_gate_board_vectors pass=%0d fail=%0d", pass, fail);
        $fwrite(fd, "RESULT tb_gate_board_vectors pass=%0d fail=%0d\n", pass, fail);
        $fclose(fd);
        $finish;
    end
    initial begin
        #(BIT_NS * 4000);
        $display("TIMEOUT");
        $finish;
    end
endmodule
