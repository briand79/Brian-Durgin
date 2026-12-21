`timescale 1ns/1ps

module sol_lattice_255_ulx3s_top (
    input  wire        clk_25mhz,
    inout  wire [15:0] tdm_bus,
    input  wire [3:0]  tdm_ch,
    input  wire        dac_valid,
    output wire        adc_valid,
    output wire        tdm_oe,
    output wire        bus_contention_o,
    input  wire        tok_sclk,
    input  wire        tok_mosi,
    output wire        tok_miso,
    input  wire        tok_cs_n,
    input  wire        glitch_volt,
    input  wire        glitch_clk,
    input  wire        glitch_temp,
    input  wire        mesh_ok,
    input  wire        pwr_ok,
    input  wire        native_bypass,
    input  wire        trig_strobe,
    output wire        adc_fault_o,
    output wire        dac_overrun_o,
    output wire        alert_irq
);
    wire [3:0] adc_ch_unused;
    wire adc_convst_a_n_u, adc_convst_b_n_u, adc_cs_a_n_u, adc_cs_b_n_u;
    wire adc_rd_n_u, adc_reset_u;
    wire dac_sdi_u, dac_sclk_u, dac_sync_n_u, dac_ldac_n_u;
    wire dac_clr_n_u, dac_reset_n_u;
    wire route_allow_u, loopback_allow_u, quorum_ok_u, tamper_u;
    wire zeroize_active_u, zeroized_u, tok_frame_error_u;
    wire [3:0] deny_reason_u, top_viol_law_u;
    wire [2:0] band_u;
    wire [7:0] sec_state_u;

    sol_lattice_255_top top_i (
        .clk_25mhz(clk_25mhz), .tdm_bus(tdm_bus), .tdm_ch(tdm_ch),
        .dac_valid(dac_valid), .adc_valid(adc_valid), .tdm_oe(tdm_oe),
        .bus_contention_o(bus_contention_o),
        .tok_sclk(tok_sclk), .tok_mosi(tok_mosi), .tok_miso(tok_miso),
        .tok_cs_n(tok_cs_n), .glitch_volt(glitch_volt),
        .glitch_clk(glitch_clk), .glitch_temp(glitch_temp),
        .mesh_ok(mesh_ok), .pwr_ok(pwr_ok),
        .native_bypass(native_bypass), .trig_strobe(trig_strobe),
        .adc_fault_o(adc_fault_o), .dac_overrun_o(dac_overrun_o),
        .alert_irq(alert_irq),
        .adc_sd_db(16'd0), .adc_busy_a(1'b0), .adc_busy_b(1'b0),
        .adc_ch(adc_ch_unused), .adc_convst_a_n(adc_convst_a_n_u),
        .adc_convst_b_n(adc_convst_b_n_u), .adc_cs_a_n(adc_cs_a_n_u),
        .adc_cs_b_n(adc_cs_b_n_u), .adc_rd_n(adc_rd_n_u),
        .adc_reset(adc_reset_u),
        .dac_busy_n(1'b1), .dac_sdi(dac_sdi_u), .dac_sclk(dac_sclk_u),
        .dac_sync_n(dac_sync_n_u), .dac_ldac_n(dac_ldac_n_u),
        .dac_clr_n(dac_clr_n_u), .dac_reset_n(dac_reset_n_u),
        .rst_n_async(1'b1), .all_stop(1'b0), .zeroize_req(1'b0),
        .act_in(9'd0), .law_viol_in(9'd0), .action_law_in(4'd0),
        .sig_ok(1'b0), .congress_auth(1'b0), .critical_in(1'b0),
        .read_only_in(1'b0), .loopback_req_in(1'b0),
        .votes(11'd0), .votes_n(11'h7FF), .votes_par(1'b0),
        .trig_ch(4'd0),
        .route_allow_o(route_allow_u),
        .loopback_allow_o(loopback_allow_u),
        .deny_reason_o(deny_reason_u), .top_viol_law_o(top_viol_law_u),
        .band_o(band_u), .quorum_ok_o(quorum_ok_u), .tamper_o(tamper_u),
        .zeroize_active_o(zeroize_active_u), .zeroized_o(zeroized_u),
        .sec_state_o(sec_state_u), .tok_frame_error_o(tok_frame_error_u)
    );

    wire unused_ok = &{1'b0, adc_ch_unused, adc_convst_a_n_u,
        adc_convst_b_n_u, adc_cs_a_n_u, adc_cs_b_n_u, adc_rd_n_u,
        adc_reset_u, dac_sdi_u, dac_sclk_u, dac_sync_n_u, dac_ldac_n_u,
        dac_clr_n_u, dac_reset_n_u, route_allow_u, loopback_allow_u,
        quorum_ok_u, tamper_u, zeroize_active_u, zeroized_u,
        tok_frame_error_u, deny_reason_u, top_viol_law_u, band_u,
        sec_state_u};
endmodule
