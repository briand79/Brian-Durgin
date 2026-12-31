// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// galactus255_board: board wrapper for the Lattice ECP5-5G Evaluation Board (LFE5UM5G-85F-EVN,
// LFE5UM5G-85F-8BG381, CABGA381). Pins in constraints/ecp5_evn.lpf.
//   * 12 MHz FTDI clock (A10) -> EHXPLLL -> core clock (CORE_MHZ); GSRN button (G2) reset
//   * register bus over the FT2232H UART (P2/P3, needs R34/R35 0-ohm fitted) via uart_bus_bridge
//   * operator token SPI on PMOD J31; tamper / glitch sensors on J31 + J8
//   * Sol Lattice datagram byte port + status outputs on the Raspberry Pi header JP8
//   * DAC/ADC card: time-division-multiplexed 16-bit buses on the Versa headers J39/J40
//   * 8 status LEDs (active low)
// Boot entropy: free-running 128-bit LFSR, latched by the crypto block at the first SEAL.
// This is a PLACEHOLDER, not a TRNG (see FPGA_PROTOTYPE_WHITE_SHEET.md, honest gaps).
`default_nettype none
module galactus255_board #(
    parameter integer CORE_MHZ = 48,          // 48, 36 or 24 (VCO 576 MHz)
    parameter integer BAUD = 115200,
    parameter integer HB_PERIOD_S = 1
) (
    input  wire        clk12,
    input  wire        rst_n,
    input  wire        uart_rx,
    output wire        uart_tx,
    output wire [7:0]  led_n,
    // operator token (PMOD J31)
    output wire        tok_sclk,
    output wire        tok_mosi,
    input  wire        tok_miso,
    output wire        tok_cs_n,
    input  wire        tok_present,
    // sensors
    input  wire        glitch_volt,
    input  wire        glitch_clk,
    input  wire        glitch_temp,
    input  wire        mesh_ok,
    // Sol Lattice datagram port (RPi header)
    input  wire [7:0]  rx_data,
    input  wire        rx_valid,
    input  wire        rx_last,
    output wire        rx_busy,
    output wire        alert_irq,
    output wire        frozen_o,
    output wire        all_stop_o,
    output wire        zeroize_o,
    // DAC/ADC card (Versa headers)
    output reg  [15:0] dac_bus,
    output reg  [3:0]  dac_ch,
    output reg         dac_strobe,
    input  wire [15:0] adc_bus,
    input  wire [3:0]  adc_ch,
    input  wire        adc_strobe,
    output reg  [3:0]  trig_ch,
    output reg         trig_strobe
);
    // ---------------- clock / reset ----------------
    localparam integer FB_DIV = CORE_MHZ / 12;
    localparam integer OP_DIV = 576 / CORE_MHZ;
    (* keep = 1 *) wire clk;
    wire pll_lock;
`ifdef SYNTHESIS
`ifndef NO_PLL
`define G255_PLL
`endif
`endif
`ifdef G255_PLL               // ECP5 PLL in synthesis; NO_PLL = iCE40 fit check / simulation
    (* FREQUENCY_PIN_CLKI="12" *) (* FREQUENCY_PIN_CLKOP="48" *)
    EHXPLLL #(.PLLRST_ENA("DISABLED"), .INTFB_WAKE("DISABLED"), .STDBY_ENABLE("DISABLED"),
              .DPHASE_SOURCE("DISABLED"), .OUTDIVIDER_MUXA("DIVA"), .OUTDIVIDER_MUXB("DIVB"),
              .OUTDIVIDER_MUXC("DIVC"), .OUTDIVIDER_MUXD("DIVD"), .CLKI_DIV(1), .CLKOP_ENABLE("ENABLED"),
              .CLKOP_DIV(OP_DIV), .CLKOP_CPHASE(OP_DIV/2 - 1), .CLKOP_FPHASE(0), .FEEDBK_PATH("CLKOP"),
              .CLKFB_DIV(FB_DIV))
    u_pll (.RST(1'b0), .STDBY(1'b0), .CLKI(clk12), .CLKOP(clk), .CLKFB(clk), .CLKINTFB(),
           .PHASESEL0(1'b0), .PHASESEL1(1'b0), .PHASEDIR(1'b1), .PHASESTEP(1'b1), .PHASELOADREG(1'b1),
           .PLLWAKESYNC(1'b0), .ENCLKOP(1'b0), .LOCK(pll_lock));
`else
    assign clk = clk12; assign pll_lock = 1'b1;     // simulation: core runs on the input clock
