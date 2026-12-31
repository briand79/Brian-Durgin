// q9_sum_gate.v
// Entangling SUM gate modulo 9 from chip_complete.py (sum_gate):
// |a, b> -> |a, (a + b) mod 9>. Combinational, exact integer arithmetic.
// Inputs are nine-state symbols 0..8 in 4 bits. Simulation model only.
`timescale 1ns/1ps
module q9_sum_gate (
    input  wire [3:0] a,
    input  wire [3:0] b,
    output wire [3:0] out_a,
    output wire [3:0] out_b
);
    wire [4:0] total = {1'b0, a} + {1'b0, b};
    assign out_a = a;
    assign out_b = (total >= 5'd9) ? (total - 5'd9) : total[3:0];
endmodule
