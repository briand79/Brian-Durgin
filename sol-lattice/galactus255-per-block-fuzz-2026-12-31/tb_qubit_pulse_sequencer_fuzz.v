// tb_qubit_pulse_sequencer_fuzz: seeded random program fuzz for qubit_pulse_sequencer.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
// Each trial loads a random program (legal opcodes mixed with malformed opcodes
// 0x0 and 0x6..0xE, random channels, random declared channel mask, random loop
// targets and counts) plus random waveform data, then runs it under a cycle
// monitor. Random abort and zeroize are injected. Invariants checked on every
// monitored cycle:
//   dac_valid and adc_trig never assert on a channel outside the latched mask;
//   DAC data is zero on every channel whose valid bit is low;
//   alert_unknown_opcode only with fault and fault_code 1;
//   alert_undeclared only with fault and fault_code 2; fault_code stays in 0..5;
//   readout FIFO count never exceeds 64; no output is X after reset.
// A run that exceeds its cycle budget is aborted and must land in fault_code 4.
`timescale 1ns/1ps
`default_nettype none
module tb_qubit_pulse_sequencer_fuzz;
    reg clk = 1'b0, rst = 1'b1;
    always #5 clk = ~clk;
    reg imem_we = 1'b0, wave_we = 1'b0, start = 1'b0, abort_req = 1'b0, zeroize = 1'b0, ro_pop = 1'b0;
    reg [7:0] imem_addr = 8'd0, wave_addr = 8'd0, start_pc = 8'd0;
    reg [31:0] imem_wdata = 32'd0;
    reg [3:0] wave_ch = 4'd0;
    reg [15:0] wave_wdata = 16'd0, ch_mask = 16'd0, adc_valid = 16'd0;
    reg [255:0] adc_data = 256'd0;
    wire [31:0] imem_rdata, cyc, ro_ts;
    wire [15:0] wave_rdata, dac_valid, adc_trig, ro_sample, ro_drops;
    wire [255:0] dac_data;
    wire busy, done, fault, unk, undecl, zbusy, zdone, ro_empty;
    wire [3:0] fcode, ro_ch;
    wire [7:0] fpc, pc;
    wire [6:0] ro_count;
    qubit_pulse_sequencer dut (.clk(clk), .rst(rst), .imem_we(imem_we), .imem_addr(imem_addr),
        .imem_wdata(imem_wdata), .imem_rdata(imem_rdata), .wave_we(wave_we), .wave_ch(wave_ch),
        .wave_addr(wave_addr), .wave_wdata(wave_wdata), .wave_rdata(wave_rdata), .start(start),
        .start_pc(start_pc), .ch_mask(ch_mask), .abort_req(abort_req), .zeroize(zeroize),
        .busy(busy), .done(done), .fault(fault), .fault_code(fcode), .fault_pc(fpc),
        .alert_unknown_opcode(unk), .alert_undeclared(undecl), .zeroize_busy(zbusy),
        .zeroize_done(zdone), .cycle_count(cyc), .pc(pc), .dac_data(dac_data),
        .dac_valid(dac_valid), .adc_trig(adc_trig), .adc_data(adc_data), .adc_valid(adc_valid),
        .ro_pop(ro_pop), .ro_empty(ro_empty), .ro_count(ro_count), .ro_ts(ro_ts),
        .ro_ch(ro_ch), .ro_sample(ro_sample), .ro_drops(ro_drops));
    integer seed = 20261231;
    integer rseed = 0;
    integer nprog = 30;
    integer checks = 0, fails = 0;
    integer unk_seen = 0, undecl_seen = 0, done_seen = 0, abort_seen = 0, zero_seen = 0, timeout_seen = 0;
    integer trial, j, r, op_sel, waited;
    reg monitoring = 1'b0;
    reg [7:0] base_pc;
    reg timed_out;
    task check;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            if (cond !== 1'b1) begin
                fails = fails + 1;
                if (fails <= 20) $display("FAIL seed=%0d trial=%0d %0s cyc=%0d pc=%0d fcode=%0d dacv=%h trig=%h mask=%h",
                                          seed, trial, name, cyc, pc, fcode, dac_valid, adc_trig, dut.mask_q);
            end
        end
    endtask
    function [31:0] rand_word;
        input integer sel;
        integer q;
        begin
            q = $random(rseed);
            case (sel)
                0: rand_word = {4'h1, q[27:24], q[23:16], (q[15:8] % 8'd8), 8'h00};
                1: rand_word = {4'h2, 4'h0, 8'h00, 8'h00, (q[7:0] % 8'd24)};
                2: rand_word = {4'h3, 12'h000, q[15:0]};
                3: rand_word = {4'h4, q[27:24], 8'h00, 8'h00, (q[7:0] % 8'd24)};
                4: rand_word = {4'h5, 4'h0, (q[23:16] % 8'd4), 8'h00, base_pc + (q[7:0] % 8'd10)};
                5: rand_word = 32'hF000_0000;
                default: rand_word = q;
            endcase
        end
    endfunction
    task wimem;
        input [7:0] a;
        input [31:0] d;
        begin @(negedge clk); imem_we = 1'b1; imem_addr = a; imem_wdata = d; @(negedge clk); imem_we = 1'b0; end
    endtask
    task wwave;
        input [3:0] ch;
        input [7:0] a;
        input [15:0] d;
        begin @(negedge clk); wave_we = 1'b1; wave_ch = ch; wave_addr = a; wave_wdata = d; @(negedge clk); wave_we = 1'b0; end
    endtask
    integer c;
    always @(negedge clk) begin
        if (monitoring && !rst) begin
            check((dac_valid & ~dut.mask_q) == 16'd0, "dac_valid only on declared channels");
            check((adc_trig & ~dut.mask_q) == 16'd0, "adc_trig only on declared channels");
            for (c = 0; c < 16; c = c + 1)
                if (!dac_valid[c]) check(dac_data[c*16 +: 16] == 16'd0, "DAC data zero where valid is low");
            if (unk) begin unk_seen = unk_seen + 1; check(fault === 1'b1 && fcode == 4'd1, "unknown opcode alert carries fault code 1"); end
            if (undecl) begin undecl_seen = undecl_seen + 1; check(fault === 1'b1 && fcode == 4'd2, "undeclared alert carries fault code 2"); end
            check(fcode <= 4'd5, "fault_code in range 0..5");
            check(ro_count <= 7'd64, "readout FIFO count within depth");
            check((^dac_valid) !== 1'bx && (^adc_trig) !== 1'bx && busy !== 1'bx && fault !== 1'bx, "no X on monitored outputs");
            if (done) done_seen = done_seen + 1;
        end
    end
    initial begin
        if (!$value$plusargs("seed=%d", seed)) seed = 20261231;
        if (!$value$plusargs("nprog=%d", nprog)) nprog = 30;
        rseed = seed;
        r = $random(rseed);
        repeat (3) @(negedge clk);
        rst = 1'b0;
        for (trial = 0; trial < nprog; trial = trial + 1) begin
            base_pc = (trial * 13) % 200;
            for (j = 0; j < 16; j = j + 1) wwave(j[3:0], 8'd0 + (trial % 8), $random(rseed));
            for (j = 0; j < 10; j = j + 1) begin
                r = $random(rseed);
                op_sel = ((r % 16) + 16) % 16;
                if (op_sel < 6) wimem(base_pc + j[7:0], rand_word(op_sel));
                else if (op_sel < 11) wimem(base_pc + j[7:0], rand_word(((r >> 4) % 6 + 6) % 6));
                else wimem(base_pc + j[7:0], $random(rseed));
            end
            r = $random(rseed);
            ch_mask = r[15:0];
            if (trial % 5 == 4) ch_mask = 16'hFFFF;
            if (trial % 7 == 6) begin
                @(negedge clk); zeroize = 1'b1; @(negedge clk); zeroize = 1'b0;
                while (zbusy) @(negedge clk);
                repeat (2) @(negedge clk);
                zero_seen = zero_seen + 1;
                check(zdone === 1'b1 || fcode == 4'd5, "zeroize completes with done pulse or fault code 5 recorded");
                for (j = 0; j < 10; j = j + 1) wimem(base_pc + j[7:0], rand_word(j % 6));
            end
            monitoring = 1'b1;
            @(negedge clk); start = 1'b1; start_pc = base_pc; @(negedge clk); start = 1'b0;
            waited = 0; timed_out = 1'b0;
            while (busy && waited < 20000) begin
                @(negedge clk); waited = waited + 1;
                if ((trial % 6 == 5) && waited == 11) begin
                    abort_req = 1'b1; @(negedge clk); abort_req = 1'b0; abort_seen = abort_seen + 1;
                end
                adc_valid = $random(rseed);
                adc_data = {$random(rseed), $random(rseed), $random(rseed), $random(rseed), $random(rseed), $random(rseed), $random(rseed), $random(rseed)};
                if (ro_count > 7'd0 && ((waited % 5) == 0)) begin ro_pop = 1'b1; @(negedge clk); ro_pop = 1'b0; end
            end
            if (busy) timed_out = 1'b1;
            if (timed_out) begin
                timeout_seen = timeout_seen + 1;
                @(negedge clk); abort_req = 1'b1; @(negedge clk); abort_req = 1'b0;
                waited = 0;
                while (busy && waited < 100) begin @(negedge clk); waited = waited + 1; end
                check(busy === 1'b0 && fault === 1'b1 && fcode == 4'd4, "cycle budget overrun aborted with fault code 4");
            end
            repeat (4) @(negedge clk);
            monitoring = 1'b0;
            adc_valid = 16'd0;
        end
        check(unk_seen > 0, "campaign produced unknown opcode refusals");
        check(undecl_seen > 0, "campaign produced undeclared channel refusals");
        $display("RESULT tb_qubit_pulse_sequencer_fuzz seed=%0d checks=%0d fails=%0d unk=%0d undecl=%0d done=%0d abort=%0d zeroize=%0d timeout=%0d",
                 seed, checks, fails, unk_seen, undecl_seen, done_seen, abort_seen, zero_seen, timeout_seen);
        $finish;
    end
endmodule
`default_nettype wire
