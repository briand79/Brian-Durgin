// galactus255_board_eth: Galactus-255 board wrapper adding an RMII Ethernet receive path.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
// Simulation + synthesis prototype only; no physical Ethernet PHY board has been flashed.
//
// eth_select = 0: the raw parallel Sol Lattice pins rx_data/rx_valid/rx_last feed the board
//                 exactly as in galactus255_board (existing pin compatibility preserved).
// eth_select = 1: validated Sol Lattice envelopes extracted by sol_lattice_eth_udp_rx from
//                 RMII Ethernet II / IPv4 / UDP-50255 frames feed the board instead.
// The Ethernet core runs in the 50 MHz rmii_clk domain and replays one byte per clock, which is
// faster than the board's strobe-capture synchroniser can follow, so accepted bytes are queued
// in a FIFO and re-issued as slow strobes (valid high 63 rmii_clk = 1.26 us, low 64 rmii_clk, data held
// stable across the strobe) before they reach the board pins.
`timescale 1ns/1ps
`default_nettype none
module galactus255_board_eth #(
    parameter integer CORE_MHZ = 48,
    parameter integer BAUD = 115200,
    parameter integer HB_PERIOD_S = 1
) (
    input  wire        clk12,
    input  wire        rst_n,
    input  wire        uart_rx,
    output wire        uart_tx,
    output wire [7:0]  led_n,
    output wire        tok_sclk,
    output wire        tok_mosi,
    input  wire        tok_miso,
    output wire        tok_cs_n,
    input  wire        tok_present,
    input  wire        glitch_volt,
    input  wire        glitch_clk,
    input  wire        glitch_temp,
    input  wire        mesh_ok,
    input  wire [7:0]  rx_data,
    input  wire        rx_valid,
    input  wire        rx_last,
    output wire        rx_busy,
    output wire        alert_irq,
    output wire        frozen_o,
    output wire        all_stop_o,
    output wire        zeroize_o,
    output wire [15:0] dac_bus,
    output wire [3:0]  dac_ch,
    output wire        dac_strobe,
    input  wire [15:0] adc_bus,
    input  wire [3:0]  adc_ch,
    input  wire        adc_strobe,
    output wire [3:0]  trig_ch,
    output wire        trig_strobe,
    // RMII Ethernet receive (external 100BASE-TX PHY, 50 MHz reference)
    input  wire        rmii_clk,
    input  wire        rmii_crs_dv,
    input  wire [1:0]  rmii_rxd,
    input  wire        eth_select,
    output wire [31:0] eth_frames_ok,
    output wire [31:0] eth_frames_bad_crc,
    output wire [31:0] eth_frames_bad_ip,
    output wire [31:0] eth_frames_bad_port,
    output wire [31:0] eth_sol0_dropped,
    output wire [15:0] eth_fifo_drops
);
    wire [7:0] e_data;
    wire       e_valid, e_last;
    wire [31:0] e_other, e_ovf;
    reg  [2:0] rst_sr = 3'b111;
    always @(posedge rmii_clk or negedge rst_n)
        if (!rst_n) rst_sr <= 3'b111; else rst_sr <= {rst_sr[1:0], 1'b0};
    wire e_rst = rst_sr[2];

    sol_lattice_eth_udp_rx u_eth (
        .rmii_clk(rmii_clk), .rst(e_rst), .rmii_crs_dv(rmii_crs_dv), .rmii_rxd(rmii_rxd),
        .env_rx_data(e_data), .env_rx_valid(e_valid), .env_rx_last(e_last),
        .rx_frames_ok(eth_frames_ok), .rx_frames_bad_crc(eth_frames_bad_crc),
        .rx_frames_bad_ip(eth_frames_bad_ip), .rx_frames_bad_port(eth_frames_bad_port),
        .rx_sol0_dropped(eth_sol0_dropped), .rx_frames_dropped_other(e_other),
        .rx_frames_overflow(e_ovf));

    wire q_empty, q_full;
    reg [7:0] pace;
    reg [7:0] p_data;
    reg       p_last, p_valid;
    reg       busy_s1, busy_s2;
    wire q_pop = !e_rst && (pace == 8'd0) && !q_empty && !busy_s2;
    wire [8:0] q_dout;
    sync_fifo #(.W(9), .DL2(12)) u_q (
        .clk(rmii_clk), .rst(e_rst),
        .push(e_valid && !q_full), .din({e_last, e_data}),
        .pop(q_pop), .dout(q_dout), .empty(q_empty), .full(q_full),
        .drops(eth_fifo_drops), .level());

    always @(posedge rmii_clk) begin
        busy_s1 <= rx_busy; busy_s2 <= busy_s1;
        if (e_rst) begin
            pace <= 4'd0; p_data <= 8'd0; p_last <= 1'b0; p_valid <= 1'b0;
        end else begin
            if (pace != 4'd0) pace <= pace - 4'd1;
            if (pace == 8'd65) p_valid <= 1'b0;
            if (q_pop) begin
                p_data  <= q_dout[7:0];
                p_last  <= q_dout[8];
                p_valid <= 1'b1;
                pace    <= 8'd127;
            end
        end
    end

    reg sel_s1, sel_s2;
    always @(posedge rmii_clk) begin sel_s1 <= eth_select; sel_s2 <= sel_s1; end

    wire [7:0] b_rx_data  = sel_s2 ? p_data  : rx_data;
    wire       b_rx_valid = sel_s2 ? p_valid : rx_valid;
    wire       b_rx_last  = sel_s2 ? p_last  : rx_last;

    galactus255_board #(.CORE_MHZ(CORE_MHZ), .BAUD(BAUD), .HB_PERIOD_S(HB_PERIOD_S)) u_board (
        .clk12(clk12), .rst_n(rst_n), .uart_rx(uart_rx), .uart_tx(uart_tx), .led_n(led_n),
        .tok_sclk(tok_sclk), .tok_mosi(tok_mosi), .tok_miso(tok_miso), .tok_cs_n(tok_cs_n), .tok_present(tok_present),
        .glitch_volt(glitch_volt), .glitch_clk(glitch_clk), .glitch_temp(glitch_temp), .mesh_ok(mesh_ok),
        .rx_data(b_rx_data), .rx_valid(b_rx_valid), .rx_last(b_rx_last), .rx_busy(rx_busy),
        .alert_irq(alert_irq), .frozen_o(frozen_o), .all_stop_o(all_stop_o), .zeroize_o(zeroize_o),
        .dac_bus(dac_bus), .dac_ch(dac_ch), .dac_strobe(dac_strobe),
        .adc_bus(adc_bus), .adc_ch(adc_ch), .adc_strobe(adc_strobe),
        .trig_ch(trig_ch), .trig_strobe(trig_strobe));
    wire _unused = &{1'b0, e_other, e_ovf, q_full};
endmodule
`default_nettype wire
