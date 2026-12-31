// q9_qec_correct_stage.v
// Registered wrapper that places q9_qec_decoder under the CORRECT
// state of q9_control_fsm (chip_complete_2026-12-19). The FSM is not
// modified: its correct_enable output drives this stage, and this
// stage exposes the syndrome_nonzero signal the FSM already consumes
// at READOUT. While correct_enable is high the decoded result is
// latched and done pulses for one cycle after the latch.
// Paper and simulation only. No hardware was built or flashed.
`timescale 1ns/1ps
module q9_qec_correct_stage (
    input  wire       clk,
    input  wire       reset_n,
    input  wire       correct_enable,
    input  wire [3:0] unit0,
    input  wire [3:0] unit1,
    input  wire [3:0] unit2,
    output wire       syndrome_nonzero,
    output reg  [3:0] corrected0,
    output reg  [3:0] corrected1,
    output reg  [3:0] corrected2,
    output reg  [3:0] corrected_value,
    output reg  [2:0] fault_code,
    output reg        done
);
    wire [3:0] dec_syndrome1;
    wire [3:0] dec_syndrome2;
    wire [3:0] dec_corrected0;
    wire [3:0] dec_corrected1;
    wire [3:0] dec_corrected2;
    wire [3:0] dec_corrected_value;
    wire [2:0] dec_fault_code;
    wire       dec_correctable;
    wire       dec_inputs_valid;

    q9_qec_decoder decoder (
        .unit0(unit0),
        .unit1(unit1),
        .unit2(unit2),
        .syndrome1(dec_syndrome1),
        .syndrome2(dec_syndrome2),
        .syndrome_nonzero(syndrome_nonzero),
        .inputs_valid(dec_inputs_valid),
        .corrected0(dec_corrected0),
        .corrected1(dec_corrected1),
        .corrected2(dec_corrected2),
        .corrected_value(dec_corrected_value),
        .fault_code(dec_fault_code),
        .correctable(dec_correctable)
    );

    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            corrected0 <= 4'd0;
            corrected1 <= 4'd0;
            corrected2 <= 4'd0;
            corrected_value <= 4'd0;
            fault_code <= 3'd0;
            done <= 1'b0;
        end else if (correct_enable) begin
            corrected0 <= dec_corrected0;
            corrected1 <= dec_corrected1;
            corrected2 <= dec_corrected2;
            corrected_value <= dec_corrected_value;
            fault_code <= dec_fault_code;
            done <= 1'b1;
        end else begin
            done <= 1'b0;
        end
    end
endmodule
