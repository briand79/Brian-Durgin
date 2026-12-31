// tb_shake: generic shake_sponge bench. Plusargs: MODE, ILEN, OLEN, IN, EXP.
`timescale 1ns/1ps
module tb_shake;
    reg clk = 0;
    reg rst = 1;
    reg start = 0;
    reg [1:0] mode = 0;
    reg in_valid = 0;
    reg [7:0] in_byte = 0;
    wire in_ready;
    reg absorb_done = 0;
    wire out_valid;
    wire [7:0] out_byte;
    reg out_ready = 0;
    reg finish = 0;
    wire busy;

    shake_sponge dut (
        .clk(clk), .rst(rst), .start(start), .mode(mode),
        .in_valid(in_valid), .in_byte(in_byte), .in_ready(in_ready),
        .absorb_done(absorb_done), .out_valid(out_valid), .out_byte(out_byte),
        .out_ready(out_ready), .finish(finish), .busy(busy)
    );

    always #5 clk = ~clk;

    reg [7:0] in_data [0:4095];
    reg [7:0] exp_data [0:4095];
    reg [8*256:1] in_name;
    reg [8*256:1] exp_name;
    integer ilen, olen, mode_i, i, errors, got;

    initial begin
        if (!$value$plusargs("MODE=%d", mode_i)) mode_i = 0;
        if (!$value$plusargs("ILEN=%d", ilen)) ilen = 0;
        if (!$value$plusargs("OLEN=%d", olen)) olen = 32;
        if (!$value$plusargs("IN=%s", in_name)) in_name = "in.memh";
        if (!$value$plusargs("EXP=%s", exp_name)) exp_name = "exp.memh";
        mode = mode_i[1:0];
        $readmemh(in_name, in_data);
        $readmemh(exp_name, exp_data);
        errors = 0;
        repeat (4) @(posedge clk);
        @(negedge clk);
        rst = 0;
        start = 1;
        @(negedge clk);
        start = 0;
        for (i = 0; i < ilen; i = i + 1) begin
            while (!in_ready) @(negedge clk);
            in_valid = 1;
            in_byte = in_data[i];
            @(negedge clk);
            in_valid = 0;
        end
        while (!in_ready) @(negedge clk);
        absorb_done = 1;
        @(negedge clk);
        absorb_done = 0;
        got = 0;
        out_ready = 1;
        while (got < olen) begin
            @(negedge clk);
            if (out_valid) begin
                if (out_byte !== exp_data[got]) begin
                    errors = errors + 1;
                    $display("MISMATCH byte %0d got %02x want %02x", got, out_byte, exp_data[got]);
                end
                got = got + 1;
            end
        end
        @(negedge clk);
        finish = 1;
        @(negedge clk);
        finish = 0;
        out_ready = 0;
        if (errors == 0)
            $display("TB_SHAKE PASS mode=%0d ilen=%0d olen=%0d", mode_i, ilen, olen);
        else
            $display("TB_SHAKE FAIL errors=%0d", errors);
        $finish;
    end

    initial begin
        #200000000;
        $display("TB_SHAKE TIMEOUT");
        $finish;
    end
endmodule
