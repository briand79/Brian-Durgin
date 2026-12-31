// tb_cage_verifier: Cage/Verifier checks against the real eight_laws_gate.
// Covers: proposal held without side effects, gate grant releases exactly once,
// gate refusal drops the proposal, timeout refuses fail-closed, queue-full
// behaviour, all-stop clears the queue, zeroize clears the queue.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
`timescale 1ns/1ps
`default_nettype none
module tb_cage_verifier;
    reg clk = 1'b0;
    always #5 clk = ~clk;
    reg rst = 1'b1;
    reg prop_valid = 1'b0;
    wire prop_ready;
    reg [7:0] prop_id = 8'd0;
    reg [7:0] prop_effects = 8'd0;
    reg prop_critical = 1'b0;
    reg [7:0] prop_entry_pc = 8'd0;
    reg [15:0] prop_ch_mask = 16'd0;
    reg [1:0] prop_source = 2'd0;
    wire gate_task_valid;
    wire [7:0] gate_task_id, gate_effects, gate_entry_pc;
    wire gate_critical;
    wire [15:0] gate_ch_mask;
    reg gate_stall = 1'b0;
    wire g_verdict_valid, g_verdict_pass, g_grant;
    wire [7:0] g_verdict_code, g_verdict_task, g_verdict_effects, g_grant_pc;
    wire [3:0] g_verdict_qcount;
    wire [15:0] g_grant_mask;
    wire [31:0] g_pass, g_deny, g_final;
    reg frozen = 1'b0;
    reg all_stop = 1'b0;
    reg zeroize = 1'b0;
    wire exec_valid;
    wire [7:0] exec_id, exec_pc, exec_effects;
    wire [15:0] exec_mask;
    wire drop_valid, overflow_valid, flush_valid;
    wire [7:0] drop_id, drop_code, overflow_id;
    wire [2:0] flush_count, queue_count;
    wire queue_full, queue_empty;
    wire [31:0] held_count, released_count, refused_count, timeout_count, overflow_count, flushed_count;

    cage_verifier #(.DEPTH(4), .TIMEOUT_CYCLES(16'd12)) dut (
        .clk(clk), .rst(rst), .prop_valid(prop_valid), .prop_ready(prop_ready),
        .prop_id(prop_id), .prop_effects(prop_effects), .prop_critical(prop_critical),
        .prop_entry_pc(prop_entry_pc), .prop_ch_mask(prop_ch_mask), .prop_source(prop_source),
        .gate_task_valid(gate_task_valid), .gate_task_id(gate_task_id), .gate_effects(gate_effects),
        .gate_critical(gate_critical), .gate_entry_pc(gate_entry_pc), .gate_ch_mask(gate_ch_mask),
        .gate_verdict_valid(gate_stall ? 1'b0 : g_verdict_valid),
        .gate_verdict_pass(g_verdict_pass), .gate_verdict_code(g_verdict_code),
        .gate_verdict_task(g_verdict_task),
        .gate_grant(gate_stall ? 1'b0 : g_grant), .gate_grant_pc(g_grant_pc), .gate_grant_mask(g_grant_mask),
        .frozen(frozen), .all_stop(all_stop), .zeroize(zeroize),
        .exec_valid(exec_valid), .exec_id(exec_id), .exec_pc(exec_pc), .exec_mask(exec_mask),
        .exec_effects(exec_effects), .drop_valid(drop_valid), .drop_id(drop_id), .drop_code(drop_code),
        .overflow_valid(overflow_valid), .overflow_id(overflow_id),
        .flush_valid(flush_valid), .flush_count(flush_count),
        .queue_count(queue_count), .queue_full(queue_full), .queue_empty(queue_empty),
        .held_count(held_count), .released_count(released_count), .refused_count(refused_count),
        .timeout_count(timeout_count), .overflow_count(overflow_count), .flushed_count(flushed_count));

    eight_laws_gate gate (
        .clk(clk), .rst(rst), .task_valid(gate_task_valid), .task_id(gate_task_id),
        .effects(gate_effects), .critical(gate_critical), .quorum_vec(11'd0),
        .operator_approved(1'b1), .entry_pc(gate_entry_pc), .ch_mask(gate_ch_mask),
        .frozen(1'b0), .all_stop(1'b0), .ledger_full(1'b0), .seq_busy(1'b0),
        .verdict_valid(g_verdict_valid), .verdict_pass(g_verdict_pass), .verdict_code(g_verdict_code),
        .verdict_task(g_verdict_task), .verdict_qcount(g_verdict_qcount),
        .verdict_effects(g_verdict_effects), .grant(g_grant), .grant_pc(g_grant_pc),
        .grant_mask(g_grant_mask), .pass_count(g_pass), .deny_count(g_deny), .final_count(g_final));

    integer checks = 0, fails = 0;
    integer exec_total = 0, drop_total = 0, gate_submits_frozen = 0;
    reg [7:0] last_drop_code = 8'd0, last_drop_id = 8'd0, last_exec_id = 8'd0;
    reg [7:0] last_exec_pc = 8'd0;
    reg [15:0] last_exec_mask = 16'd0;

    always @(posedge clk) begin
        if (exec_valid) begin exec_total = exec_total + 1; last_exec_id = exec_id; last_exec_pc = exec_pc; last_exec_mask = exec_mask; end
        if (drop_valid) begin drop_total = drop_total + 1; last_drop_code = drop_code; last_drop_id = drop_id; end
        if (gate_task_valid && frozen) gate_submits_frozen = gate_submits_frozen + 1;
    end

    task check;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            if (cond) $display("PASS %0s", name);
            else begin fails = fails + 1; $display("FAIL %0s", name); end
        end
    endtask

    task push;
        input [7:0] id;
        input [7:0] eff;
        begin
            @(negedge clk);
            prop_id = id; prop_effects = eff; prop_critical = 1'b0;
            prop_entry_pc = 8'h40; prop_ch_mask = 16'h00FF; prop_source = 2'd1;
            prop_valid = 1'b1;
            @(negedge clk);
            prop_valid = 1'b0;
        end
    endtask

    task wait_cycles;
        input integer n;
        integer j;
        begin for (j = 0; j < n; j = j + 1) @(posedge clk); end
    endtask

    initial begin
        repeat (3) @(posedge clk);
        @(negedge clk); rst = 1'b0;
        wait_cycles(2);

        frozen = 1'b1;
        push(8'h11, 8'h80);
        wait_cycles(5);
        check(queue_count == 3'd1, "held: proposal queued while frozen");
        check(exec_total == 0, "held: no side-effect exec while held");
        check(gate_submits_frozen == 0, "held: no gate submission while frozen");
        check(released_count == 32'd0, "held: released count stays zero");
        frozen = 1'b0;
        wait_cycles(6);
        check(exec_total == 1, "grant: exactly one exec after gate pass");
        check(last_exec_id == 8'h11, "grant: exec id matches proposal");
        check(last_exec_pc == 8'h40 && last_exec_mask == 16'h00FF, "grant: exec pc and mask from gate grant");
        check(queue_count == 3'd0, "grant: queue drained after release");
        wait_cycles(8);
        check(exec_total == 1, "grant: release happens exactly once, never repeats");

        push(8'h22, 8'h81);
        wait_cycles(6);
        check(exec_total == 1, "refusal: refused proposal raises no exec");
        check(last_drop_id == 8'h22 && last_drop_code == 8'h01, "refusal: drop carries Law 0 verdict code");
        check(queue_count == 3'd0, "refusal: refused proposal dropped from queue");
        check(refused_count == 32'd1, "refusal: refused count is one");

        gate_stall = 1'b1;
        push(8'h33, 8'h80);
        wait_cycles(20);
        gate_stall = 1'b0;
        check(last_drop_id == 8'h33 && last_drop_code == 8'hF0, "timeout: undisposed proposal dropped with timeout code");
        check(timeout_count == 32'd1, "timeout: timeout count is one");
        check(exec_total == 1, "timeout: timed out proposal never released");
        check(queue_count == 3'd0, "timeout: queue drained after timeout drop");
        wait_cycles(4);
        check(exec_total == 1, "timeout: late gate activity releases nothing");

        frozen = 1'b1;
        push(8'h41, 8'h80);
        push(8'h42, 8'h80);
        push(8'h43, 8'h80);
        push(8'h44, 8'h80);
        check(queue_count == 3'd4 && queue_full, "full: queue holds four and reports full");
        check(prop_ready == 1'b0, "full: ready low when full");
        push(8'h45, 8'h80);
        wait_cycles(2);
        check(overflow_count == 32'd1, "full: fifth proposal refused as overflow");
        check(queue_count == 3'd4, "full: overflow does not grow or displace queue");
        check(exec_total == 1, "full: queued proposals still raise no exec");

        @(negedge clk); all_stop = 1'b1;
        @(negedge clk); all_stop = 1'b0;
        frozen = 1'b0;
        wait_cycles(3);
        check(queue_count == 3'd0 && queue_empty, "all-stop: queue cleared");
        check(flushed_count == 32'd4, "all-stop: four held proposals flushed, none released");
        check(exec_total == 1, "all-stop: flushed proposals never released");

        frozen = 1'b1;
        push(8'h51, 8'h80);
        @(negedge clk); zeroize = 1'b1;
        @(negedge clk); zeroize = 1'b0;
        frozen = 1'b0;
        wait_cycles(3);
        check(queue_count == 3'd0, "zeroize: queue cleared");
        check(flushed_count == 32'd5, "zeroize: held proposal flushed, none released");
        check(exec_total == 1, "zeroize: zeroized proposal never released");
        check(held_count == 32'd8, "counts: eight proposals held in total");
        check(released_count == 32'd1, "counts: exactly one release in total");

        $display("TB_RESULT checks=%0d fails=%0d", checks, fails);
        if (fails == 0) $display("TB_CAGE_VERIFIER ALL PASS");
        else $display("TB_CAGE_VERIFIER FAILURES");
        $finish;
    end
endmodule
`default_nettype wire
