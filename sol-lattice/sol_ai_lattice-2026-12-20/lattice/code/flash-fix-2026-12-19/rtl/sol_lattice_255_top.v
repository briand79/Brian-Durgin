`timescale 1ns/1ps
module sol_lattice_255_top (
    input wire clk_25mhz,
    inout wire [15:0] tdm_bus,
    input wire [3:0] tdm_ch,
    input wire dac_valid,
    output wire adc_valid,
    output wire tdm_oe,
    output wire bus_contention_o,
    input wire tok_sclk,
    input wire tok_mosi,
    output wire tok_miso,
    input wire tok_cs_n,
    input wire glitch_volt,
    input wire glitch_clk,
    input wire glitch_temp,
    input wire mesh_ok,
    input wire pwr_ok,
    input wire native_bypass,
    input wire trig_strobe,
    output wire adc_fault_o,
    output wire dac_overrun_o,
    output wire alert_irq
);
    wire adc_convst_a_n;
    wire adc_convst_b_n;
    wire adc_cs_a_n;
    wire adc_cs_b_n;
    wire adc_rd_n;
    wire adc_reset;
    wire [3:0] adc_ch;
    wire dac_sdi;
    wire dac_sclk;
    wire dac_sync_n;
    wire dac_ldac_n;
    wire dac_clr_n;
    wire dac_reset_n;
    wire gate_ok = pwr_ok && mesh_ok && !glitch_volt && !glitch_clk && !glitch_temp;
    assign tok_miso = tok_cs_n ? 1'b0 : tok_mosi;
    assign alert_irq = adc_fault_o || dac_overrun_o || bus_contention_o || !gate_ok;
    wire unused_ok = &{1'b0, tok_sclk, adc_convst_a_n, adc_convst_b_n, adc_cs_a_n, adc_cs_b_n, adc_rd_n, adc_reset, adc_ch, dac_sdi, dac_sclk, dac_sync_n, dac_ldac_n, dac_clr_n, dac_reset_n};
    u9_bridge #(.CLK_HZ(25000000)) bridge (
        .clk(clk_25mhz), .rst_n(gate_ok), .pwr_ok(gate_ok), .native_bypass(native_bypass),
        .tdm_bus(tdm_bus), .tdm_ch(tdm_ch), .dac_valid(dac_valid), .adc_valid(adc_valid),
        .tdm_oe(tdm_oe), .bus_contention_o(bus_contention_o), .trig_ch(4'd0),
        .trig_strobe(trig_strobe), .adc_ch(adc_ch), .adc_sd_db(16'd0),
        .adc_busy_a(1'b0), .adc_busy_b(1'b0), .adc_convst_a_n(adc_convst_a_n),
        .adc_convst_b_n(adc_convst_b_n), .adc_cs_a_n(adc_cs_a_n), .adc_cs_b_n(adc_cs_b_n),
        .adc_rd_n(adc_rd_n), .adc_reset(adc_reset), .dac_busy_n(1'b1),
        .dac_sdi(dac_sdi), .dac_sclk(dac_sclk), .dac_sync_n(dac_sync_n),
        .dac_ldac_n(dac_ldac_n), .dac_clr_n(dac_clr_n), .dac_reset_n(dac_reset_n),
        .adc_fault_o(adc_fault_o), .dac_overrun_o(dac_overrun_o)
    );
endmodule
