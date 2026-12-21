// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// galactus255_board: pin-reduced board wrapper used for ECP5 place-and-route.
// Board of record: Radiona ULX3S, Lattice LFE5U-85F (A95/A101 ruling 6), 50 MHz
// target (A101 ruling 2; 100 MHz is not claimed for this design). ULX3S has no FMC
// connector: the DAC/ADC FMC card is a FUTURE adapter/custom-carrier item, not this
// board and not purchased. The 16 DAC and 16 ADC channels are time-division
// multiplexed onto one 16-bit bus each (channel index + strobe), as such a future
// card would present them. Logic inside galactus255_top is unchanged.
`default_nettype none
module galactus255_board (
    input  wire        clk,
    input  wire        rst,
    input  wire        bus_we,
    input  wire [7:0]  bus_addr,
    input  wire [31:0] bus_wdata,
    output reg  [31:0] bus_rdata,
    input  wire        op_chip_present,
    input  wire        op_pin_valid,
    input  wire        glitch_volt,
    input  wire        glitch_clk,
    input  wire        glitch_temp,
    input  wire        mesh_ok,
    input  wire        rx_valid,
    input  wire [7:0]  rx_data,
    input  wire        rx_last,
    input  wire        ml_dsa_auth_ok,   // upstream ML-DSA-87 verdict (A101 ruling 5)
    input  wire        verifier_ok,
    input  wire [7:0]  verifier_effects,
    input  wire        verifier_valid,
    input  wire        hb_tick,
    input  wire        sec_tick,
    output reg  [15:0] dac_bus,
    output reg  [3:0]  dac_ch,
    output reg         dac_strobe,
    input  wire [15:0] adc_bus,
    input  wire [3:0]  adc_ch,
    input  wire        adc_strobe,
    output wire [15:0] adc_trig,
    output wire        alert_irq,
    output wire        frozen_o,
    output wire        all_stop_o,
    output wire        zeroize_o
);
    // registered bus inputs / outputs (board-level timing isolation)
    reg        we_q; reg [7:0] addr_q; reg [31:0] wdata_q;
    wire [31:0] rdata;
    always @(posedge clk) begin we_q <= bus_we; addr_q <= bus_addr; wdata_q <= bus_wdata; bus_rdata <= rdata; end
    // ADC demultiplexer
    reg [255:0] adc_data; reg [15:0] adc_valid;
    always @(posedge clk) begin
        adc_valid <= 16'd0;
        if (adc_strobe) begin adc_data[adc_ch*16 +: 16] <= adc_bus; adc_valid[adc_ch] <= 1'b1; end
    end
    wire [255:0] dac_data; wire [15:0] dac_valid;
    galactus255_top u_top (
        .clk(clk), .rst(rst), .bus_we(we_q), .bus_addr(addr_q), .bus_wdata(wdata_q), .bus_rdata(rdata),
        .op_chip_present(op_chip_present), .op_pin_valid(op_pin_valid), .glitch_volt(glitch_volt),
        .glitch_clk(glitch_clk), .glitch_temp(glitch_temp), .mesh_ok(mesh_ok), .rx_valid(rx_valid),
        .rx_data(rx_data), .rx_last(rx_last), .ml_dsa_auth_ok(ml_dsa_auth_ok),
        .verifier_ok(verifier_ok), .verifier_effects(verifier_effects), .verifier_valid(verifier_valid),
        .hb_tick(hb_tick), .sec_tick(sec_tick),
        .dac_data(dac_data), .dac_valid(dac_valid), .adc_trig(adc_trig), .adc_data(adc_data),
        .adc_valid(adc_valid), .alert_irq(alert_irq), .frozen_o(frozen_o), .all_stop_o(all_stop_o),
        .zeroize_o(zeroize_o));
    // DAC TDM: one channel per clock, round robin
    reg [3:0] tdm;
    always @(posedge clk) begin
        if (rst) begin tdm <= 4'd0; dac_strobe <= 1'b0; dac_bus <= 16'd0; dac_ch <= 4'd0; end
        else begin
            tdm <= tdm + 4'd1;
            dac_bus <= dac_data[tdm*16 +: 16]; dac_ch <= tdm; dac_strobe <= dac_valid[tdm];
        end
    end
endmodule
`default_nettype wire
