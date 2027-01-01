// q9_phase_correct_stage.v
// Registered wrapper around q9_phase_corrector: while
// correct_enable is high the decoded result is latched and done
// pulses for one cycle after the latch. The stage also exposes the
// combinational syndrome_nonzero signal for any control layer that
// consumes it at readout. No control FSM in the code of record
// drives this corrector (the phase-fault layer of record is the
// Python model), so the stage is benched directly; it follows the
// same latch-and-done discipline as q9_qec_correct_stage in
// q9-qec-rtl-decoder-2026-12-31.
// Paper and simulation only. No hardware was built or flashed.
`timescale 1ns/1ps
module q9_phase_correct_stage (
    input  wire       clk,
    input  wire       reset_n,
    input  wire       correct_enable,
    input  wire [3:0] unit0,
    input  wire [3:0] unit1,
    input  wire [3:0] unit2,
    input  wire [3:0] unit3,
    input  wire [3:0] unit4,
    input  wire [3:0] unit5,
    input  wire [3:0] unit6,
    input  wire [3:0] unit7,
    input  wire [3:0] unit8,
    output wire       syndrome_nonzero,
    output reg  [3:0] corrected0,
    output reg  [3:0] corrected1,
    output reg  [3:0] corrected2,
    output reg  [3:0] corrected3,
    output reg  [3:0] corrected4,
    output reg  [3:0] corrected5,
    output reg  [3:0] corrected6,
    output reg  [3:0] corrected7,
    output reg  [3:0] corrected8,
    output reg  [1:0] status_code,
    output reg  [3:0] fault_position,
    output reg  [3:0] correction_value,
    output reg        done
);
    wire [3:0] dec_corrected0;
    wire [3:0] dec_corrected1;
    wire [3:0] dec_corrected2;
    wire [3:0] dec_corrected3;
    wire [3:0] dec_corrected4;
    wire [3:0] dec_corrected5;
    wire [3:0] dec_corrected6;
    wire [3:0] dec_corrected7;
    wire [3:0] dec_corrected8;
    wire [1:0] dec_status_code;
    wire [3:0] dec_fault_position;
    wire [3:0] dec_correction_value;
    // The decoder flags and syndrome sums are carried on wires
    // for readout by a control layer; this stage itself latches
    // only the result.
    /* verilator lint_off UNUSEDSIGNAL */
    wire       dec_correctable;
    wire       dec_inputs_valid;
    wire [3:0] dec_row_sum0;
    wire [3:0] dec_row_sum1;
    wire [3:0] dec_row_sum2;
    wire [3:0] dec_col_sum0;
    wire [3:0] dec_col_sum1;
    wire [3:0] dec_col_sum2;
    /* verilator lint_on UNUSEDSIGNAL */

    q9_phase_corrector corrector (
        .unit0(unit0), .unit1(unit1), .unit2(unit2),
        .unit3(unit3), .unit4(unit4), .unit5(unit5),
        .unit6(unit6), .unit7(unit7), .unit8(unit8),
        .row_sum0(dec_row_sum0), .row_sum1(dec_row_sum1),
        .row_sum2(dec_row_sum2), .col_sum0(dec_col_sum0),
        .col_sum1(dec_col_sum1), .col_sum2(dec_col_sum2),
        .syndrome_nonzero(syndrome_nonzero),
        .inputs_valid(dec_inputs_valid),
        .corrected0(dec_corrected0), .corrected1(dec_corrected1),
        .corrected2(dec_corrected2), .corrected3(dec_corrected3),
        .corrected4(dec_corrected4), .corrected5(dec_corrected5),
        .corrected6(dec_corrected6), .corrected7(dec_corrected7),
        .corrected8(dec_corrected8),
        .status_code(dec_status_code),
        .fault_position(dec_fault_position),
        .correction_value(dec_correction_value),
        .correctable(dec_correctable)
    );

    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            corrected0 <= 4'd0;
            corrected1 <= 4'd0;
            corrected2 <= 4'd0;
            corrected3 <= 4'd0;
            corrected4 <= 4'd0;
            corrected5 <= 4'd0;
            corrected6 <= 4'd0;
            corrected7 <= 4'd0;
            corrected8 <= 4'd0;
            status_code <= 2'd0;
            fault_position <= 4'd0;
            correction_value <= 4'd0;
            done <= 1'b0;
        end else if (correct_enable) begin
            corrected0 <= dec_corrected0;
            corrected1 <= dec_corrected1;
            corrected2 <= dec_corrected2;
            corrected3 <= dec_corrected3;
            corrected4 <= dec_corrected4;
            corrected5 <= dec_corrected5;
            corrected6 <= dec_corrected6;
            corrected7 <= dec_corrected7;
            corrected8 <= dec_corrected8;
            status_code <= dec_status_code;
            fault_position <= dec_fault_position;
            correction_value <= dec_correction_value;
            done <= 1'b1;
        end else begin
            done <= 1'b0;
        end
    end
endmodule
