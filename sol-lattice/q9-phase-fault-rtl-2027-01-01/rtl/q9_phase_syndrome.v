// q9_phase_syndrome.v
// Quantum Nine Prime nine-unit product-code syndrome: the row and
// column sums mod 9 of a nine-symbol word read as a 3 by 3 grid.
// RTL counterpart of syndrome in the Python code of record
// q9_phase_fault.py (package q9_phase_fault_correction_2026-12-19),
// filed under Brian Durgin's 2026-12-31 R3 ruling: Q9 goes into RTL
// alongside the Python simulation; the Python stays untouched.
// The same six sums serve both bases: on a computational-basis word
// they are the shift-fault syndrome, and on the Fourier-decoded word
// they are the dual syndrome that names a phase fault, because the
// inverse Fourier transform conjugates a phase fault of exponent e
// into a pure shift of the same amount e (verified numerically in
// the Python model, max deviation 6.66e-16).
// Each unit holds a nine-state value 0-8 carried on 4 bits. Readouts
// above 8 are outside the code: inputs_valid goes low (the Python
// raises on them); the mod-9 arithmetic result for such inputs is
// not part of the code's behaviour.
// Combinational. Paper and simulation only. No hardware was built
// or flashed.
`timescale 1ns/1ps
module q9_phase_syndrome (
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
    output wire       syndrome_zero,
    output wire       inputs_valid
);
    function [3:0] add_mod9;
        input [3:0] x;
        input [3:0] y;
        reg [4:0] t;
        begin
            t = {1'b0, x} + {1'b0, y};
            if (t >= 5'd9)
                t = t - 5'd9;
            add_mod9 = t[3:0];
        end
    endfunction

    assign row_sum0 = add_mod9(add_mod9(unit0, unit1), unit2);
    assign row_sum1 = add_mod9(add_mod9(unit3, unit4), unit5);
    assign row_sum2 = add_mod9(add_mod9(unit6, unit7), unit8);
    assign col_sum0 = add_mod9(add_mod9(unit0, unit3), unit6);
    assign col_sum1 = add_mod9(add_mod9(unit1, unit4), unit7);
    assign col_sum2 = add_mod9(add_mod9(unit2, unit5), unit8);

    assign syndrome_zero = (row_sum0 == 4'd0) && (row_sum1 == 4'd0)
                        && (row_sum2 == 4'd0) && (col_sum0 == 4'd0)
                        && (col_sum1 == 4'd0) && (col_sum2 == 4'd0);
    assign inputs_valid = (unit0 <= 4'd8) && (unit1 <= 4'd8)
                       && (unit2 <= 4'd8) && (unit3 <= 4'd8)
                       && (unit4 <= 4'd8) && (unit5 <= 4'd8)
                       && (unit6 <= 4'd8) && (unit7 <= 4'd8)
                       && (unit8 <= 4'd8);
endmodule
