`timescale 1ns/1ps

module sol_lattice_255_top (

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
    output wire        alert_irq,

    input  wire [15:0] adc_sd_db,
    input  wire        adc_busy_a,
    input  wire        adc_busy_b,
    output wire [3:0]  adc_ch,
    output wire        adc_convst_a_n,
    output wire        adc_convst_b_n,
    output wire        adc_cs_a_n,
    output wire        adc_cs_b_n,
    output wire        adc_rd_n,
    output wire        adc_reset,

    input  wire        dac_busy_n,
    output wire        dac_sdi,
    output wire        dac_sclk,
    output wire        dac_sync_n,
    output wire        dac_ldac_n,
    output wire        dac_clr_n,
    output wire        dac_reset_n,

    input  wire        rst_n_async,
    input  wire        all_stop,
    input  wire        zeroize_req,
    input  wire [8:0]  act_in,
    input  wire [8:0]  law_viol_in,
    input  wire [3:0]  action_law_in,
    input  wire        sig_ok,
    input  wire        congress_auth,
    input  wire        critical_in,
    input  wire        read_only_in,
    input  wire        loopback_req_in,
    input  wire [10:0] votes,
    input  wire [10:0] votes_n,
    input  wire        votes_par,
    input  wire [3:0]  trig_ch,

    output wire        route_allow_o,
    output wire        loopback_allow_o,
    output wire [3:0]  deny_reason_o,
    output wire [3:0]  top_viol_law_o,
    output wire [2:0]  band_o,
    output wire        quorum_ok_o,
    output wire        tamper_o,
    output wire        zeroize_active_o,
    output wire        zeroized_o,
    output wire [7:0]  sec_state_o,
    output wire        tok_frame_error_o
);

    wire rst_n;
    reset_sync reset_sync_i (
        .clk(clk_25mhz), .rst_n_async(rst_n_async), .rst_n_sync(rst_n)
    );

    wire glitch_volt_s, glitch_clk_s, glitch_temp_s;
    wire mesh_ok_s, pwr_ok_s, native_bypass_s;
    wire all_stop_s, zeroize_req_s, sig_ok_s, congress_auth_s;
    wire adc_busy_a_s, adc_busy_b_s, dac_busy_n_s;
    sync2 #(.INIT(1'b1)) s_gv (.clk(clk_25mhz), .rst_n(rst_n), .d_async(glitch_volt),   .q_sync(glitch_volt_s));
    sync2 #(.INIT(1'b1)) s_gc (.clk(clk_25mhz), .rst_n(rst_n), .d_async(glitch_clk),    .q_sync(glitch_clk_s));
    sync2 #(.INIT(1'b1)) s_gt (.clk(clk_25mhz), .rst_n(rst_n), .d_async(glitch_temp),   .q_sync(glitch_temp_s));
    sync2 #(.INIT(1'b0)) s_mesh (.clk(clk_25mhz), .rst_n(rst_n), .d_async(mesh_ok),     .q_sync(mesh_ok_s));
    sync2 #(.INIT(1'b0)) s_pwr  (.clk(clk_25mhz), .rst_n(rst_n), .d_async(pwr_ok),      .q_sync(pwr_ok_s));
    sync2 #(.INIT(1'b1)) s_byp  (.clk(clk_25mhz), .rst_n(rst_n), .d_async(native_bypass), .q_sync(native_bypass_s));
    sync2 #(.INIT(1'b1)) s_stop (.clk(clk_25mhz), .rst_n(rst_n), .d_async(all_stop),    .q_sync(all_stop_s));
    sync2 #(.INIT(1'b0)) s_zreq (.clk(clk_25mhz), .rst_n(rst_n), .d_async(zeroize_req), .q_sync(zeroize_req_s));
    sync2 #(.INIT(1'b0)) s_sig  (.clk(clk_25mhz), .rst_n(rst_n), .d_async(sig_ok),      .q_sync(sig_ok_s));
    sync2 #(.INIT(1'b0)) s_cong (.clk(clk_25mhz), .rst_n(rst_n), .d_async(congress_auth), .q_sync(congress_auth_s));
    sync2 #(.INIT(1'b0)) s_ba   (.clk(clk_25mhz), .rst_n(rst_n), .d_async(adc_busy_a),  .q_sync(adc_busy_a_s));
    sync2 #(.INIT(1'b0)) s_bb   (.clk(clk_25mhz), .rst_n(rst_n), .d_async(adc_busy_b),  .q_sync(adc_busy_b_s));
    sync2 #(.INIT(1'b0)) s_db   (.clk(clk_25mhz), .rst_n(rst_n), .d_async(dac_busy_n),  .q_sync(dac_busy_n_s));

    wire dac_valid_s, trig_strobe_s;
    sync2 #(.INIT(1'b0)) s_dv (.clk(clk_25mhz), .rst_n(rst_n), .d_async(dac_valid),   .q_sync(dac_valid_s));
    sync2 #(.INIT(1'b0)) s_ts (.clk(clk_25mhz), .rst_n(rst_n), .d_async(trig_strobe), .q_sync(trig_strobe_s));
    reg [15:0] tdm_bus_d1, tdm_bus_d2;
    reg [3:0]  tdm_ch_d1,  tdm_ch_d2;
    reg [3:0]  trig_ch_d1, trig_ch_d2;
    always @(posedge clk_25mhz or negedge rst_n) begin
        if (!rst_n) begin
            tdm_bus_d1 <= 16'd0; tdm_bus_d2 <= 16'd0;
            tdm_ch_d1  <= 4'd0;  tdm_ch_d2  <= 4'd0;
            trig_ch_d1 <= 4'd0;  trig_ch_d2 <= 4'd0;
        end else begin
            tdm_bus_d1 <= tdm_bus;     tdm_bus_d2 <= tdm_bus_d1;
            tdm_ch_d1  <= tdm_ch;      tdm_ch_d2  <= tdm_ch_d1;
            trig_ch_d1 <= trig_ch;     trig_ch_d2 <= trig_ch_d1;
        end
    end

    wire [15:0] bridge_bus;
    wire        bridge_oe;
    assign tdm_bus = bridge_oe ? bridge_bus : 16'hZZZZ;
    assign tdm_oe  = bridge_oe;

    wire        tok_cmd_valid;
    wire [7:0]  tok_cmd;
    wire [8:0]  tok_act;
    wire [3:0]  tok_law;
    wire        tok_critical, tok_read_only, tok_loopback_req;
    wire [31:0] status_word;
    token_spi_slave token_i (
        .clk(clk_25mhz), .rst_n(rst_n),
        .tok_sclk_async(tok_sclk), .tok_mosi_async(tok_mosi),
        .tok_cs_n_async(tok_cs_n), .tok_miso(tok_miso),
        .cmd_valid(tok_cmd_valid), .cmd(tok_cmd), .cmd_act(tok_act),
        .cmd_law(tok_law), .cmd_critical(tok_critical),
        .cmd_read_only(tok_read_only), .cmd_loopback_req(tok_loopback_req),
        .frame_error(tok_frame_error_o), .status_word(status_word)
    );

    reg        tok_latched;
    reg [8:0]  act_r;
    reg [3:0]  law_r;
    reg        critical_r, read_only_r, loopback_r;
    always @(posedge clk_25mhz or negedge rst_n) begin
        if (!rst_n) begin
            tok_latched <= 1'b0;
            act_r <= 9'd0; law_r <= 4'd0;
            critical_r <= 1'b0; read_only_r <= 1'b0; loopback_r <= 1'b0;
        end else if (tok_cmd_valid && tok_cmd == 8'h01) begin
            tok_latched <= 1'b1;
            act_r <= tok_act; law_r <= tok_law;
            critical_r <= tok_critical; read_only_r <= tok_read_only;
            loopback_r <= tok_loopback_req;
        end
    end
    wire [8:0] act_sel       = tok_latched ? act_r       : act_in;
    wire [3:0] law_sel       = tok_latched ? law_r       : action_law_in;
    wire       critical_sel  = tok_latched ? critical_r  : critical_in;
    wire       read_only_sel = tok_latched ? read_only_r : read_only_in;
    wire       loopback_sel  = tok_latched ? loopback_r  : loopback_req_in;

    wire [3:0] vote_count;
    wire       votes_encoding_ok;
    quorum_7of11 quorum_i (
        .votes(votes), .votes_n(votes_n), .votes_par(votes_par),
        .vote_count(vote_count), .encoding_ok(votes_encoding_ok),
        .quorum_ok(quorum_ok_o)
    );

    wire gate_allow, gate_loopback_allow, gate_is_sol, gate_is_loopback;
    eight_laws_gate gate_i (
        .act(act_sel), .law_viol(law_viol_in), .action_law(law_sel),
        .sig_ok(sig_ok_s), .congress_auth(congress_auth_s),
        .critical(critical_sel), .quorum_ok(quorum_ok_o),
        .read_only(read_only_sel), .loopback_req(loopback_sel),
        .all_stop(all_stop_s),
        .allow(gate_allow), .loopback_allow(gate_loopback_allow),
        .deny_reason(deny_reason_o), .top_viol_law(top_viol_law_o),
        .band(band_o), .is_sol(gate_is_sol), .is_loopback(gate_is_loopback)
    );
    assign route_allow_o    = gate_allow;
    assign loopback_allow_o = gate_loopback_allow;

    wire hw_ok = pwr_ok_s && mesh_ok_s &&
                 !glitch_volt_s && !glitch_clk_s && !glitch_temp_s;

    reg hw_seen;
    always @(posedge clk_25mhz or negedge rst_n) begin
        if (!rst_n) hw_seen <= 1'b0;
        else if (hw_ok) hw_seen <= 1'b1;
    end
    wire tamper_in = (hw_seen && !hw_ok) || !votes_encoding_ok;
    wire sec_state_ok;
    wire [31:0] secret_rd_unused;
    security_state #(.WORDS(8)) security_i (
        .clk(clk_25mhz), .rst_n(rst_n),
        .state_we(1'b0), .state_in(8'd0),
        .state_o(sec_state_o), .state_ok(sec_state_ok),
        .secret_we(1'b0), .secret_addr(3'd0), .secret_in(32'd0),
        .secret_rd_addr(3'd0), .secret_rd(secret_rd_unused),
        .zeroize_req(zeroize_req_s), .tamper_in(tamper_in && rst_n),
        .zeroize_active(zeroize_active_o), .zeroized_o(zeroized_o),
        .tamper_o(tamper_o)
    );

    wire bridge_en = hw_ok && gate_allow && !all_stop_s &&
                     !zeroize_active_o && sec_state_ok;
    wire bridge_rst_n = rst_n && bridge_en;

    u9_bridge #(.CLK_HZ(25000000)) bridge (
        .clk(clk_25mhz), .rst_n(bridge_rst_n), .pwr_ok(bridge_en),
        .native_bypass(native_bypass_s),
        .tdm_bus(bridge_bus), .tdm_ch(tdm_ch_d2),
        .dac_valid(dac_valid_s && bridge_en), .adc_valid(adc_valid),
        .tdm_oe(bridge_oe), .bus_contention_o(bus_contention_o),
        .trig_ch(trig_ch_d2), .trig_strobe(trig_strobe_s && bridge_en),
        .adc_ch(adc_ch), .adc_sd_db(adc_sd_db),
        .adc_busy_a(adc_busy_a_s), .adc_busy_b(adc_busy_b_s),
        .adc_convst_a_n(adc_convst_a_n), .adc_convst_b_n(adc_convst_b_n),
        .adc_cs_a_n(adc_cs_a_n), .adc_cs_b_n(adc_cs_b_n),
        .adc_rd_n(adc_rd_n), .adc_reset(adc_reset),
        .dac_busy_n(dac_busy_n_s),
        .dac_sdi(dac_sdi), .dac_sclk(dac_sclk), .dac_sync_n(dac_sync_n),
        .dac_ldac_n(dac_ldac_n), .dac_clr_n(dac_clr_n),
        .dac_reset_n(dac_reset_n),
        .adc_fault_o(adc_fault_o), .dac_overrun_o(dac_overrun_o)
    );

    assign bridge_bus = bridge_oe ? 16'hZZZZ : tdm_bus_d2;

    assign alert_irq = adc_fault_o || dac_overrun_o || bus_contention_o ||
                       tamper_o || all_stop_s || !hw_ok;

    assign status_word = {8'hA5, gate_allow, gate_loopback_allow,
                          deny_reason_o, top_viol_law_o, band_o,
                          quorum_ok_o, tamper_o, zeroized_o, sec_state_o};
endmodule
