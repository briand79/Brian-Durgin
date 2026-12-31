// tb_verify: full ML-DSA-87 verify bench over the byte-load interface.
// Plusargs: PK, SIG, MSG, CTX (memh names), MLEN, CLEN, EXPECT (0/1), CASE.
`timescale 1ns/1ps
module tb_verify;
    reg clk = 0;
    reg rst = 1;
    reg load_clear = 0;
    reg load_valid = 0;
    reg [1:0] load_sel = 0;
    reg [7:0] load_byte = 0;
    reg [8:0] msg_len = 0;
    reg [7:0] ctx_len = 0;
    reg start = 0;
    wire busy;
    wire done;
    wire valid;

    mldsa87_verify_top dut (
        .clk(clk), .rst(rst), .load_clear(load_clear), .load_valid(load_valid),
        .load_sel(load_sel), .load_byte(load_byte), .msg_len(msg_len),
        .ctx_len(ctx_len), .start(start), .busy(busy), .done(done), .valid(valid)
    );

    always #5 clk = ~clk;

    reg [7:0] pk_data [0:2591];
    reg [7:0] sig_data [0:4626];
    reg [7:0] msg_data [0:255];
    reg [7:0] ctx_data [0:254];
    reg [8*256:1] pk_name, sig_name, msg_name, ctx_name, case_name;
    integer mlen, clen, expect, i;

    task send_byte;
        input [1:0] sel;
        input [7:0] b;
        begin
            @(negedge clk);
            load_sel = sel;
            load_byte = b;
            load_valid = 1;
            @(negedge clk);
            load_valid = 0;
        end
    endtask

    initial begin
        if (!$value$plusargs("PK=%s", pk_name)) pk_name = "pk.memh";
        if (!$value$plusargs("SIG=%s", sig_name)) sig_name = "sig.memh";
        if (!$value$plusargs("MSG=%s", msg_name)) msg_name = "msg.memh";
        if (!$value$plusargs("CTX=%s", ctx_name)) ctx_name = "ctx.memh";
        if (!$value$plusargs("CASE=%s", case_name)) case_name = "case";
        if (!$value$plusargs("MLEN=%d", mlen)) mlen = 0;
        if (!$value$plusargs("CLEN=%d", clen)) clen = 0;
        if (!$value$plusargs("EXPECT=%d", expect)) expect = 1;
        $readmemh(pk_name, pk_data);
        $readmemh(sig_name, sig_data);
        $readmemh(msg_name, msg_data);
        $readmemh(ctx_name, ctx_data);
        repeat (4) @(posedge clk);
        @(negedge clk);
        rst = 0;
        load_clear = 1;
        @(negedge clk);
        load_clear = 0;
        for (i = 0; i < 2592; i = i + 1)
            send_byte(2'd0, pk_data[i]);
        for (i = 0; i < 4627; i = i + 1)
            send_byte(2'd1, sig_data[i]);
        for (i = 0; i < mlen; i = i + 1)
            send_byte(2'd2, msg_data[i]);
        for (i = 0; i < clen; i = i + 1)
            send_byte(2'd3, ctx_data[i]);
        @(negedge clk);
        msg_len = mlen[8:0];
        ctx_len = clen[7:0];
        start = 1;
        @(negedge clk);
        start = 0;
        while (!done) @(negedge clk);
        @(negedge clk);
        if (valid == expect[0])
            $display("TB_VERIFY PASS case=%0s expect=%0d got=%0d", case_name, expect, valid);
        else
            $display("TB_VERIFY FAIL case=%0s expect=%0d got=%0d", case_name, expect, valid);
        $finish;
    end

    initial begin
        #20000000000;
        $display("TB_VERIFY TIMEOUT case=%0s", case_name);
        $finish;
    end
endmodule
