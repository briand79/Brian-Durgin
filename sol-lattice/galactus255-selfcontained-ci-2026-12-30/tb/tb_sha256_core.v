// Self-checking SHA-256 testbench: NIST FIPS 180-4 example vectors (multi-block chaining included).
`timescale 1ns/1ps
module tb_sha256_core;
    reg clk=0, rst=1, init=0, next=0; reg [511:0] blk;
    wire ready, dv; wire [255:0] dig;
    sha256_core dut(.clk(clk),.rst(rst),.init(init),.next(next),.block(blk),.ready(ready),.digest(dig),.digest_valid(dv));
    always #5 clk = ~clk;
    integer pass=0, fail=0, nblk, k, cyc;
    reg [511:0] blocks [0:3];
    task run_vec(input [8*16-1:0] name, input [255:0] exp);
    begin
        for (k=0;k<nblk;k=k+1) begin
            @(negedge clk); blk = blocks[k]; init = (k==0); next = (k!=0);
            @(negedge clk); init=0; next=0; cyc=1;
            while (!dv) begin @(negedge clk); cyc=cyc+1; end
        end
        if (dig === exp) begin pass=pass+1; $display("PASS sha256 %0s (%0d block(s), %0d cycles/block)", name, nblk, cyc); end
        else begin fail=fail+1; $display("FAIL sha256 %0s got %h exp %h", name, dig, exp); end
    end
    endtask
    initial begin
        repeat(3) @(negedge clk); rst=0;
`include "sha256_vectors.vh"
        // literal NIST-published digests (independent of the generator script)
        nblk=1; blocks[0]=512'h61626380000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000018;
        run_vec("abc-literal", 256'hba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad);
        $display("RESULT tb_sha256_core pass=%0d fail=%0d", pass, fail);
        $finish;
    end
endmodule
