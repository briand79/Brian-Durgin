`timescale 1ns/1ps
// KAT bench for lms_verify: RFC 8554 Appendix F Test Case 1 and Test Case 2 (HSS, L=2) and
// negative variants (flipped bits, wrong message, wrong leaf, wrong path, truncation, type errors).
module tb_lms_verify;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
    reg start = 0; reg [12:0] sl = 0, ml = 0; wire [12:0] ra; reg [7:0] rd; wire busy, done, ok; wire [3:0] err;
    reg [7:0] mem [0:8191];
    always @(posedge clk) rd <= mem[ra];
    lms_verify dut(.clk(clk),.rst(rst),.start(start),.pk_off(13'h000),.sig_off(13'h400),.sig_len(sl),
                   .msg_off(13'h100),.msg_len(ml),.ram_addr(ra),.ram_rdata(rd),.busy(busy),.done(done),.ok(ok),.err(err));
    integer pass = 0, fail = 0, cyc;
    task run_case(input [8*48-1:0] name, input [8*24-1:0] fn, input integer slen, input integer mlen,
                  input exp_ok, input integer exp_err);
    begin
        $readmemh(fn, mem); sl = slen; ml = mlen;
        @(negedge clk); start = 1; @(negedge clk); start = 0; cyc = 1;
        while (!done && cyc < 5000000) begin @(negedge clk); cyc = cyc + 1; end
        if (done && ok === exp_ok && err == exp_err) begin
            pass = pass + 1; $display("PASS lms_verify %0s (ok=%0d err=%0d, %0d cycles)", name, ok, err, cyc);
        end else begin
            fail = fail + 1; $display("FAIL lms_verify %0s (done=%0d ok=%0d err=%0d exp ok=%0d err=%0d)", name, done, ok, err, exp_ok, exp_err);
        end
    end
    endtask
    initial begin
        repeat (3) @(negedge clk); rst = 0;
`include "lms_cases.vh"
        $display("RESULT tb_lms_verify pass=%0d fail=%0d", pass, fail);
        $finish;
    end
endmodule
