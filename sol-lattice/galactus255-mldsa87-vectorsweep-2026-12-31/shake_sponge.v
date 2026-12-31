// shake_sponge: byte-serial Keccak sponge for SHAKE128, SHAKE256 and SHA3-256.
// Design by Brian Joseph Durgin. Code by Muse.
// mode 0: SHAKE128 (rate 168, suffix 0x1F)
// mode 1: SHAKE256 (rate 136, suffix 0x1F)
// mode 2: SHA3-256 (rate 136, suffix 0x06)
// Host protocol: pulse start; stream absorb bytes with in_valid/in_ready;
// pulse absorb_done; then read squeeze bytes with out_ready while out_valid;
// pulse finish to return to idle.
`timescale 1ns/1ps
module shake_sponge (
    input  wire       clk,
    input  wire       rst,
    input  wire       start,
    input  wire [1:0] mode,
    input  wire       in_valid,
    input  wire [7:0] in_byte,
    output wire       in_ready,
    input  wire       absorb_done,
    output reg        out_valid,
    output reg  [7:0] out_byte,
    input  wire       out_ready,
    input  wire       finish,
    output reg        busy
);
    localparam S_IDLE   = 3'd0;
    localparam S_ABSORB = 3'd1;
    localparam S_PAD    = 3'd2;
    localparam S_PERM_A = 3'd3;
    localparam S_SQUEEZE = 3'd4;
    localparam S_PERM_S = 3'd5;

    reg [2:0] state;
    reg [1599:0] sponge;
    reg [7:0] pos;
    reg [7:0] rate;
    reg [7:0] suffix;
    reg return_pad;

    reg perm_start;
    wire perm_busy;
    wire perm_done;
    wire [1599:0] perm_out;

    keccak_f1600 perm (
        .clk(clk), .rst(rst), .start(perm_start), .state_in(sponge),
        .state_out(perm_out), .busy(perm_busy), .done(perm_done)
    );

    assign in_ready = (state == S_ABSORB);

    function [7:0] get_byte;
        input [1599:0] s;
        input [7:0] idx;
        begin
            get_byte = s[8*idx +: 8];
        end
    endfunction

    always @(posedge clk) begin
        if (rst) begin
            state <= S_IDLE;
            busy <= 1'b0;
            sponge <= 1600'd0;
            pos <= 8'd0;
            out_valid <= 1'b0;
            out_byte <= 8'd0;
            perm_start <= 1'b0;
            return_pad <= 1'b0;
        end else begin
            perm_start <= 1'b0;
            case (state)
                S_IDLE: begin
                    out_valid <= 1'b0;
                    if (start) begin
                        sponge <= 1600'd0;
                        pos <= 8'd0;
                        busy <= 1'b1;
                        if (mode == 2'd0) begin
                            rate <= 8'd168;
                            suffix <= 8'h1F;
                        end else begin
                            rate <= 8'd136;
                            suffix <= (mode == 2'd2) ? 8'h06 : 8'h1F;
                        end
                        state <= S_ABSORB;
                    end else begin
                        busy <= 1'b0;
                    end
                end
                S_ABSORB: begin
                    if (in_valid) begin
                        sponge[8*pos +: 8] <= sponge[8*pos +: 8] ^ in_byte;
                        if (pos == rate - 8'd1) begin
                            return_pad <= 1'b0;
                            perm_start <= 1'b1;
                            state <= S_PERM_A;
                        end else begin
                            pos <= pos + 8'd1;
                        end
                    end else if (absorb_done) begin
                        if (pos == rate - 8'd1) begin
                            sponge[8*pos +: 8] <= sponge[8*pos +: 8] ^ suffix ^ 8'h80;
                        end else begin
                            sponge[8*pos +: 8] <= sponge[8*pos +: 8] ^ suffix;
                            sponge[8*(rate - 8'd1) +: 8] <= sponge[8*(rate - 8'd1) +: 8] ^ 8'h80;
                        end
                        return_pad <= 1'b1;
                        perm_start <= 1'b1;
                        state <= S_PAD;
                    end
                end
                S_PAD: begin
                    if (perm_done) begin
                        sponge <= perm_out;
                        pos <= 8'd0;
                        out_byte <= perm_out[7:0];
                        out_valid <= 1'b1;
                        state <= S_SQUEEZE;
                    end
                end
                S_PERM_A: begin
                    if (perm_done) begin
                        sponge <= perm_out;
                        pos <= 8'd0;
                        state <= S_ABSORB;
                    end
                end
                S_SQUEEZE: begin
                    if (finish) begin
                        out_valid <= 1'b0;
                        busy <= 1'b0;
                        state <= S_IDLE;
                    end else if (out_valid && out_ready) begin
                        if (pos == rate - 8'd1) begin
                            out_valid <= 1'b0;
                            return_pad <= 1'b0;
                            perm_start <= 1'b1;
                            state <= S_PERM_S;
                        end else begin
                            pos <= pos + 8'd1;
                            out_byte <= get_byte(sponge, pos + 8'd1);
                        end
                    end
                end
                S_PERM_S: begin
                    if (perm_done) begin
                        sponge <= perm_out;
                        pos <= 8'd0;
                        out_byte <= perm_out[7:0];
                        out_valid <= 1'b1;
                        state <= S_SQUEEZE;
                    end
                end
                default: state <= S_IDLE;
            endcase
        end
    end
endmodule
