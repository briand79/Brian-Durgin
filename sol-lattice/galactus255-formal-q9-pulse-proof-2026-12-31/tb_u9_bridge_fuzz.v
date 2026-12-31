// tb_u9_bridge_fuzz: seeded random stimulus fuzz for u9_bridge.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
// The sibling per-block fuzz package (galactus255-per-block-fuzz-2026-12-31)
// covers qubit_pulse_sequencer and q9_control_fsm but not u9_bridge, so this
// light bench fills only that gap. Random triggers, DAC offers, busy timing,
// power dropouts and bypass toggles are driven every cycle. Invariants checked
// on the pins, cycle by cycle:
//   convst_a_n and convst_b_n are never low at the same time;
//   a convst low pulse never exceeds CONVST_PULSE_CLKS + 1 cycles;
//   dac_sclk is never high while dac_sync_n is high;
//   a dac_sync_n low window never exceeds 60 cycles (24 bits, half div 1, plus slack);
//   a dac_ldac_n low pulse never exceeds LDAC_LOW_CLKS + 1 cycles;
//   adc_valid never stays high longer than STROBE_HOLD_CLKS + 2 cycles;
//   tdm_oe is never high while adc_valid is low;
//   adc_rd_n low pulses never exceed RD_LOW_CLKS + 1 cycles.
`timescale 1ns/1ps
`default_nettype none
module tb_u9_bridge_fuzz;
    reg clk = 1'b0;
    always #5 clk = ~clk;
    reg rst_n = 1'b0;
    reg pwr_ok = 1'b0;
    reg native_bypass = 1'b0;
    wire [15:0] tdm_bus;
    reg [3:0] tdm_ch = 4'd0;
    reg dac_valid = 1'b0;
    wire adc_valid;
    wire tdm_oe;
    wire bus_contention_o;
    reg [3:0] trig_ch = 4'd0;
    reg trig_strobe = 1'b0;
    wire [3:0] adc_ch;
    reg [15:0] adc_sd_db = 16'd0;
    reg adc_busy_a = 1'b0;
    reg adc_busy_b = 1'b0;
    wire adc_convst_a_n, adc_convst_b_n, adc_cs_a_n, adc_cs_b_n;
    wire adc_rd_n, adc_reset;
    reg dac_busy_n = 1'b1;
    wire dac_sdi, dac_sclk, dac_sync_n, dac_ldac_n, dac_clr_n, dac_reset_n;
    wire adc_fault_o, dac_overrun_o;
    reg [15:0] drv_bus = 16'd0;
    assign tdm_bus = dac_valid ? drv_bus : 16'hZZZZ;
    u9_bridge dut (.clk(clk), .rst_n(rst_n), .pwr_ok(pwr_ok),
        .native_bypass(native_bypass), .tdm_bus(tdm_bus), .tdm_ch(tdm_ch),
        .dac_valid(dac_valid), .adc_valid(adc_valid), .tdm_oe(tdm_oe),
        .bus_contention_o(bus_contention_o), .trig_ch(trig_ch),
        .trig_strobe(trig_strobe), .adc_ch(adc_ch), .adc_sd_db(adc_sd_db),
        .adc_busy_a(adc_busy_a), .adc_busy_b(adc_busy_b),
        .adc_convst_a_n(adc_convst_a_n), .adc_convst_b_n(adc_convst_b_n),
        .adc_cs_a_n(adc_cs_a_n), .adc_cs_b_n(adc_cs_b_n), .adc_rd_n(adc_rd_n),
        .adc_reset(adc_reset), .dac_busy_n(dac_busy_n), .dac_sdi(dac_sdi),
        .dac_sclk(dac_sclk), .dac_sync_n(dac_sync_n), .dac_ldac_n(dac_ldac_n),
        .dac_clr_n(dac_clr_n), .dac_reset_n(dac_reset_n),
        .adc_fault_o(adc_fault_o), .dac_overrun_o(dac_overrun_o));
    integer seed = 20261231;
    integer cycles = 20000;
    integer checks = 0, fails = 0;
    integer i, r;
    integer convst_a_low = 0, convst_b_low = 0, sync_low = 0, ldac_low = 0;
    integer valid_high = 0, rd_low = 0;
    integer convst_seen = 0, sync_seen = 0, valid_seen = 0, trig_seen = 0;
    integer rseed = 0;
    task check;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            if (cond !== 1'b1) begin
                fails = fails + 1;
                if (fails <= 20) $display("FAIL seed=%0d cycle=%0d %0s", seed, i, name);
            end
        end
    endtask
    initial begin
        if (!$value$plusargs("seed=%d", seed)) seed = 20261231;
        if (!$value$plusargs("cycles=%d", cycles)) cycles = 20000;
        rseed = seed;
        r = $random(rseed);
        rst_n = 1'b0; pwr_ok = 1'b0;
        repeat (6) @(posedge clk);
        rst_n = 1'b1; pwr_ok = 1'b1;
        for (i = 0; i < cycles; i = i + 1) begin
            @(negedge clk);
            r = $random(rseed);
            trig_strobe = (r % 16 == 0);
            if (trig_strobe) begin trig_ch = $random(rseed); trig_seen = trig_seen + 1; end
            dac_valid = (r % 7 == 0);
            if (dac_valid) begin tdm_ch = $random(rseed); drv_bus = $random(rseed); end
            adc_sd_db = $random(rseed);
            if (adc_busy_a) adc_busy_a = (r % 5 != 0); else adc_busy_a = (r % 3 == 0);
            if (adc_busy_b) adc_busy_b = (r % 5 != 0); else adc_busy_b = (r % 3 == 0);
            dac_busy_n = (r % 4 != 0);
            if (r % 997 == 0) native_bypass = ~native_bypass;
            if (r % 1297 == 0) pwr_ok = ~pwr_ok;
            if (r % 5003 == 0) begin rst_n = 1'b0; end
            if (!rst_n && (r % 3 == 0)) begin rst_n = 1'b1; pwr_ok = 1'b1; end
            @(posedge clk);
            #1;
            check (!(adc_convst_a_n === 1'b0 && adc_convst_b_n === 1'b0), "convst banks both low");
            if (adc_convst_a_n === 1'b0) begin convst_a_low = convst_a_low + 1; convst_seen = convst_seen + 1; end
            else convst_a_low = 0;
            if (adc_convst_b_n === 1'b0) convst_b_low = convst_b_low + 1; else convst_b_low = 0;
            check (convst_a_low <= 3, "convst_a low pulse too wide");
            check (convst_b_low <= 3, "convst_b low pulse too wide");
            check (!(dac_sclk === 1'b1 && dac_sync_n === 1'b1), "sclk high outside sync window");
            if (dac_sync_n === 1'b0) begin sync_low = sync_low + 1; sync_seen = sync_seen + 1; end
            else sync_low = 0;
            check (sync_low <= 60, "sync low window too wide");
            if (dac_ldac_n === 1'b0) ldac_low = ldac_low + 1; else ldac_low = 0;
            check (ldac_low <= 3, "ldac low pulse too wide");
            if (adc_valid === 1'b1) begin valid_high = valid_high + 1; valid_seen = valid_seen + 1; end
            else valid_high = 0;
            check (valid_high <= 4, "adc_valid held too long");
            check (!(tdm_oe === 1'b1 && adc_valid === 1'b0), "tdm_oe without adc_valid");
            if (adc_rd_n === 1'b0) rd_low = rd_low + 1; else rd_low = 0;
            check (rd_low <= 3, "rd low pulse too wide");
        end
        $display("U9FUZZ seed=%0d cycles=%0d checks=%0d fails=%0d trig=%0d convst_cycles=%0d sync_cycles=%0d valid_cycles=%0d",
                 seed, cycles, checks, fails, trig_seen, convst_seen, sync_seen, valid_seen);
        if (fails == 0) $display("U9FUZZ PASS seed=%0d", seed);
        else $display("U9FUZZ FAIL seed=%0d", seed);
        $finish;
    end
endmodule
`default_nettype wire
