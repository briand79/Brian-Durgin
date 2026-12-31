// keccak_f1600: Keccak-f[1600] permutation, one round per clock.
// Design by Brian Joseph Durgin. Code by Muse.
// State layout: lane (x + 5*y) occupies bits [64*(x+5*y) +: 64], little-endian bytes.
`timescale 1ns/1ps
module keccak_f1600 (
    input  wire          clk,
    input  wire          rst,
    input  wire          start,
    input  wire [1599:0] state_in,
    output reg  [1599:0] state_out,
    output reg           busy,
    output reg           done
);
    reg [1599:0] st;
    reg [4:0]    round;

    reg [63:0] a [0:24];
    reg [63:0] b [0:24];
    reg [63:0] c [0:4];
    reg [63:0] d [0:4];
    reg [1599:0] nxt;
    integer x, y, i;

    function [63:0] rc_of;
        input [4:0] r;
        begin
            case (r)
                5'd0:  rc_of = 64'h0000000000000001;
                5'd1:  rc_of = 64'h0000000000008082;
                5'd2:  rc_of = 64'h800000000000808a;
                5'd3:  rc_of = 64'h8000000080008000;
                5'd4:  rc_of = 64'h000000000000808b;
                5'd5:  rc_of = 64'h0000000080000001;
                5'd6:  rc_of = 64'h8000000080008081;
                5'd7:  rc_of = 64'h8000000000008009;
                5'd8:  rc_of = 64'h000000000000008a;
                5'd9:  rc_of = 64'h0000000000000088;
                5'd10: rc_of = 64'h0000000080008009;
                5'd11: rc_of = 64'h000000008000000a;
                5'd12: rc_of = 64'h000000008000808b;
                5'd13: rc_of = 64'h800000000000008b;
                5'd14: rc_of = 64'h8000000000008089;
                5'd15: rc_of = 64'h8000000000008003;
                5'd16: rc_of = 64'h8000000000008002;
                5'd17: rc_of = 64'h8000000000000080;
                5'd18: rc_of = 64'h000000000000800a;
                5'd19: rc_of = 64'h800000008000000a;
                5'd20: rc_of = 64'h8000000080008081;
                5'd21: rc_of = 64'h8000000000008080;
                5'd22: rc_of = 64'h0000000080000001;
                default: rc_of = 64'h8000000080008008;
            endcase
        end
    endfunction

    function [5:0] rho_of;
        input [2:0] xx;
        input [2:0] yy;
        begin
            case ({xx, yy})
                {3'd0, 3'd0}: rho_of = 6'd0;
                {3'd0, 3'd1}: rho_of = 6'd36;
                {3'd0, 3'd2}: rho_of = 6'd3;
                {3'd0, 3'd3}: rho_of = 6'd41;
                {3'd0, 3'd4}: rho_of = 6'd18;
                {3'd1, 3'd0}: rho_of = 6'd1;
                {3'd1, 3'd1}: rho_of = 6'd44;
                {3'd1, 3'd2}: rho_of = 6'd10;
                {3'd1, 3'd3}: rho_of = 6'd45;
                {3'd1, 3'd4}: rho_of = 6'd2;
                {3'd2, 3'd0}: rho_of = 6'd62;
                {3'd2, 3'd1}: rho_of = 6'd6;
                {3'd2, 3'd2}: rho_of = 6'd43;
                {3'd2, 3'd3}: rho_of = 6'd15;
                {3'd2, 3'd4}: rho_of = 6'd61;
                {3'd3, 3'd0}: rho_of = 6'd28;
                {3'd3, 3'd1}: rho_of = 6'd55;
                {3'd3, 3'd2}: rho_of = 6'd25;
                {3'd3, 3'd3}: rho_of = 6'd21;
                {3'd3, 3'd4}: rho_of = 6'd56;
                {3'd4, 3'd0}: rho_of = 6'd27;
                {3'd4, 3'd1}: rho_of = 6'd20;
                {3'd4, 3'd2}: rho_of = 6'd39;
                {3'd4, 3'd3}: rho_of = 6'd8;
                default:      rho_of = 6'd14;
            endcase
        end
    endfunction

    function [63:0] rol64;
        input [63:0] v;
        input [5:0]  s;
        begin
            rol64 = (s == 6'd0) ? v : ((v << s) | (v >> (64 - s)));
        end
    endfunction

    always @* begin
        for (i = 0; i < 25; i = i + 1)
            a[i] = st[64*i +: 64];
        for (x = 0; x < 5; x = x + 1)
            c[x] = a[x] ^ a[x+5] ^ a[x+10] ^ a[x+15] ^ a[x+20];
        for (x = 0; x < 5; x = x + 1)
            d[x] = c[(x+4) % 5] ^ rol64(c[(x+1) % 5], 6'd1);
        for (x = 0; x < 5; x = x + 1)
            for (y = 0; y < 5; y = y + 1)
                a[x + 5*y] = a[x + 5*y] ^ d[x];
        for (x = 0; x < 5; x = x + 1)
            for (y = 0; y < 5; y = y + 1)
                b[y + 5*((2*x + 3*y) % 5)] = rol64(a[x + 5*y], rho_of(x[2:0], y[2:0]));
        for (x = 0; x < 5; x = x + 1)
            for (y = 0; y < 5; y = y + 1)
                a[x + 5*y] = b[x + 5*y] ^ ((~b[((x+1) % 5) + 5*y]) & b[((x+2) % 5) + 5*y]);
        a[0] = a[0] ^ rc_of(round);
        for (i = 0; i < 25; i = i + 1)
            nxt[64*i +: 64] = a[i];
    end

    always @(posedge clk) begin
        if (rst) begin
            busy <= 1'b0;
            done <= 1'b0;
            round <= 5'd0;
            st <= 1600'd0;
            state_out <= 1600'd0;
        end else begin
            done <= 1'b0;
            if (start && !busy) begin
                st <= state_in;
                round <= 5'd0;
                busy <= 1'b1;
            end else if (busy) begin
                st <= nxt;
                if (round == 5'd23) begin
                    busy <= 1'b0;
                    done <= 1'b1;
                    state_out <= nxt;
                    round <= 5'd0;
                end else begin
                    round <= round + 5'd1;
                end
            end
        end
    end
endmodule
