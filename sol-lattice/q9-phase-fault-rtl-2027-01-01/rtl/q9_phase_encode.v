// q9_phase_encode.v
// Quantum Nine Prime nine-unit product-code encoder: four data
// symbols placed in the top-left 2 by 2 of a 3 by 3 grid over Z9,
// five check symbols chosen so every row sum and every column sum
// is 0 mod 9. RTL counterpart of encode in the Python code of
// record q9_phase_fault.py (package
// q9_phase_fault_correction_2026-12-19), filed under Brian
// Durgin's 2026-12-31 R3 ruling: Q9 goes into RTL alongside the
// Python simulation; the Python stays untouched.
// Grid layout, row major, exactly as the Python builds it:
//   unit0 = data0        unit1 = data1        unit2 = -(data0 + data1)
//   unit3 = data2        unit4 = data3        unit5 = -(data2 + data3)
//   unit6 = -(data0 + data2)   unit7 = -(data1 + data3)
//   unit8 = -(unit2 + unit5)
// all arithmetic mod 9. The encoder serves both bases of the code:
// the shift layer reads the word in the computational basis, the
// phase layer reads the per-unit Fourier transform of the same
// word. Data symbols above 8 are outside the code: inputs_valid
// goes low (the Python raises on them).
// Combinational. Paper and simulation only. No hardware was built
// or flashed.
`timescale 1ns/1ps
module q9_phase_encode (
    input  wire [3:0] data0,
    input  wire [3:0] data1,
    input  wire [3:0] data2,
    input  wire [3:0] data3,
    output wire [3:0] unit0,
    output wire [3:0] unit1,
    output wire [3:0] unit2,
    output wire [3:0] unit3,
    output wire [3:0] unit4,
    output wire [3:0] unit5,
    output wire [3:0] unit6,
    output wire [3:0] unit7,
    output wire [3:0] unit8,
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

    function [3:0] neg_mod9;
        input [3:0] x;
        begin
            neg_mod9 = (x == 4'd0) ? 4'd0 : (4'd9 - x);
        end
    endfunction

    wire [3:0] check2 = neg_mod9(add_mod9(data0, data1));
    wire [3:0] check5 = neg_mod9(add_mod9(data2, data3));
    wire [3:0] check6 = neg_mod9(add_mod9(data0, data2));
    wire [3:0] check7 = neg_mod9(add_mod9(data1, data3));
    wire [3:0] check8 = neg_mod9(add_mod9(check2, check5));

    assign unit0 = data0;
    assign unit1 = data1;
    assign unit2 = check2;
    assign unit3 = data2;
    assign unit4 = data3;
    assign unit5 = check5;
    assign unit6 = check6;
    assign unit7 = check7;
    assign unit8 = check8;
    assign inputs_valid = (data0 <= 4'd8) && (data1 <= 4'd8)
                       && (data2 <= 4'd8) && (data3 <= 4'd8);
endmodule
