// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// chacha20_core: RFC 8439 ChaCha20 block function. 4 quarter-rounds in parallel, half a
// quarter-round per clock: 40 round cycles + 1 final add. Byte k of the keystream block is
// block_out[8k+7:8k] (little-endian serialisation, as RFC 8439 2.3).
// key[8k+7:8k] = key byte k, nonce[8k+7:8k] = nonce byte k.
`default_nettype none
module chacha20_core (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [255:0] key,
    input  wire [31:0]  counter,
    input  wire [95:0]  nonce,
    output reg          done,
    output reg  [511:0] block_out,
    output wire         busy
);
    reg [31:0] x [0:15];
    reg [31:0] s [0:15];
    reg [5:0]  step;     // 0..39
    reg        run;
    assign busy = run;
    function [31:0] rl(input [31:0] v, input [4:0] n); rl = (v << n) | (v >> (6'd32 - {1'b0,n})); endfunction
    // half quarter-round: phase 0 uses rotations 16/12, phase 1 uses 8/7
    function [127:0] hq(input [31:0] a, input [31:0] b, input [31:0] c, input [31:0] d, input ph);
        reg [31:0] a1, b1, c1, d1;
        begin
            a1 = a + b; d1 = ph ? rl(d ^ a1, 8) : rl(d ^ a1, 16);
            c1 = c + d1; b1 = ph ? rl(b ^ c1, 7) : rl(b ^ c1, 12);
            hq = {a1, b1, c1, d1};
        end
    endfunction
    wire ph   = step[0];
    wire diag = step[1];
    // operands: column round (0,4,8,12)(1,5,9,13)(2,6,10,14)(3,7,11,15),
    // diagonal round (0,5,10,15)(1,6,11,12)(2,7,8,13)(3,4,9,14); muxed in, demuxed out with constant indices
    wire [31:0] b0 = diag ? x[5]  : x[4],  b1 = diag ? x[6]  : x[5],  b2 = diag ? x[7]  : x[6],  b3 = diag ? x[4]  : x[7];
    wire [31:0] c0 = diag ? x[10] : x[8],  c1 = diag ? x[11] : x[9],  c2 = diag ? x[8]  : x[10], c3 = diag ? x[9]  : x[11];
    wire [31:0] d0 = diag ? x[15] : x[12], d1 = diag ? x[12] : x[13], d2 = diag ? x[13] : x[14], d3 = diag ? x[14] : x[15];
    wire [127:0] q0 = hq(x[0], b0, c0, d0, ph);
    wire [127:0] q1 = hq(x[1], b1, c1, d1, ph);
    wire [127:0] q2 = hq(x[2], b2, c2, d2, ph);
    wire [127:0] q3 = hq(x[3], b3, c3, d3, ph);
    integer i;
    always @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            run <= 1'b0; step <= 6'd0; block_out <= 512'd0;
            for (i=0;i<16;i=i+1) begin x[i] <= 32'd0; s[i] <= 32'd0; end
        end else if (start && !run) begin
            s[0]<=32'h61707865; s[1]<=32'h3320646e; s[2]<=32'h79622d32; s[3]<=32'h6b206574;
            x[0]<=32'h61707865; x[1]<=32'h3320646e; x[2]<=32'h79622d32; x[3]<=32'h6b206574;
            for (i=0;i<8;i=i+1) begin s[4+i] <= key[32*i +: 32]; x[4+i] <= key[32*i +: 32]; end
            s[12] <= counter; x[12] <= counter;
            for (i=0;i<3;i=i+1) begin s[13+i] <= nonce[32*i +: 32]; x[13+i] <= nonce[32*i +: 32]; end
            step <= 6'd0; run <= 1'b1;
        end else if (run) begin
            if (step == 6'd40) begin
                for (i=0;i<16;i=i+1) block_out[32*i +: 32] <= x[i] + s[i];
                done <= 1'b1; run <= 1'b0;
            end else begin
                x[0] <= q0[127:96]; x[1] <= q1[127:96]; x[2] <= q2[127:96]; x[3] <= q3[127:96];
                if (!diag) begin
                    x[4] <= q0[95:64]; x[8]  <= q0[63:32]; x[12] <= q0[31:0];
                    x[5] <= q1[95:64]; x[9]  <= q1[63:32]; x[13] <= q1[31:0];
                    x[6] <= q2[95:64]; x[10] <= q2[63:32]; x[14] <= q2[31:0];
                    x[7] <= q3[95:64]; x[11] <= q3[63:32]; x[15] <= q3[31:0];
                end else begin
                    x[5] <= q0[95:64]; x[10] <= q0[63:32]; x[15] <= q0[31:0];
                    x[6] <= q1[95:64]; x[11] <= q1[63:32]; x[12] <= q1[31:0];
                    x[7] <= q2[95:64]; x[8]  <= q2[63:32]; x[13] <= q2[31:0];
                    x[4] <= q3[95:64]; x[9]  <= q3[63:32]; x[14] <= q3[31:0];
                end
                step <= step + 6'd1;
            end
        end
    end
endmodule
`default_nettype wire
