module q9_c9_scalar (
    input wire signed [63:0] j9,
    input wire signed [63:0] i9,
    output wire signed [63:0] c9_x9,
    output wire valid
);
    wire j9_ok;
    wire i9_ok;
    assign j9_ok = (j9 <= 64'sd1000000000000) && (j9 >= -64'sd1000000000000);
    assign i9_ok = (i9 <= 64'sd1000000000000) && (i9 >= -64'sd1000000000000);
    assign valid = j9_ok && i9_ok;
    assign c9_x9 = valid ? ((j9 <<< 1) - (i9 * 64'sd9)) : 64'sd0;
endmodule

module q9_parity_core (
    input wire signed [31:0] q0,
    input wire signed [31:0] q1,
    input wire signed [31:0] q2,
    input wire signed [31:0] q3,
    input wire signed [31:0] q4,
    input wire signed [31:0] q5,
    input wire signed [31:0] q6,
    input wire signed [31:0] q7,
    input wire signed [31:0] q8,
    output wire signed [63:0] j9,
    output wire signed [63:0] c0_x9,
    output wire signed [63:0] c1_x9,
    output wire signed [63:0] c2_x9,
    output wire signed [63:0] c3_x9,
    output wire signed [63:0] c4_x9,
    output wire signed [63:0] c5_x9,
    output wire signed [63:0] c6_x9,
    output wire signed [63:0] c7_x9,
    output wire signed [63:0] c8_x9,
    output wire valid
);
    wire signed [63:0] x0;
    wire signed [63:0] x1;
    wire signed [63:0] x2;
    wire signed [63:0] x3;
    wire signed [63:0] x4;
    wire signed [63:0] x5;
    wire signed [63:0] x6;
    wire signed [63:0] x7;
    wire signed [63:0] x8;
    wire signed [63:0] sum9;
    assign x0 = {{32{q0[31]}}, q0};
    assign x1 = {{32{q1[31]}}, q1};
    assign x2 = {{32{q2[31]}}, q2};
    assign x3 = {{32{q3[31]}}, q3};
    assign x4 = {{32{q4[31]}}, q4};
    assign x5 = {{32{q5[31]}}, q5};
    assign x6 = {{32{q6[31]}}, q6};
    assign x7 = {{32{q7[31]}}, q7};
    assign x8 = {{32{q8[31]}}, q8};
    assign sum9 = x0 + x1 + x2 + x3 + x4 + x5 + x6 + x7 + x8;
    assign valid = (x0 <= 64'sd1000000000) && (x0 >= -64'sd1000000000) && (x1 <= 64'sd1000000000) && (x1 >= -64'sd1000000000) && (x2 <= 64'sd1000000000) && (x2 >= -64'sd1000000000) && (x3 <= 64'sd1000000000) && (x3 >= -64'sd1000000000) && (x4 <= 64'sd1000000000) && (x4 >= -64'sd1000000000) && (x5 <= 64'sd1000000000) && (x5 >= -64'sd1000000000) && (x6 <= 64'sd1000000000) && (x6 >= -64'sd1000000000) && (x7 <= 64'sd1000000000) && (x7 >= -64'sd1000000000) && (x8 <= 64'sd1000000000) && (x8 >= -64'sd1000000000);
    assign j9 = valid ? sum9 : 64'sd0;
    assign c0_x9 = valid ? ((sum9 <<< 1) - (x0 * 64'sd9)) : 64'sd0;
    assign c1_x9 = valid ? ((sum9 <<< 1) - (x1 * 64'sd9)) : 64'sd0;
    assign c2_x9 = valid ? ((sum9 <<< 1) - (x2 * 64'sd9)) : 64'sd0;
    assign c3_x9 = valid ? ((sum9 <<< 1) - (x3 * 64'sd9)) : 64'sd0;
    assign c4_x9 = valid ? ((sum9 <<< 1) - (x4 * 64'sd9)) : 64'sd0;
    assign c5_x9 = valid ? ((sum9 <<< 1) - (x5 * 64'sd9)) : 64'sd0;
    assign c6_x9 = valid ? ((sum9 <<< 1) - (x6 * 64'sd9)) : 64'sd0;
    assign c7_x9 = valid ? ((sum9 <<< 1) - (x7 * 64'sd9)) : 64'sd0;
    assign c8_x9 = valid ? ((sum9 <<< 1) - (x8 * 64'sd9)) : 64'sd0;
endmodule
