// tb_q9_units.v
// Self-checking bench for the Q9 coin, SUM gate and readout sampler.
// Expected values are the closed forms of the Python models of record:
// coin on a basis state gives -7/9 on the loaded element and 2/9 elsewhere,
// the uniform vector is a coin fixed point, the coin is an involution,
// SUM is (a + b) mod 9 for all 81 symbol pairs, and the readout sampler
// follows the sigma = 0.35 confusion cumulative thresholds.
`timescale 1ns/1ps
module tb_q9_units;
    integer checks;
    integer failed;
    integer a;
    integer b;
    integer j;

    function [63:0] absdiff;
        input signed [31:0] x;
        input signed [31:0] y;
        reg signed [63:0] d;
        begin
            d = x - y;
            absdiff = (d < 0) ? -d : d;
        end
    endfunction

    task expect_close;
        input signed [31:0] got;
        input signed [31:0] want;
        input [63:0] tol;
        begin
            checks = checks + 1;
            if (absdiff(got, want) > tol) begin
                failed = failed + 1;
                $display("FAIL close got=%0d want=%0d", got, want);
            end
        end
    endtask

    reg [287:0] vin_re;
    reg [287:0] vin_im;
    wire [287:0] vout_re;
    wire [287:0] vout_im;
    reg [287:0] mid_re;
    reg [287:0] mid_im;
    wire [287:0] back_re;
    wire [287:0] back_im;
    q9_coin_vec coin1 (.in_re(vin_re), .in_im(vin_im), .out_re(vout_re), .out_im(vout_im));
    q9_coin_vec coin2 (.in_re(mid_re), .in_im(mid_im), .out_re(back_re), .out_im(back_im));

    reg [3:0] sa;
    reg [3:0] sb;
    wire [3:0] soa;
    wire [3:0] sob;
    q9_sum_gate sumg (.a(sa), .b(sb), .out_a(soa), .out_b(sob));

    reg [3:0] rtrue;
    reg [31:0] runif;
    wire [3:0] rmeas;
    q9_readout_sampler rsamp (.true_state(rtrue), .uniform(runif), .measured(rmeas));

    localparam signed [31:0] ONE_Q = 32'sd16777216;
    localparam signed [31:0] TWO_NINTHS = 32'sd3728270;
    localparam signed [31:0] NEG_SEVEN_NINTHS = -32'sd13048946;
    localparam signed [31:0] THIRD = 32'sd5592405;

    initial begin
        checks = 0;
        failed = 0;
        vin_re = 0;
        vin_im = 0;
        mid_re = 0;
        mid_im = 0;
        sa = 0;
        sb = 0;
        rtrue = 0;
        runif = 0;
        #1;
        vin_re[0 +: 32] = ONE_Q;
        #1;
        for (j = 0; j < 9; j = j + 1) begin
            if (j == 0)
                expect_close($signed(vout_re[32*j +: 32]), NEG_SEVEN_NINTHS, 64'd8);
            else
                expect_close($signed(vout_re[32*j +: 32]), TWO_NINTHS, 64'd8);
            expect_close($signed(vout_im[32*j +: 32]), 32'sd0, 64'd8);
        end
        for (j = 0; j < 9; j = j + 1) begin
            vin_re[32*j +: 32] = THIRD;
            vin_im[32*j +: 32] = 0;
        end
        #1;
        for (j = 0; j < 9; j = j + 1)
            expect_close($signed(vout_re[32*j +: 32]), THIRD, 64'd8);
        for (j = 0; j < 9; j = j + 1) begin
            vin_re[32*j +: 32] = (j * 1234567) - 4000000;
            vin_im[32*j +: 32] = 3000000 - (j * 987654);
        end
        #1;
        mid_re = vout_re;
        mid_im = vout_im;
        #1;
        for (j = 0; j < 9; j = j + 1) begin
            expect_close($signed(back_re[32*j +: 32]), $signed(vin_re[32*j +: 32]), 64'd32);
            expect_close($signed(back_im[32*j +: 32]), $signed(vin_im[32*j +: 32]), 64'd32);
        end
        for (a = 0; a < 9; a = a + 1) begin
            for (b = 0; b < 9; b = b + 1) begin
                sa = a[3:0];
                sb = b[3:0];
                #1;
                checks = checks + 1;
                if (soa !== sa || sob !== ((a + b) % 9)) begin
                    failed = failed + 1;
                    $display("FAIL sum a=%0d b=%0d out=%0d,%0d", a, b, soa, sob);
                end
            end
        end
        rtrue = 4'd0; runif = 32'h00000000; #1;
        checks = checks + 1;
        if (rmeas !== 4'd0) begin failed = failed + 1; $display("FAIL readout t0 u0 got=%0d", rmeas); end
        rtrue = 4'd0; runif = 32'hf9000000; #1;
        checks = checks + 1;
        if (rmeas !== 4'd1) begin failed = failed + 1; $display("FAIL readout t0 uf9 got=%0d", rmeas); end
        rtrue = 4'd0; runif = 32'hffffffff; #1;
        checks = checks + 1;
        if (rmeas !== 4'd8) begin failed = failed + 1; $display("FAIL readout t0 umax got=%0d", rmeas); end
        rtrue = 4'd4; runif = 32'h00000000; #1;
        checks = checks + 1;
        if (rmeas !== 4'd2) begin failed = failed + 1; $display("FAIL readout t4 u0 got=%0d", rmeas); end
        rtrue = 4'd8; runif = 32'h08000000; #1;
        checks = checks + 1;
        if (rmeas !== 4'd7) begin failed = failed + 1; $display("FAIL readout t8 u0800 got=%0d", rmeas); end
        rtrue = 4'd5; runif = 32'hf7a3c370; #1;
        checks = checks + 1;
        if (rmeas !== 4'd5) begin failed = failed + 1; $display("FAIL readout t5 ubound got=%0d", rmeas); end
        $display("TB_Q9_UNITS RESULT checks=%0d passed=%0d failed=%0d", checks, checks - failed, failed);
        if (failed == 0)
            $display("TB_Q9_UNITS PASS");
        else
            $display("TB_Q9_UNITS FAIL");
        $finish;
    end
endmodule