`endif
    wire rst;
    cdc_reset_sync u_reset (.clk(clk), .rst_n(rst_n), .pll_lock(pll_lock), .rst(rst));
    // ---------------- synchronisers for asynchronous inputs ----------------
    wire s_gv, s_gc, s_gt, s_mesh, s_miso, s_tp;
    cdc_sync_3ff #(.INIT(1'b0)) u_gv (.clk(clk), .rst(rst), .din(glitch_volt), .dout(s_gv));
    cdc_sync_3ff #(.INIT(1'b0)) u_gc (.clk(clk), .rst(rst), .din(glitch_clk), .dout(s_gc));
    cdc_sync_3ff #(.INIT(1'b0)) u_gt (.clk(clk), .rst(rst), .din(glitch_temp), .dout(s_gt));
    cdc_sync_3ff #(.INIT(1'b1)) u_mesh (.clk(clk), .rst(rst), .din(mesh_ok), .dout(s_mesh));
    cdc_sync_3ff #(.INIT(1'b0)) u_miso (.clk(clk), .rst(rst), .din(tok_miso), .dout(s_miso));
    cdc_sync_3ff #(.INIT(1'b0)) u_tp (.clk(clk), .rst(rst), .din(tok_present), .dout(s_tp));
    wire [7:0] rxd_q; wire rxv_q, rxl_q;
    cdc_strobe_capture #(.WIDTH(9), .STAGES(3)) u_sol_capture (
        .clk(clk), .rst(rst), .data_in({rx_last, rx_data}), .strobe_in(rx_valid),
        .data_out({rxl_q, rxd_q}), .valid_out(rxv_q));
    // ---------------- ticks ----------------
    localparam integer CLK_HZ = CORE_MHZ * 1000000;
    reg [31:0] sec_cnt; reg sec_tick; reg [7:0] hb_cnt; reg hb_tick;
    always @(posedge clk) begin
        sec_tick <= 1'b0; hb_tick <= 1'b0;
        if (rst) begin sec_cnt <= 0; hb_cnt <= 0; end
        else if (sec_cnt == CLK_HZ - 1) begin
            sec_cnt <= 0; sec_tick <= 1'b1;
            if (hb_cnt == HB_PERIOD_S - 1) begin hb_cnt <= 0; hb_tick <= 1'b1; end else hb_cnt <= hb_cnt + 8'd1;
        end else sec_cnt <= sec_cnt + 32'd1;
    end
    // ---------------- entropy placeholder (NOT a TRNG) ----------------
    wire uart_rx_sync;
    reg [127:0] lfsr;
    always @(posedge clk) if (rst) lfsr <= 128'h9E3779B97F4A7C15F39CC0605CEDC834; else
        lfsr <= {lfsr[126:0], lfsr[127] ^ lfsr[125] ^ lfsr[100] ^ lfsr[98] ^ uart_rx_sync};
    // ---------------- UART register bus ----------------
    wire bus_we; wire [7:0] bus_addr; wire [31:0] bus_wdata, bus_rdata; wire uart_act;
    reg [31:0] rdata_q; always @(posedge clk) rdata_q <= bus_rdata;
    uart_bus_bridge #(.CLKS_PER_BIT(CLK_HZ / BAUD)) u_uart (.clk(clk), .rst(rst), .uart_rx(uart_rx), .uart_tx(uart_tx),
        .bus_we(bus_we), .bus_addr(bus_addr), .bus_wdata(bus_wdata), .bus_rdata(rdata_q), .rx_activity(uart_act), .uart_rx_sync(uart_rx_sync));
    // ADC demultiplexer
    reg [255:0] adc_data; reg [15:0] adc_valid;
    wire [15:0] adc_bus_q; wire [3:0] adc_ch_q; wire adc_strobe_q;
    cdc_strobe_capture #(.WIDTH(20), .STAGES(2)) u_adc_capture (
        .clk(clk), .rst(rst), .data_in({adc_ch, adc_bus}), .strobe_in(adc_strobe),
        .data_out({adc_ch_q, adc_bus_q}), .valid_out(adc_strobe_q));
    always @(posedge clk) begin
        adc_valid <= 16'd0;
        if (!rst && adc_strobe_q) begin adc_data[adc_ch_q*16 +: 16] <= adc_bus_q; adc_valid[adc_ch_q] <= 1'b1; end
    end
    wire [255:0] dac_data; wire [15:0] dac_valid, adc_trig;
    wire crypto_busy, sealed, locked, frozen, allstop, zeroize;
    galactus255_top #(.SENSORS_SYNCED(1), .SPI_DIV(6)) u_top (
        .clk(clk), .rst(rst), .bus_we(bus_we), .bus_addr(bus_addr), .bus_wdata(bus_wdata), .bus_rdata(bus_rdata),
        .tok_present(s_tp), .tok_sclk(tok_sclk), .tok_mosi(tok_mosi), .tok_cs_n(tok_cs_n), .tok_miso(s_miso),
        .entropy_in(lfsr), .glitch_volt(s_gv), .glitch_clk(s_gc), .glitch_temp(s_gt), .mesh_ok(s_mesh),
        .rx_valid(rxv_q), .rx_data(rxd_q), .rx_last(rxl_q), .rx_busy(rx_busy), .hb_tick(hb_tick), .sec_tick(sec_tick),
        .dac_data(dac_data), .dac_valid(dac_valid), .adc_trig(adc_trig), .adc_data(adc_data), .adc_valid(adc_valid),
        .alert_irq(alert_irq), .frozen_o(frozen), .all_stop_o(allstop), .zeroize_o(zeroize),
        .crypto_busy(crypto_busy), .sealed_o(sealed), .locked_o(locked));
    assign frozen_o = frozen; assign all_stop_o = allstop; assign zeroize_o = zeroize;
    // DAC + trigger TDM: one channel per clock, round robin
    reg [3:0] tdm;
    always @(posedge clk) begin
        if (rst) begin tdm <= 4'd0; dac_strobe <= 1'b0; dac_bus <= 16'd0; dac_ch <= 4'd0; trig_ch <= 4'd0; trig_strobe <= 1'b0; end
        else begin
            tdm <= tdm + 4'd1;
            dac_bus <= dac_data[tdm*16 +: 16]; dac_ch <= tdm; dac_strobe <= dac_valid[tdm];
            trig_ch <= tdm; trig_strobe <= adc_trig[tdm];
        end
    end
    // LEDs (active low): 0 alive, 1 sealed, 2 locked, 3 frozen, 4 all-stop, 5 zeroize latch, 6 crypto busy, 7 UART activity
    reg [23:0] alive; reg zlatch; reg [19:0] act_st;
    always @(posedge clk) begin
        alive <= alive + 24'd1; if (rst) zlatch <= 1'b0; else if (zeroize) zlatch <= 1'b1;
        if (uart_act) act_st <= 20'hFFFFF; else if (act_st != 0) act_st <= act_st - 20'd1;
    end
    assign led_n = ~{act_st != 20'd0, crypto_busy, zlatch, allstop, frozen, locked, sealed, alive[23]};
endmodule
`default_nettype wire
