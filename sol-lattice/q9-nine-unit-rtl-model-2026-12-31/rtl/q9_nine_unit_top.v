// q9_nine_unit_top.v
// Nine-unit Quantum Nine Prime simulation model: nine units, each holding
// a nine-amplitude complex vector in signed Q8.24 fixed point, plus one
// nine-state symbol register per unit for the SUM-mod-9 gate path.
// coin_start applies the C9 coin to all nine units, one unit per clock,
// through a single shared q9_coin_vec datapath (the RTL counterpart of
// apply_coin_all_units in quantum_nine_nine_units.py).
// sum_start applies the SUM gate once: sym[sum_target] becomes
// (sym[sum_ctrl] + sym[sum_target]) mod 9, sym[sum_ctrl] is unchanged.
// Simulation model only: a classical register model of the mathematics,
// not a physical nine-state device.
`timescale 1ns/1ps
module q9_nine_unit_top (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         load_we,
    input  wire [3:0]   load_unit,
    input  wire [287:0] load_re,
    input  wire [287:0] load_im,
    input  wire         coin_start,
    output reg          busy,
    output reg          done,
    input  wire [3:0]   rd_unit,
    output wire [287:0] rd_re,
    output wire [287:0] rd_im,
    output wire [287:0] rd_prob,
    input  wire         sym_load_we,
    input  wire [3:0]   sym_load_unit,
    input  wire [3:0]   sym_load_val,
    input  wire         sum_start,
    input  wire [3:0]   sum_ctrl,
    input  wire [3:0]   sum_target,
    output wire [35:0]  sym_out
);
    reg signed [31:0] amp_re [0:8][0:8];
    reg signed [31:0] amp_im [0:8][0:8];
    reg [3:0] sym [0:8];
    reg [3:0] idx;
    integer u;
    integer j;

    reg [287:0] cur_re;
    reg [287:0] cur_im;
    wire [287:0] coin_re;
    wire [287:0] coin_im;

    always @* begin
        for (j = 0; j < 9; j = j + 1) begin
            cur_re[32*j +: 32] = amp_re[idx][j];
            cur_im[32*j +: 32] = amp_im[idx][j];
        end
    end

    q9_coin_vec coin_datapath (
        .in_re(cur_re), .in_im(cur_im), .out_re(coin_re), .out_im(coin_im)
    );

    assign rd_re = {amp_re[rd_unit][8], amp_re[rd_unit][7], amp_re[rd_unit][6],
                    amp_re[rd_unit][5], amp_re[rd_unit][4], amp_re[rd_unit][3],
                    amp_re[rd_unit][2], amp_re[rd_unit][1], amp_re[rd_unit][0]};
    assign rd_im = {amp_im[rd_unit][8], amp_im[rd_unit][7], amp_im[rd_unit][6],
                    amp_im[rd_unit][5], amp_im[rd_unit][4], amp_im[rd_unit][3],
                    amp_im[rd_unit][2], amp_im[rd_unit][1], amp_im[rd_unit][0]};

    q9_prob_vec prob_datapath (
        .in_re(rd_re), .in_im(rd_im), .prob(rd_prob)
    );

    reg [3:0] sum_a_val;
    reg [3:0] sum_b_val;
    always @* begin
        sum_a_val = sym[sum_ctrl];
        sum_b_val = sym[sum_target];
    end

    wire [3:0] sum_out_a;
    wire [3:0] sum_out_b;
    q9_sum_gate sum_datapath (
        .a(sum_a_val), .b(sum_b_val),
        .out_a(sum_out_a), .out_b(sum_out_b)
    );

    assign sym_out = {sym[8], sym[7], sym[6], sym[5], sym[4],
                      sym[3], sym[2], sym[1], sym[0]};

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            busy <= 1'b0;
            done <= 1'b0;
            idx <= 4'd0;
            for (u = 0; u < 9; u = u + 1) begin
                sym[u] <= 4'd0;
                for (j = 0; j < 9; j = j + 1) begin
                    amp_re[u][j] <= 32'sd0;
                    amp_im[u][j] <= 32'sd0;
                end
            end
        end else begin
            done <= 1'b0;
            if (load_we) begin
                for (j = 0; j < 9; j = j + 1) begin
                    amp_re[load_unit][j] <= load_re[32*j +: 32];
                    amp_im[load_unit][j] <= load_im[32*j +: 32];
                end
            end
            if (sym_load_we)
                sym[sym_load_unit] <= sym_load_val;
            if (sum_start)
                sym[sum_target] <= sum_out_b;
            if (coin_start && !busy) begin
                busy <= 1'b1;
                idx <= 4'd0;
            end else if (busy) begin
                for (j = 0; j < 9; j = j + 1) begin
                    amp_re[idx][j] <= coin_re[32*j +: 32];
                    amp_im[idx][j] <= coin_im[32*j +: 32];
                end
                if (idx == 4'd8) begin
                    busy <= 1'b0;
                    done <= 1'b1;
                    idx <= 4'd0;
                end else begin
                    idx <= idx + 4'd1;
                end
            end
        end
    end
endmodule
