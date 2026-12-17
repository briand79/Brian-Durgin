`timescale 1ns/1ps

module security_state #(
    parameter integer WORDS = 8
) (
    input  wire        clk,
    input  wire        rst_n,

    input  wire        state_we,
    input  wire [7:0]  state_in,
    output wire [7:0]  state_o,
    output wire        state_ok,

    input  wire        secret_we,
    input  wire [2:0]  secret_addr,
    input  wire [31:0] secret_in,
    input  wire [2:0]  secret_rd_addr,
    output wire [31:0] secret_rd,

    input  wire        zeroize_req,
    input  wire        tamper_in,
    output wire        zeroize_active,
    output reg         zeroized_o,
    output reg         tamper_o
);
    localparam [7:0] STATE_LOCKED = 8'h00;

    reg [7:0] state_q;
    reg [7:0] state_nq;
    reg       state_par_q;

    wire state_consistent = (state_nq == ~state_q) &&
                            ((^state_q ^ state_par_q) == 1'b0);
    assign state_ok = state_consistent;
    assign state_o  = state_consistent ? state_q : STATE_LOCKED;

    reg [31:0] secret_mem [0:WORDS-1];

    reg        zeroize_pending = 1'b0;
    reg [3:0]  wipe_idx        = 4'd0;
    reg        wipe_running    = 1'b0;

    assign zeroize_active = zeroize_pending;
    assign secret_rd = secret_mem[secret_rd_addr];

    wire start_zeroize = zeroize_req | tamper_in | ~state_consistent;

    integer k;
    initial begin
        for (k = 0; k < WORDS; k = k + 1)
            secret_mem[k] = 32'd0;
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin

            state_q     <= STATE_LOCKED;
            state_nq    <= ~STATE_LOCKED;
            state_par_q <= ^STATE_LOCKED;
            tamper_o    <= 1'b0;
            zeroized_o  <= 1'b0;
        end else begin
            if (tamper_in || !state_consistent)
                tamper_o <= 1'b1;

            if (start_zeroize && !wipe_running) begin
                zeroize_pending <= 1'b1;
                wipe_idx        <= 4'd0;
                wipe_running    <= 1'b1;
                zeroized_o      <= 1'b0;
            end else if (zeroize_pending) begin
                wipe_running <= 1'b1;
                if (wipe_idx < WORDS[3:0]) begin
                    secret_mem[wipe_idx[2:0]] <= 32'd0;
                    wipe_idx <= wipe_idx + 4'd1;
                end else begin

                    if (secret_mem[0] == 32'd0 && secret_mem[1] == 32'd0 &&
                        secret_mem[2] == 32'd0 && secret_mem[3] == 32'd0 &&
                        secret_mem[4] == 32'd0 && secret_mem[5] == 32'd0 &&
                        secret_mem[6] == 32'd0 && secret_mem[7] == 32'd0) begin
                        zeroize_pending <= 1'b0;
                        wipe_running    <= 1'b0;
                        wipe_idx        <= 4'd0;
                        zeroized_o      <= 1'b1;
                    end else begin
                        wipe_idx <= 4'd0;
                    end
                end
            end

            if (state_we && state_consistent && !tamper_in &&
                !zeroize_pending && !start_zeroize) begin
                state_q     <= state_in;
                state_nq    <= ~state_in;
                state_par_q <= ^state_in;
            end

            if (secret_we && !zeroize_pending && !start_zeroize) begin
                secret_mem[secret_addr] <= secret_in;
                zeroized_o <= 1'b0;
            end
        end
    end
endmodule
