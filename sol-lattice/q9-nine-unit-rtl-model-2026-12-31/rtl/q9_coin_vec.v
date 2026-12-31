// q9_coin_vec.v
// Classical fixed-point simulation of the Quantum Nine Prime C9 coin.
// C9 = (2/9) J9 - I9, so out[j] = (2/9) * sum_i(x[i]) - x[j].
// This is the same map as h9 in quantum_nine_prime.py, applied to the real
// and imaginary parts of a nine-amplitude unit vector separately.
// Amplitudes are signed 32-bit Q8.24 fixed point. Simulation model only:
// this is not a physical nine-state device.
`timescale 1ns/1ps
module q9_coin_vec (
    input  wire [287:0] in_re,
    input  wire [287:0] in_im,
    output wire [287:0] out_re,
    output wire [287:0] out_im
);
    integer j;
    reg signed [63:0] sum_re;
    reg signed [63:0] sum_im;
    reg signed [63:0] base_re;
    reg signed [63:0] base_im;
    reg [287:0] res_re;
    reg [287:0] res_im;

    function signed [63:0] round_div9;
        input signed [63:0] value;
        begin
            if (value >= 0)
                round_div9 = (value + 64'sd4) / 64'sd9;
            else
                round_div9 = (value - 64'sd4) / 64'sd9;
        end
    endfunction

    always @* begin
        sum_re = 64'sd0;
        sum_im = 64'sd0;
        for (j = 0; j < 9; j = j + 1) begin
            sum_re = sum_re + $signed(in_re[32*j +: 32]);
            sum_im = sum_im + $signed(in_im[32*j +: 32]);
        end
        base_re = round_div9(64'sd2 * sum_re);
        base_im = round_div9(64'sd2 * sum_im);
        for (j = 0; j < 9; j = j + 1) begin
            res_re[32*j +: 32] = base_re - $signed(in_re[32*j +: 32]);
            res_im[32*j +: 32] = base_im - $signed(in_im[32*j +: 32]);
        end
    end

    assign out_re = res_re;
    assign out_im = res_im;
endmodule

// q9_prob_vec.v
// Measurement probabilities p[j] = |x[j]|^2 for a nine-amplitude unit
// vector in signed Q8.24. Output is unsigned 32-bit Q2.30 per element.
module q9_prob_vec (
    input  wire [287:0] in_re,
    input  wire [287:0] in_im,
    output wire [287:0] prob
);
    integer j;
    reg [287:0] res;
    reg signed [63:0] re_v;
    reg signed [63:0] im_v;
    reg [63:0] mag2_q24;

    always @* begin
        for (j = 0; j < 9; j = j + 1) begin
            re_v = $signed(in_re[32*j +: 32]);
            im_v = $signed(in_im[32*j +: 32]);
            mag2_q24 = ((re_v * re_v) + (im_v * im_v) + 64'd8388608) >> 24;
            res[32*j +: 32] = mag2_q24[31:0] << 6;
        end
    end

    assign prob = res;
endmodule
