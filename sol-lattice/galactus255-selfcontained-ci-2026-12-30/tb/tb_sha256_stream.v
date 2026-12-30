`timescale 1ns/1ps
// KAT bench for sha256_stream: NIST FIPS 180-4 examples (incl. one million 'a'), plus boundary
// lengths whose expected digests come from Python hashlib.
module tb_sha256_stream;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
    reg start = 0, iv = 0, il = 0, fe = 0; reg [7:0] ib = 0;
    wire ir, done; wire [255:0] dig;
    sha256_stream dut(.clk(clk),.rst(rst),.start(start),.in_valid(iv),.in_byte(ib),.in_last(il),
                      .finish_empty(fe),.in_ready(ir),.done(done),.digest(dig));
    integer pass = 0, fail = 0, nmsg, i, cyc; reg [7:0] msg [0:4095]; reg fill_a;
    task feed(input integer n);
    begin
        @(negedge clk); start = 1; @(negedge clk); start = 0;
        if (n == 0) begin fe = 1; @(negedge clk); fe = 0; end
        for (i = 0; i < n; i = i + 1) begin
            iv = 1; ib = fill_a ? 8'h61 : msg[i]; il = (i == n - 1);
            while (!ir) @(negedge clk);
            @(negedge clk);
        end
        iv = 0; il = 0; cyc = 0;
        while (!done && cyc < 2000) begin @(negedge clk); cyc = cyc + 1; end
    end
    endtask
    task run_msg(input [8*24-1:0] name, input [255:0] exp);
    begin
        feed(nmsg);
        if (done && dig === exp) begin pass = pass + 1; $display("PASS sha256_stream %0s (%0d bytes)", name, nmsg); end
        else begin fail = fail + 1; $display("FAIL sha256_stream %0s got %h exp %h", name, dig, exp); end
    end
    endtask
    initial begin
        fill_a = 0; repeat (3) @(negedge clk); rst = 0;
        // NIST FIPS 180-4 / CSRC example values
        nmsg = 3; msg[0] = "a"; msg[1] = "b"; msg[2] = "c";
        run_msg("NIST abc", 256'hba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad);
        nmsg = 0; run_msg("NIST empty", 256'he3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855);
        begin : m448 reg [8*56-1:0] s; s = "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq";
            nmsg = 56; for (i = 0; i < 56; i = i + 1) msg[i] = s[8*(55-i) +: 8]; end
        run_msg("NIST 448-bit", 256'h248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1);
        begin : m896 reg [8*112-1:0] s;
            s = "abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmnhijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu";
            nmsg = 112; for (i = 0; i < 112; i = i + 1) msg[i] = s[8*(111-i) +: 8]; end
        run_msg("NIST 896-bit", 256'hcf5b16a778af8380036ce59e7b0492370b249b11e8f07a51afac45037afee9d1);
        fill_a = 1; nmsg = 1000000;
        run_msg("NIST million-a", 256'hcdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0);
        fill_a = 0;
`include "sha_stream_vectors.vh"
        $display("RESULT tb_sha256_stream pass=%0d fail=%0d", pass, fail);
        $finish;
    end
endmodule
