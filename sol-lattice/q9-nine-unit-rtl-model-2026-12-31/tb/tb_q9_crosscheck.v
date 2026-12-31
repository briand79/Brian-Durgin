// tb_q9_crosscheck.v
// Vector-driven bench used by test_q9_nine_unit_rtl_model.py to compare
// the RTL against the Python models of record on identical inputs.
// Plusargs: MODE (1 coin and probabilities, 2 SUM printout, 3 readout,
// 4 nine-unit top) and N (number of cases). Vector files are read from
// the working directory: coin_in_re.mem, coin_in_im.mem,
// readout_in.mem, units_in_re.mem, units_in_im.mem, one 32-bit hex
// word per line, two's complement for signed values.
`timescale 1ns/1ps
module tb_q9_crosscheck;
    integer mode;
    integer n;
    integer i;
    integer j;
    integer u;
    integer a;
    integer b;
    integer dummy;

    reg [31:0] mem_a [0:1048575];
    reg [31:0] mem_b [0:1048575];

    reg [287:0] vin_re;
    reg [287:0] vin_im;
    wire [287:0] vout_re;
    wire [287:0] vout_im;
    wire [287:0] vprob;
    q9_coin_vec coin1 (.in_re(vin_re), .in_im(vin_im), .out_re(vout_re), .out_im(vout_im));
    q9_prob_vec prob1 (.in_re(vout_re), .in_im(vout_im), .prob(vprob));

    reg [3:0] sa;
    reg [3:0] sb;
    wire [3:0] soa;
    wire [3:0] sob;
    q9_sum_gate sumg (.a(sa), .b(sb), .out_a(soa), .out_b(sob));

    reg [3:0] rtrue;
    reg [31:0] runif;
    wire [3:0] rmeas;
    q9_readout_sampler rsamp (.true_state(rtrue), .uniform(runif), .measured(rmeas));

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
    wire [35:0] sym_out;
    q9_nine_unit_top dut (
        .clk(clk), .rst_n(rst_n), .load_we(load_we), .load_unit(load_unit),
        .load_re(load_re), .load_im(load_im), .coin_start(coin_start),
        .busy(busy), .done(done), .rd_unit(rd_unit), .rd_re(rd_re),
        .rd_im(rd_im), .rd_prob(rd_prob), .sym_load_we(1'b0),
        .sym_load_unit(4'd0), .sym_load_val(4'd0), .sum_start(1'b0),
        .sum_ctrl(4'd0), .sum_target(4'd0), .sym_out(sym_out)
    );

    always #5 clk = ~clk;

    initial begin
        mode = 0;
        n = 0;
        dummy = $value$plusargs("MODE=%d", mode);
        dummy = $value$plusargs("N=%d", n);
        clk = 0;
        rst_n = 0;
        load_we = 0;
        load_unit = 0;
        load_re = 0;
        load_im = 0;
        coin_start = 0;
        rd_unit = 0;
        vin_re = 0;
        vin_im = 0;
        sa = 0;
        sb = 0;
        rtrue = 0;
        runif = 0;
        if (mode == 1) begin
            $readmemh("coin_in_re.mem", mem_a);
            $readmemh("coin_in_im.mem", mem_b);
            for (i = 0; i < n; i = i + 1) begin
                for (j = 0; j < 9; j = j + 1) begin
                    vin_re[32*j +: 32] = mem_a[i*9 + j];
                    vin_im[32*j +: 32] = mem_b[i*9 + j];
                end
                #1;
                for (j = 0; j < 9; j = j + 1)
                    $display("COIN %0d %0d %0d %0d %0d", i, j,
                             $signed(vout_re[32*j +: 32]),
                             $signed(vout_im[32*j +: 32]),
                             vprob[32*j +: 32]);
            end
        end else if (mode == 2) begin
            for (a = 0; a < 9; a = a + 1) begin
                for (b = 0; b < 9; b = b + 1) begin
                    sa = a[3:0];
                    sb = b[3:0];
                    #1;
                    $display("SUM %0d %0d %0d %0d", a, b, soa, sob);
                end
            end
        end else if (mode == 3) begin
            $readmemh("readout_in.mem", mem_a);
            for (i = 0; i < n; i = i + 1) begin
                rtrue = mem_a[i*2][3:0];
                runif = mem_a[i*2 + 1];
                #1;
                $display("RO %0d %0d", i, rmeas);
            end
        end else if (mode == 4) begin
            $readmemh("units_in_re.mem", mem_a);
            $readmemh("units_in_im.mem", mem_b);
            repeat (3) @(posedge clk);
            rst_n = 1;
            @(posedge clk);
            for (u = 0; u < 9; u = u + 1) begin
                for (j = 0; j < 9; j = j + 1) begin
                    load_re[32*j +: 32] = mem_a[u*9 + j];
                    load_im[32*j +: 32] = mem_b[u*9 + j];
                end
                load_unit = u[3:0];
                @(negedge clk);
                load_we = 1;
                @(posedge clk);
                @(negedge clk);
                load_we = 0;
            end
            @(negedge clk);
            coin_start = 1;
            @(posedge clk);
            @(negedge clk);
            coin_start = 0;
            wait (done == 1'b1);
            @(posedge clk);
            for (u = 0; u < 9; u = u + 1) begin
                rd_unit = u[3:0];
                #1;
                for (j = 0; j < 9; j = j + 1)
                    $display("TOP %0d %0d %0d %0d %0d", u, j,
                             $signed(rd_re[32*j +: 32]),
                             $signed(rd_im[32*j +: 32]),
                             rd_prob[32*j +: 32]);
            end
        end
        $display("TB_Q9_CROSSCHECK DONE mode=%0d n=%0d", mode, n);
        $finish;
    end
endmodule
