// q9_phase_corrector.v
// Quantum Nine Prime single phase-fault corrector, word level.
// RTL counterpart of the word-level core of correct_phase_state in
// the Python code of record q9_phase_fault.py (package
// q9_phase_fault_correction_2026-12-19), filed under Brian Durgin's
// 2026-12-31 R3 ruling: Q9 goes into RTL alongside the Python
// simulation; the Python stays untouched.
// The input word is the Fourier-decoded word: each unit's digit after
// the per-unit inverse Fourier transform. A phase fault of exponent
// e at one unit is a shift of +e on that unit's decoded digit, so the
// word carries one wrong digit and the row and column sums of
// q9_phase_syndrome name it. Decision, identical to the Python
// decoder (whose dual syndrome table holds exactly the 72 syndromes
// of this single-error form, 0 collisions):
//   all sums zero            : CLEAN, word passes through
//   one bad row r, one bad col c, row_sum[r] == col_sum[c] == delta:
//       fault at unit 3*r + c, corrected digit is the input digit
//       minus delta mod 9, correction_value is -delta mod 9,
//       status CORRECTED
//   anything else            : DETECTED_UNCORRECTABLE, word passes
//       through unchanged; the corrector never guesses
// status_code: 0 CLEAN, 1 CORRECTED, 2 DETECTED_UNCORRECTABLE. The
// Python word-level statuses are CLEAN / CORRECTED_SINGLE /
// DETECTED_UNCORRECTABLE for correct_shift and CLEAN /
// CORRECTED_SINGLE_PHASE / DETECTED_UNCORRECTABLE for the phase
// path; at the word level the two are the same function, and code 1
// covers both correction labels. fault_position and
// correction_value are only meaningful when status_code is
// CORRECTED. Double phase faults always land on DETECTED (proved by
// exhaustion over the code in the bench: a two-digit error can never
// take the single-error syndrome form). Some three-digit errors do
// alias onto a single-error syndrome and are miscorrected; the exact
// counts are in README.md, and no decoder reading only this
// syndrome can avoid them.
// Combinational. Paper and simulation only. No hardware was built
// or flashed.
`timescale 1ns/1ps
module q9_phase_corrector (
    input  wire [3:0] unit0,
    input  wire [3:0] unit1,
    input  wire [3:0] unit2,
    input  wire [3:0] unit3,
    input  wire [3:0] unit4,
    input  wire [3:0] unit5,
    input  wire [3:0] unit6,
    input  wire [3:0] unit7,
    input  wire [3:0] unit8,
    output wire [3:0] row_sum0,
    output wire [3:0] row_sum1,
    output wire [3:0] row_sum2,
    output wire [3:0] col_sum0,
    output wire [3:0] col_sum1,
    output wire [3:0] col_sum2,
    output wire       syndrome_nonzero,
    output wire       inputs_valid,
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
    output wire       correctable
);
    localparam [1:0] STATUS_CLEAN     = 2'd0;
    localparam [1:0] STATUS_CORRECTED = 2'd1;
    localparam [1:0] STATUS_DETECTED  = 2'd2;

    function [3:0] sub_mod9;
        input [3:0] x;
        input [3:0] y;
        reg [4:0] t;
        begin
            t = {1'b0, x} + 5'd9 - {1'b0, y};
            if (t >= 5'd18)
                t = t - 5'd18;
            else if (t >= 5'd9)
                t = t - 5'd9;
            sub_mod9 = t[3:0];
        end
    endfunction

    wire syndrome_zero;

    q9_phase_syndrome syndrome (
        .unit0(unit0), .unit1(unit1), .unit2(unit2),
        .unit3(unit3), .unit4(unit4), .unit5(unit5),
        .unit6(unit6), .unit7(unit7), .unit8(unit8),
        .row_sum0(row_sum0), .row_sum1(row_sum1), .row_sum2(row_sum2),
        .col_sum0(col_sum0), .col_sum1(col_sum1), .col_sum2(col_sum2),
        .syndrome_zero(syndrome_zero), .inputs_valid(inputs_valid)
    );

    assign syndrome_nonzero = !syndrome_zero;
    assign correctable = (status_code != STATUS_DETECTED);

    wire       row_bad0 = (row_sum0 != 4'd0);
    wire       row_bad1 = (row_sum1 != 4'd0);
    wire       row_bad2 = (row_sum2 != 4'd0);
    wire       col_bad0 = (col_sum0 != 4'd0);
    wire       col_bad1 = (col_sum1 != 4'd0);
    wire       col_bad2 = (col_sum2 != 4'd0);
    wire [1:0] row_bad_count = {1'b0, row_bad0} + {1'b0, row_bad1}
                             + {1'b0, row_bad2};
    wire [1:0] col_bad_count = {1'b0, col_bad0} + {1'b0, col_bad1}
                             + {1'b0, col_bad2};
    wire [1:0] bad_row = row_bad0 ? 2'd0 : row_bad1 ? 2'd1 : 2'd2;
    wire [1:0] bad_col = col_bad0 ? 2'd0 : col_bad1 ? 2'd1 : 2'd2;
    wire [3:0] row_delta = row_bad0 ? row_sum0
                         : row_bad1 ? row_sum1 : row_sum2;
    wire [3:0] col_delta = col_bad0 ? col_sum0
                         : col_bad1 ? col_sum1 : col_sum2;
    wire       single_error = (row_bad_count == 2'd1)
                           && (col_bad_count == 2'd1)
                           && (row_delta == col_delta);
    wire [3:0] position = (bad_row == 2'd0) ? {2'b00, bad_col}
                        : (bad_row == 2'd1) ? (4'd3 + {2'b00, bad_col})
                        :                     (4'd6 + {2'b00, bad_col});

    reg [3:0] target_digit;
    always @(*) begin
        case (position)
            4'd0: target_digit = unit0;
            4'd1: target_digit = unit1;
            4'd2: target_digit = unit2;
            4'd3: target_digit = unit3;
            4'd4: target_digit = unit4;
            4'd5: target_digit = unit5;
            4'd6: target_digit = unit6;
            4'd7: target_digit = unit7;
            default: target_digit = unit8;
        endcase
    end
    wire [3:0] fixed_digit = sub_mod9(target_digit, row_delta);

    always @(*) begin
        corrected0 = unit0;
        corrected1 = unit1;
        corrected2 = unit2;
        corrected3 = unit3;
        corrected4 = unit4;
        corrected5 = unit5;
        corrected6 = unit6;
        corrected7 = unit7;
        corrected8 = unit8;
        fault_position = 4'd0;
        correction_value = 4'd0;
        if (syndrome_zero) begin
            status_code = STATUS_CLEAN;
        end else if (single_error) begin
            status_code = STATUS_CORRECTED;
            fault_position = position;
            correction_value = (row_delta == 4'd0) ? 4'd0
                             : (4'd9 - row_delta);
            case (position)
                4'd0: corrected0 = fixed_digit;
                4'd1: corrected1 = fixed_digit;
                4'd2: corrected2 = fixed_digit;
                4'd3: corrected3 = fixed_digit;
                4'd4: corrected4 = fixed_digit;
                4'd5: corrected5 = fixed_digit;
                4'd6: corrected6 = fixed_digit;
                4'd7: corrected7 = fixed_digit;
                default: corrected8 = fixed_digit;
            endcase
        end else begin
            status_code = STATUS_DETECTED;
        end
    end
endmodule
