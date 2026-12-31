// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// poly1305_core: RFC 8439 Poly1305 one-time authenticator, bit-serial multiplier with lazy
// reduction modulo 2^130-5 (2 clocks per multiplier bit, ~260 clocks per 16-byte block).
// key[8k+7:8k] = one-time key byte k (r = bytes 0..15 clamped, s = bytes 16..31).
// blk[8k+7:8k] = message byte k, blk_len = 1..16 (bytes beyond blk_len must be 0).
// tag[8k+7:8k] = tag byte k. Bit-exact model: scripts/crypto_ref.py poly1305_serial().
`default_nettype none
module poly1305_core (
    input  wire         clk,
    input  wire         rst,
    input  wire         init,
    input  wire [255:0] key,
    input  wire         absorb,
    input  wire [127:0] blk,
    input  wire [4:0]   blk_len,
    input  wire         finish,
    output wire         ready,
    output reg          tag_valid,
    output reg  [127:0] tag
);
    localparam [130:0] P = {1'b0, 130'h3fffffffffffffffffffffffffffffffb};
    reg [127:0] r, s;
    reg [130:0] h, acc;
    reg [132:0] t;
    reg [6:0]   bitn;
    reg [2:0]   st;
    localparam S_IDLE=3'd0, S_ADD=3'd1, S_FOLDH=3'd2, S_MADD=3'd3, S_MFOLD=3'd4, S_F1=3'd5, S_F2=3'd6, S_F3=3'd7;
    assign ready = (st == S_IDLE);
    function [130:0] fold(input [132:0] v);
        fold = {1'b0, v[129:0]} + ({128'd0, v[132:130]} * 131'd5);
    endfunction
    wire [128:0] mval = {1'b0, blk} | (129'd1 << {blk_len, 3'b000});
    wire [131:0] dsub = {1'b0, acc} - {1'b0, P};
    always @(posedge clk) begin
        tag_valid <= 1'b0;
        if (rst) begin
            st <= S_IDLE; r <= 0; s <= 0; h <= 0; acc <= 0; t <= 0; bitn <= 0; tag <= 0;
        end else case (st)
            S_IDLE: begin
                if (init) begin
                    r <= key[127:0] & 128'h0ffffffc0ffffffc0ffffffc0fffffff;
                    s <= key[255:128]; h <= 131'd0;
                end else if (absorb) begin
                    t <= {2'b00, h} + {4'd0, mval}; st <= S_FOLDH;
                end else if (finish) begin
                    t <= {2'b00, h}; st <= S_F1;
                end
            end
            S_FOLDH: begin h <= fold(t); acc <= 131'd0; bitn <= 7'd127; st <= S_MADD; end
            S_MADD:  begin t <= {1'b0, acc, 1'b0} + (r[bitn] ? {2'b00, h} : 133'd0); st <= S_MFOLD; end
            S_MFOLD: begin
                acc <= fold(t);
                if (bitn == 7'd0) st <= S_ADD; else begin bitn <= bitn - 7'd1; st <= S_MADD; end
            end
            S_ADD:   begin h <= acc; st <= S_IDLE; end
            S_F1:    begin acc <= fold(t); st <= S_F2; end
            S_F2:    begin if (!dsub[131]) acc <= dsub[130:0]; st <= S_F3; end
            S_F3:    begin tag <= acc[127:0] + s; tag_valid <= 1'b1; st <= S_IDLE; end
            default: st <= S_IDLE;
        endcase
    end
endmodule
`default_nettype wire
