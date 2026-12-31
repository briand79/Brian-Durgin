// q9_qec_decoder.v
// Quantum Nine Prime 3-unit repetition-code syndrome decoder.
// RTL counterpart of correct_single_shift and syndrome in the Python
// code of record chip_complete.py (package chip_complete_2026-12-19),
// filed under Brian Durgin's 2026-12-31 R3 ruling: Q9 goes into RTL
// alongside the Python simulation; the Python stays untouched.
// Each unit readout is a nine-state value 0-8 carried on 4 bits.
// syndrome1 = (unit1 - unit0) mod 9, syndrome2 = (unit2 - unit1) mod 9.
// Decision tree, identical to the Python decoder:
//   syndrome 00        : no fault, value passes through
//   syndrome s,0 s!=0  : unit0 disagrees, corrected value is unit1
//   syndrome 0,s s!=0  : unit2 disagrees, corrected value is unit0
//   s1 + s2 = 0 mod 9  : unit1 disagrees, corrected value is unit0
//   otherwise          : uncorrectable, readouts pass through unchanged
// A 3-unit repetition code corrects exactly one fault. Two or more
// faults are never silently returned as the original word by this
// decoder, but some multi-fault patterns alias onto a single-fault
// syndrome and are miscorrected; see README.md for the exact counts.
// Combinational: intended to sit under the CORRECT state of
// q9_control_fsm, whose correct_enable drives q9_qec_correct_stage.
// Paper and simulation only. No hardware was built or flashed.
`timescale 1ns/1ps
module q9_qec_decoder (
    input  wire [3:0] unit0,
    input  wire [3:0] unit1,
    input  wire [3:0] unit2,
    output wire [3:0] syndrome1,
    output wire [3:0] syndrome2,
    output wire       syndrome_nonzero,
    output wire       inputs_valid,
    output reg  [3:0] corrected0,
    output reg  [3:0] corrected1,
    output reg  [3:0] corrected2,
    output reg  [3:0] corrected_value,
    output reg  [2:0] fault_code,
    output wire       correctable
);
    localparam [2:0] FAULT_NONE         = 3'd0;
    localparam [2:0] FAULT_UNIT0        = 3'd1;
    localparam [2:0] FAULT_UNIT1        = 3'd2;
    localparam [2:0] FAULT_UNIT2        = 3'd3;
    localparam [2:0] FAULT_UNCORRECTABLE = 3'd4;

    function [3:0] sub_mod9;
        input [3:0] x;
        input [3:0] y;
        reg [4:0] t;
        begin
            t = {1'b0, x} + 5'd9 - {1'b0, y};
            if (t >= 5'd18)
                sub_mod9 = t - 5'd18;
            else if (t >= 5'd9)
                sub_mod9 = t - 5'd9;
            else
                sub_mod9 = t[3:0];
        end
    endfunction

    function [3:0] add_mod9;
        input [3:0] x;
        input [3:0] y;
        reg [4:0] t;
        begin
            t = {1'b0, x} + {1'b0, y};
            if (t >= 5'd9)
                add_mod9 = t - 5'd9;
            else
                add_mod9 = t[3:0];
        end
    endfunction

    wire [3:0] s1 = sub_mod9(unit1, unit0);
    wire [3:0] s2 = sub_mod9(unit2, unit1);
    wire [3:0] ssum = add_mod9(s1, s2);

    assign syndrome1 = s1;
    assign syndrome2 = s2;
    assign syndrome_nonzero = (s1 != 4'd0) || (s2 != 4'd0);
    assign inputs_valid = (unit0 <= 4'd8) && (unit1 <= 4'd8) && (unit2 <= 4'd8);
    assign correctable = (fault_code != FAULT_UNCORRECTABLE);

    always @(*) begin
        if (s1 == 4'd0 && s2 == 4'd0) begin
            corrected0 = unit0;
            corrected1 = unit0;
            corrected2 = unit0;
            corrected_value = unit0;
            fault_code = FAULT_NONE;
        end else if (s2 == 4'd0) begin
            corrected0 = unit1;
            corrected1 = unit1;
            corrected2 = unit1;
            corrected_value = unit1;
            fault_code = FAULT_UNIT0;
        end else if (s1 == 4'd0) begin
            corrected0 = unit0;
            corrected1 = unit0;
            corrected2 = unit0;
            corrected_value = unit0;
            fault_code = FAULT_UNIT2;
        end else if (ssum == 4'd0) begin
            corrected0 = unit0;
            corrected1 = unit0;
            corrected2 = unit0;
            corrected_value = unit0;
            fault_code = FAULT_UNIT1;
        end else begin
            corrected0 = unit0;
            corrected1 = unit1;
            corrected2 = unit2;
            corrected_value = unit0;
            fault_code = FAULT_UNCORRECTABLE;
        end
    end
endmodule
