// tb_q9_top.v
// Self-checking bench for the nine-unit top level: load unit u with the
// basis state e_u for u = 0..8, apply the coin to all nine units, and
// check every readback element against -7/9 on the diagonal and 2/9 off
// it. Then exercise the symbol path: SUM with control 1 into target 2
// gives 3, and control 8 into target 8 gives (8 + 8) mod 9 = 7.
`timescale 1ns/1ps
module tb_q9_top;
    integer checks;
    integer failed;
    integer u;
    integer j;

    reg clk;
    reg rst_n;
    reg load_we;
    reg [3:0] load_unit;
    reg [287:0] load_re;
    reg [287:0] load_im;
    reg coin_start;
    wire busy;
    wire done;
    reg [3:0] rd_unit;
    wire [287:0] rd_re;
    wire [287:0] rd_im;
    wire [287:0] rd_prob;
    reg sym_load_we;
    reg [3:0] sym_load_unit;
    reg [3:0] sym_load_val;
    reg sum_start;
    reg [3:0] sum_ctrl;
    reg [3:0] sum_target;
    wire [35:0] sym_out;

    q9_nine_unit_top dut (
        .clk(clk), .rst_n(rst_n), .load_we(load_we), .load_unit(load_unit),
        .load_re(load_re), .load_im(load_im), .coin_start(coin_start),
        .busy(busy), .done(done), .rd_unit(rd_unit), .rd_re(rd_re),
        .rd_im(rd_im), .rd_prob(rd_prob), .sym_load_we(sym_load_we),
        .sym_load_unit(sym_load_unit), .sym_load_val(sym_load_val),
        .sum_start(sum_start), .sum_ctrl(sum_ctrl), .sum_target(sum_target),
        .sym_out(sym_out)
    );

    localparam signed [31:0] ONE_Q = 32'sd16777216;
    localparam signed [31:0] TWO_NINTHS = 32'sd3728270;
    localparam signed [31:0] NEG_SEVEN_NINTHS = -32'sd13048946;

    function [63:0] absdiff;
        input signed [31:0] x;
        input signed [31:0] y;
        reg signed [63:0] d;
        begin
            d = x - y;
            absdiff = (d < 0) ? -d : d;
        end
    endfunction

    always #5 clk = ~clk;

    initial begin
        checks = 0;
        failed = 0;
        clk = 0;
        rst_n = 0;
        load_we = 0;
        load_unit = 0;
        load_re = 0;
        load_im = 0;
        coin_start = 0;
        rd_unit = 0;
        sym_load_we = 0;
        sym_load_unit = 0;
        sym_load_val = 0;
        sum_start = 0;
        sum_ctrl = 0;
        sum_target = 0;
        repeat (3) @(posedge clk);
        rst_n = 1;
        @(posedge clk);
        for (u = 0; u < 9; u = u + 1) begin
            load_re = 0;
            load_im = 0;
            load_re[32*u +: 32] = ONE_Q;
            load_unit = u[3:0];
            load_we = 1;
            @(posedge clk);
            load_we = 0;
        end
        coin_start = 1;
        @(posedge clk);
        coin_start = 0;
        wait (done == 1'b1);
        @(posedge clk);
        for (u = 0; u < 9; u = u + 1) begin
            rd_unit = u[3:0];
            #1;
            for (j = 0; j < 9; j = j + 1) begin
                checks = checks + 1;
                if (j == u) begin
                    if (absdiff($signed(rd_re[32*j +: 32]), NEG_SEVEN_NINTHS) > 64'd8)
                        failed = failed + 1;
                end else begin
                    if (absdiff($signed(rd_re[32*j +: 32]), TWO_NINTHS) > 64'd8)
                        failed = failed + 1;
                end
                checks = checks + 1;
                if (absdiff($signed(rd_im[32*j +: 32]), 32'sd0) > 64'd8)
                    failed = failed + 1;
            end
            checks = checks + 1;
            if (absdiff($signed(rd_prob[32*u +: 32]), 32'sd649547523) > 64'd4096)
                failed = failed + 1;
        end
        for (u = 0; u < 9; u = u + 1) begin
            sym_load_unit = u[3:0];
            sym_load_val = u[3:0];
            sym_load_we = 1;
            @(posedge clk);
            sym_load_we = 0;
        end
        @(negedge clk);
        sum_ctrl = 4'd1;
        sum_target = 4'd2;
        sum_start = 1;
        @(posedge clk);
        @(negedge clk);
        sum_start = 0;
        checks = checks + 1;
        if (sym_out[8 +: 4] !== 4'd3) begin
            failed = failed + 1;
            $display("FAIL sym sum 1 into 2 got=%0d", sym_out[8 +: 4]);
        end
        @(negedge clk);
        sum_ctrl = 4'd8;
        sum_target = 4'd8;
        sum_start = 1;
        @(posedge clk);
        @(negedge clk);
        sum_start = 0;
        checks = checks + 1;
        if (sym_out[32 +: 4] !== 4'd7) begin
            failed = failed + 1;
            $display("FAIL sym sum 8 into 8 got=%0d", sym_out[32 +: 4]);
        end
        checks = checks + 1;
        if (sym_out[4 +: 4] !== 4'd1) begin
            failed = failed + 1;
            $display("FAIL sym ctrl changed got=%0d", sym_out[4 +: 4]);
        end
        $display("TB_Q9_TOP RESULT checks=%0d passed=%0d failed=%0d", checks, checks - failed, failed);
        if (failed == 0)
            $display("TB_Q9_TOP PASS");
        else
            $display("TB_Q9_TOP FAIL");
        $finish;
    end
endmodule
