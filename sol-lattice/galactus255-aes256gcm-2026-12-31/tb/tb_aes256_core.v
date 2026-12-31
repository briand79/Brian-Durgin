`timescale 1ns/1ps
// KAT bench for aes256_core: FIPS-197 Appendix C.3 AES-256 example and the
// all-zero AES-256 vector, plus a GHASH cross-check from GCM test case 14
// (H = AES-256 zero-key encryption of the zero block).
module tb_aes256_core;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
    integer pass = 0, fail = 0, cyc;
    task chk(input c, input [8*64-1:0] name);
    begin if (c === 1'b1) begin pass = pass + 1; $display("PASS %0s", name); end
          else begin fail = fail + 1; $display("FAIL %0s", name); end end
    endtask
    reg s = 0; reg [255:0] k = 0; reg [127:0] bin = 0;
    wire d, b; wire [127:0] bout;
    aes256_core u(.clk(clk),.rst(rst),.start(s),.key(k),.block_in(bin),.done(d),.block_out(bout),.busy(b));
    task run_aes(input [8*32-1:0] name, input [255:0] kk, input [127:0] bb, input [127:0] exp);
    begin
        k = kk; bin = bb; @(negedge clk); s = 1; @(negedge clk); s = 0;
        cyc = 0; while (!d && cyc < 200) begin @(negedge clk); cyc = cyc + 1; end
        chk(d && bout === exp, name);
        if (bout !== exp) $display("  got %h exp %h", bout, exp);
    end
    endtask
    wire [127:0] gh_out;
    ghash_core u_gh(.y_in(128'd0), .block_in(128'hcea7403d4d606b6e074ec5d3baf39d18),
                    .h(128'hdc95c078a2408989ad48a21492842087), .y_out(gh_out));
    initial begin
        repeat (3) @(negedge clk); rst = 0;
        run_aes("aes256 FIPS-197 C.3",
                256'h000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f,
                128'h00112233445566778899aabbccddeeff,
                128'h8ea2b7ca516745bfeafc49904b496089);
        run_aes("aes256 zero key zero block",
                256'd0, 128'd0,
                128'hdc95c078a2408989ad48a21492842087);
        // GHASH step from case 14: GHASH(H, {}, C) then the length block step is
        // covered end to end by tb_aes256_gcm; here the raw multiply is checked
        // against the value that produces the published case 14 tag.
        #1 chk(gh_out === 128'hfd6ab7586e556dba06d69cfe6223b262, "ghash case14 first block multiply");
        $display("RESULT tb_aes256_core pass=%0d fail=%0d", pass, fail);
        if (fail == 0) $display("TB_AES256_CORE PASS"); else $display("TB_AES256_CORE FAIL");
        $finish;
    end
endmodule
