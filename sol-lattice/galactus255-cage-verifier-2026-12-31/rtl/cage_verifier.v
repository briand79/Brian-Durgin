// Galactus-255 FPGA prototype - Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// cage_verifier: the Cage that holds operator-AI and Quantum Nine Prime proposals
// UNEXECUTED until the Eight Laws gate disposes of them.
// Mirrors the Python act lifecycle (act_lifecycle.py): an envelope is checked by the
// Eight Laws gate and the Cage Verifier before anything is accepted, a critical act
// needs the gate, ALL_STOP latches stopped state and zeroizes signers, and a TTL
// expiry is a refusal, never a release.
// Isolation contract: a queued proposal drives no side-effect output. The only
// side-effect outputs (exec_valid / exec_pc / exec_mask) pulse for exactly one
// cycle, only after a gate PASS verdict with grant for the head proposal id, and
// the proposal is popped in the same cycle so it can never be released twice.
// Fail-closed: a proposal the gate refuses is dropped; a proposal the gate does
// not dispose of within TIMEOUT_CYCLES is dropped with the timeout code; a full
// queue refuses new proposals; all_stop or zeroize flushes the whole queue with
// no release. Nothing is ever released by default, by timeout, or by flush.
`default_nettype none
module cage_verifier #(
    parameter integer DEPTH = 4,
    parameter [15:0] TIMEOUT_CYCLES = 16'd64
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        prop_valid,
    output wire        prop_ready,
    input  wire [7:0]  prop_id,
    input  wire [7:0]  prop_effects,
    input  wire        prop_critical,
    input  wire [7:0]  prop_entry_pc,
    input  wire [15:0] prop_ch_mask,
    input  wire [1:0]  prop_source,
    output reg         gate_task_valid,
    output wire [7:0]  gate_task_id,
    output wire [7:0]  gate_effects,
    output wire        gate_critical,
    output wire [7:0]  gate_entry_pc,
    output wire [15:0] gate_ch_mask,
    input  wire        gate_verdict_valid,
    input  wire        gate_verdict_pass,
    input  wire [7:0]  gate_verdict_code,
    input  wire [7:0]  gate_verdict_task,
    input  wire        gate_grant,
    input  wire [7:0]  gate_grant_pc,
    input  wire [15:0] gate_grant_mask,
    input  wire        frozen,
    input  wire        all_stop,
    input  wire        zeroize,
    output reg         exec_valid,
    output reg  [7:0]  exec_id,
    output reg  [7:0]  exec_pc,
    output reg  [15:0] exec_mask,
    output reg  [7:0]  exec_effects,
    output reg         drop_valid,
    output reg  [7:0]  drop_id,
    output reg  [7:0]  drop_code,
    output reg         overflow_valid,
    output reg  [7:0]  overflow_id,
    output reg         flush_valid,
    output reg  [2:0]  flush_count,
    output wire [2:0]  queue_count,
    output wire        queue_full,
    output wire        queue_empty,
    output reg  [31:0] held_count,
    output reg  [31:0] released_count,
    output reg  [31:0] refused_count,
    output reg  [31:0] timeout_count,
    output reg  [31:0] overflow_count,
    output reg  [31:0] flushed_count
);
    localparam C_TIMEOUT = 8'hF0, C_ALLSTOP = 8'hF1, C_ZEROIZE = 8'hF2;
    localparam S_IDLE = 1'b0, S_WAIT = 1'b1;

    reg [7:0]  q_id [0:DEPTH-1];
    reg [7:0]  q_effects [0:DEPTH-1];
    reg        q_critical [0:DEPTH-1];
    reg [7:0]  q_pc [0:DEPTH-1];
    reg [15:0] q_mask [0:DEPTH-1];
    reg [1:0]  q_source [0:DEPTH-1];
    reg [15:0] q_age [0:DEPTH-1];
    reg [2:0]  count;
    reg        state;
    integer i;

    assign queue_count = count;
    assign queue_full = (count == DEPTH[2:0]);
    assign queue_empty = (count == 3'd0);
    assign prop_ready = !queue_full && !all_stop && !zeroize;
    assign gate_task_id = q_id[0];
    assign gate_effects = q_effects[0];
    assign gate_critical = q_critical[0];
    assign gate_entry_pc = q_pc[0];
    assign gate_ch_mask = q_mask[0];

    wire accept = prop_valid && prop_ready;
    wire overflow = prop_valid && !prop_ready && !all_stop && !zeroize;
    wire head_timeout = (count != 3'd0) && (q_age[0] >= TIMEOUT_CYCLES);
    wire verdict_for_head = gate_verdict_valid && (gate_verdict_task == q_id[0]) && (count != 3'd0);
    wire grant_head = verdict_for_head && gate_verdict_pass && gate_grant;
    wire refuse_head = verdict_for_head && !grant_head;

    task pop_head;
        begin
            for (i = 0; i < DEPTH-1; i = i + 1) begin
                q_id[i] <= q_id[i+1];
                q_effects[i] <= q_effects[i+1];
                q_critical[i] <= q_critical[i+1];
                q_pc[i] <= q_pc[i+1];
                q_mask[i] <= q_mask[i+1];
                q_source[i] <= q_source[i+1];
                q_age[i] <= q_age[i+1];
            end
            q_id[DEPTH-1] <= 8'd0;
            q_effects[DEPTH-1] <= 8'd0;
            q_critical[DEPTH-1] <= 1'b0;
            q_pc[DEPTH-1] <= 8'd0;
            q_mask[DEPTH-1] <= 16'd0;
            q_source[DEPTH-1] <= 2'd0;
            q_age[DEPTH-1] <= 16'd0;
        end
    endtask

    task clear_queue;
        begin
            for (i = 0; i < DEPTH; i = i + 1) begin
                q_id[i] <= 8'd0;
                q_effects[i] <= 8'd0;
                q_critical[i] <= 1'b0;
                q_pc[i] <= 8'd0;
                q_mask[i] <= 16'd0;
                q_source[i] <= 2'd0;
                q_age[i] <= 16'd0;
            end
            count <= 3'd0;
            state <= S_IDLE;
        end
    endtask

    always @(posedge clk) begin
        gate_task_valid <= 1'b0;
        exec_valid <= 1'b0;
        drop_valid <= 1'b0;
        overflow_valid <= 1'b0;
        flush_valid <= 1'b0;
        if (rst) begin
            count <= 3'd0;
            state <= S_IDLE;
            held_count <= 0; released_count <= 0; refused_count <= 0;
            timeout_count <= 0; overflow_count <= 0; flushed_count <= 0;
            exec_id <= 8'd0; exec_pc <= 8'd0; exec_mask <= 16'd0; exec_effects <= 8'd0;
            drop_id <= 8'd0; drop_code <= 8'd0; overflow_id <= 8'd0; flush_count <= 3'd0;
            for (i = 0; i < DEPTH; i = i + 1) begin
                q_id[i] <= 8'd0; q_effects[i] <= 8'd0; q_critical[i] <= 1'b0;
                q_pc[i] <= 8'd0; q_mask[i] <= 16'd0; q_source[i] <= 2'd0; q_age[i] <= 16'd0;
            end
        end else if (all_stop || zeroize) begin
            if (count != 3'd0) begin
                flush_valid <= 1'b1;
                flush_count <= count;
                flushed_count <= flushed_count + count;
            end
            clear_queue;
        end else begin
            for (i = 0; i < DEPTH; i = i + 1)
                if (i < count) q_age[i] <= q_age[i] + 16'd1;
            if (overflow) begin
                overflow_valid <= 1'b1;
                overflow_id <= prop_id;
                overflow_count <= overflow_count + 1;
            end
            if (state == S_IDLE) begin
                if (count != 3'd0 && head_timeout) begin
                    drop_valid <= 1'b1;
                    drop_id <= q_id[0];
                    drop_code <= C_TIMEOUT;
                    refused_count <= refused_count + 1;
                    timeout_count <= timeout_count + 1;
                    pop_head;
                    if (accept) begin
                        q_id[count-1] <= prop_id;
                        q_effects[count-1] <= prop_effects;
                        q_critical[count-1] <= prop_critical;
                        q_pc[count-1] <= prop_entry_pc;
                        q_mask[count-1] <= prop_ch_mask;
                        q_source[count-1] <= prop_source;
                        q_age[count-1] <= 16'd0;
                        held_count <= held_count + 1;
                    end else begin
                        count <= count - 3'd1;
                    end
                end else if (count != 3'd0 && !frozen) begin
                    gate_task_valid <= 1'b1;
                    state <= S_WAIT;
                    if (accept) begin
                        q_id[count] <= prop_id;
                        q_effects[count] <= prop_effects;
                        q_critical[count] <= prop_critical;
                        q_pc[count] <= prop_entry_pc;
                        q_mask[count] <= prop_ch_mask;
                        q_source[count] <= prop_source;
                        q_age[count] <= 16'd0;
                        count <= count + 3'd1;
                        held_count <= held_count + 1;
                    end
                end else if (accept) begin
                    q_id[count] <= prop_id;
                    q_effects[count] <= prop_effects;
                    q_critical[count] <= prop_critical;
                    q_pc[count] <= prop_entry_pc;
                    q_mask[count] <= prop_ch_mask;
                    q_source[count] <= prop_source;
                    q_age[count] <= 16'd0;
                    count <= count + 3'd1;
                    held_count <= held_count + 1;
                end
            end else begin
                if (verdict_for_head) begin
                    state <= S_IDLE;
                    if (grant_head) begin
                        exec_valid <= 1'b1;
                        exec_id <= q_id[0];
                        exec_pc <= gate_grant_pc;
                        exec_mask <= gate_grant_mask;
                        exec_effects <= q_effects[0];
                        released_count <= released_count + 1;
                    end else begin
                        drop_valid <= 1'b1;
                        drop_id <= q_id[0];
                        drop_code <= gate_verdict_code;
                        refused_count <= refused_count + 1;
                    end
                    pop_head;
                    if (accept) begin
                        q_id[count-1] <= prop_id;
                        q_effects[count-1] <= prop_effects;
                        q_critical[count-1] <= prop_critical;
                        q_pc[count-1] <= prop_entry_pc;
                        q_mask[count-1] <= prop_ch_mask;
                        q_source[count-1] <= prop_source;
                        q_age[count-1] <= 16'd0;
                        held_count <= held_count + 1;
                    end else begin
                        count <= count - 3'd1;
                    end
                end else if (head_timeout) begin
                    state <= S_IDLE;
                    drop_valid <= 1'b1;
                    drop_id <= q_id[0];
                    drop_code <= C_TIMEOUT;
                    refused_count <= refused_count + 1;
                    timeout_count <= timeout_count + 1;
                    pop_head;
                    if (accept) begin
                        q_id[count-1] <= prop_id;
                        q_effects[count-1] <= prop_effects;
                        q_critical[count-1] <= prop_critical;
                        q_pc[count-1] <= prop_entry_pc;
                        q_mask[count-1] <= prop_ch_mask;
                        q_source[count-1] <= prop_source;
                        q_age[count-1] <= 16'd0;
                        held_count <= held_count + 1;
                    end else begin
                        count <= count - 3'd1;
                    end
                end else if (accept) begin
                    q_id[count] <= prop_id;
                    q_effects[count] <= prop_effects;
                    q_critical[count] <= prop_critical;
                    q_pc[count] <= prop_entry_pc;
                    q_mask[count] <= prop_ch_mask;
                    q_source[count] <= prop_source;
                    q_age[count] <= 16'd0;
                    count <= count + 3'd1;
                    held_count <= held_count + 1;
                end
            end
        end
    end
endmodule
`default_nettype wire
