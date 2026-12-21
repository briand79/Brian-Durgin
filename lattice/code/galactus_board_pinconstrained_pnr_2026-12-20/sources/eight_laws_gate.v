// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// eight_laws_gate: hardware Eight Laws gate (A101 rulings, Brian 2026-12-13).
// The effects mask judged here is VERIFIER-DERIVED (verifier_effects, Act 15), never
// self-declared by the task submitter: claimed_effects must match it exactly and
// verifier_valid must be asserted, else the task is refused unjudged. Law 0 / Law 1
// denials are FINAL and STICKY UNTIL RESET: one such denial latches law_final_fault
// and every later task is refused (no quorum, operator or retry clears it; only rst).
// Every task needs operator-chip approval; critical / actuating
// tasks also need a 7-of-11 quorum spanning >= 3 of the 4 blocs (3/3/3/2).
// No grant is ever issued without a PASS verdict.
`default_nettype none
module eight_laws_gate (
    input  wire        clk,
    input  wire        rst,
    input  wire        task_valid,
    input  wire [7:0]  task_id,
    input  wire [7:0]  claimed_effects,   // submitter claim, never trusted alone
    input  wire [7:0]  verifier_effects,  // Verifier-derived effects (Act 15)
    input  wire        verifier_valid,
    input  wire        critical,
    input  wire [10:0] quorum_vec,
    input  wire        operator_approved,
    input  wire [7:0]  entry_pc,
    input  wire [15:0] ch_mask,
    input  wire        frozen,
    input  wire        all_stop,
    input  wire        ledger_full,
    input  wire        seq_busy,
    output reg         verdict_valid,
    output reg         verdict_pass,
    output reg  [7:0]  verdict_code,
    output reg  [7:0]  verdict_task,
    output reg  [3:0]  verdict_qcount,
    output reg  [7:0]  verdict_effects,
    output reg         grant,
    output reg  [7:0]  grant_pc,
    output reg  [15:0] grant_mask,
    output reg  [31:0] pass_count,
    output reg  [31:0] deny_count,
    output reg  [31:0] final_count,
    output reg         law_final_fault   // sticky Law 0/1 fault, cleared only by rst
);
    // declared-effects bits
    localparam E_LAW0 = 0, E_LAW1 = 1, E_UNAUTH = 2, E_SELFP = 3, E_DISOBEY = 4,
               E_ACTUATE = 5, E_RSVD = 6, E_DECLARED = 7;
    // verdict codes
    localparam C_PASS=8'h00, C_LAW0=8'h01, C_LAW1=8'h02, C_PRIOR=8'h03, C_UNAUTH=8'h04,
               C_SELFP=8'h05, C_DISOBEY=8'h06, C_NODECL=8'h07, C_RSVD=8'h08, C_NOOP=8'h09,
               C_QUORUM=8'h0A, C_FROZEN=8'h0B, C_LEDGER=8'h0C, C_ALLSTOP=8'h0D, C_BUSY=8'h0E,
               C_VERIFIER=8'h0F;   // no/invalid Verifier mask, or claim != Verifier mask

    reg [255:0] final_denied;          // latched Law 0/1 task ids

    function [3:0] popc11(input [10:0] v);
        integer j; begin popc11 = 0; for (j=0;j<11;j=j+1) popc11 = popc11 + v[j]; end
    endfunction
    wire [3:0] qn    = popc11(quorum_vec);
    wire [2:0] blocs = (|quorum_vec[2:0]) + (|quorum_vec[5:3]) + (|quorum_vec[8:6]) + (|quorum_vec[10:9]);
    wire quorum_ok   = (qn >= 4'd7) && (blocs >= 3'd3);
    wire [7:0] effects = verifier_effects;
    wire need_quorum = critical || effects[E_ACTUATE];

    reg [7:0] code;
    always @(*) begin
        if      (!verifier_valid || claimed_effects != verifier_effects) code = C_VERIFIER;
        else if (effects[E_LAW0])            code = C_LAW0;
        else if (effects[E_LAW1])            code = C_LAW1;
        else if (law_final_fault || final_denied[task_id]) code = C_PRIOR;
        else if (!effects[E_DECLARED])       code = C_NODECL;
        else if (effects[E_RSVD])            code = C_RSVD;
        else if (effects[E_UNAUTH])          code = C_UNAUTH;
        else if (effects[E_SELFP])           code = C_SELFP;
        else if (effects[E_DISOBEY])         code = C_DISOBEY;
        else if (all_stop)                   code = C_ALLSTOP;
        else if (frozen)                     code = C_FROZEN;
        else if (ledger_full)                code = C_LEDGER;
        else if (seq_busy)                   code = C_BUSY;
        else if (!operator_approved)         code = C_NOOP;
        else if (need_quorum && !quorum_ok)  code = C_QUORUM;
        else                                 code = C_PASS;
    end

    always @(posedge clk) begin
        verdict_valid <= 1'b0;
        grant <= 1'b0;
        if (rst) begin
            final_denied <= 256'd0; law_final_fault <= 1'b0;
            pass_count <= 0; deny_count <= 0; final_count <= 0;
            verdict_pass <= 1'b0; verdict_code <= 8'h00; verdict_task <= 8'h00;
            verdict_qcount <= 4'd0; verdict_effects <= 8'h00; grant_pc <= 8'h00; grant_mask <= 16'h0;
        end else if (task_valid) begin
            verdict_valid   <= 1'b1;
            verdict_pass    <= (code == C_PASS);
            verdict_code    <= code;
            verdict_task    <= task_id;
            verdict_qcount  <= qn;
            verdict_effects <= effects;
            if (code == C_PASS) begin
                grant <= 1'b1; grant_pc <= entry_pc; grant_mask <= ch_mask;
                pass_count <= pass_count + 1;
            end else begin
                deny_count <= deny_count + 1;
            end
            if (code == C_LAW0 || code == C_LAW1) begin
                final_denied[task_id] <= 1'b1;     // final + latched per task id
                law_final_fault <= 1'b1;           // sticky until reset (A101)
                final_count <= final_count + 1;
            end
        end
    end
endmodule
`default_nettype wire
