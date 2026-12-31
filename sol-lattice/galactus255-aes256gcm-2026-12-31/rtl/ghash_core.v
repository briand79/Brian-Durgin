// Galactus-255 FPGA prototype - Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
// ghash_core: one GHASH step, Y = (Y xor block) * H in GF(2^128), per NIST SP 800-38D
// section 6.3. The multiply is the spec's bit-serial Algorithm 1 unrolled
// combinationally (128 shift-and-reduce steps, R = 11100001 || 0^120).
// Byte convention matches aes256_core: block[127:120] is the first byte.
`timescale 1ns/1ps
`default_nettype none
module ghash_core (
    input  wire [127:0] y_in,
    input  wire [127:0] block_in,
    input  wire [127:0] h,
    output wire [127:0] y_out
);
    function [127:0] gf_mul(input [127:0] x, input [127:0] y);
        reg [127:0] z, v;
        integer i;
        begin
            z = 128'd0;
            v = y;
            for (i = 0; i < 128; i = i + 1) begin
                if (x[127 - i]) z = z ^ v;
                v = v[0] ? ((v >> 1) ^ 128'he1000000000000000000000000000000) : (v >> 1);
            end
            gf_mul = z;
        end
    endfunction

    assign y_out = gf_mul(y_in ^ block_in, h);
endmodule
