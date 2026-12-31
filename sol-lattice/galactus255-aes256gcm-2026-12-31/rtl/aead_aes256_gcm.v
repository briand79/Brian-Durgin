// Galactus-255 FPGA prototype - Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
// aead_aes256_gcm: AES-256-GCM AEAD engine matching the repository C reference
// (aes_gcm.c, OpenSSL EVP): 32-byte key, 12-byte IV, 16-byte tag. Encrypt produces
// ciphertext in place in the buffer plus tag_calc. Decrypt verifies the tag over
// AAD and ciphertext first; on success it decrypts in place with tag_ok = 1, on
// failure it zeroes the whole data region in the buffer and raises done with
// tag_ok = 0, exactly as the C reference zeroes its output on an auth error.
// Buffer contract: byte addressed, combinational read, synchronous write
// (buf_we with buf_addr / buf_wdata sampled on the rising clock edge).
// AAD occupies [aad_off, aad_off + aad_len); data occupies [data_off, data_off + data_len).
// Lengths are byte counts, each at most 2047. This core sits alongside the existing
// ChaCha20-Poly1305 AEAD (Brian's R1 ruling, 2026-12-31: both ciphers are kept).
`timescale 1ns/1ps
`default_nettype none
module aead_aes256_gcm (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire         encrypt,
    input  wire [255:0] key,
    input  wire [95:0]  iv,
    input  wire [10:0]  aad_off,
    input  wire [10:0]  aad_len,
    input  wire [10:0]  data_off,
    input  wire [10:0]  data_len,
    input  wire [127:0] tag_in,
    output reg  [10:0]  buf_addr,
    input  wire [7:0]   buf_rdata,
    output reg          buf_we,
    output reg  [7:0]   buf_wdata,
    output wire         busy,
    output reg          done,
    output reg          tag_ok,
    output reg  [127:0] tag_calc
);
    localparam S_IDLE     = 6'd0;
    localparam S_H_START  = 6'd1;
    localparam S_H_WAIT   = 6'd2;
    localparam S_J_START  = 6'd3;
    localparam S_J_WAIT   = 6'd4;
    localparam S_AAD_INIT = 6'd5;
    localparam S_AAD_BYTE = 6'd6;
    localparam S_AAD_GH   = 6'd7;
    localparam S_D1_INIT  = 6'd8;
    localparam S_D1_BYTE  = 6'd9;
    localparam S_D1_GH    = 6'd10;
    localparam S_CTR_ST   = 6'd11;
    localparam S_CTR_WAIT = 6'd12;
    localparam S_TR_BYTE  = 6'd13;
    localparam S_TR_GH    = 6'd14;
    localparam S_LEN_GH   = 6'd15;
    localparam S_TAG      = 6'd16;
    localparam S_ZERO     = 6'd17;
    localparam S_DONE     = 6'd18;

    reg [5:0]   state;
    reg         enc_r, dec_pass2;
    reg [255:0] key_r;
    reg [95:0]  iv_r;
    reg [10:0]  aad_off_r, aad_len_r, data_off_r, data_len_r;
    reg [127:0] tag_in_r;
    reg [127:0] h_r, ej0_r, gh_y, cur, ks;
    reg [31:0]  ctr;
    reg [10:0]  aad_pos, data_pos;
    reg [3:0]   byte_i;

    reg         a_start;
    reg [127:0] a_in;
    wire        a_done, a_busy;
    wire [127:0] a_out;
    aes256_core u_aes (.clk(clk), .rst(rst), .start(a_start), .key(key_r),
                       .block_in(a_in), .done(a_done), .block_out(a_out), .busy(a_busy));

    wire [63:0] aad_bits = {50'd0, aad_len_r, 3'b000};
    wire [63:0] data_bits = {50'd0, data_len_r, 3'b000};
    wire [127:0] len_block = {aad_bits, data_bits};
    wire [127:0] gh_block = (state == S_LEN_GH) ? len_block : cur;
    wire [127:0] gh_next;
    ghash_core u_gh (.y_in(gh_y), .block_in(gh_block), .h(h_r), .y_out(gh_next));

    wire [7:0] ks_byte = ks[127 - 8*byte_i -: 8];
    wire [7:0] tr_out = buf_rdata ^ ks_byte;
    wire       blk_last = (byte_i == 4'd15);
    wire       aad_last = (aad_pos == aad_len_r - 11'd1);
    wire       data_last = (data_pos == data_len_r - 11'd1);
    wire [127:0] tag_now = gh_y ^ ej0_r;

    assign busy = (state != S_IDLE);

    always @* begin
        buf_addr = 11'd0;
        buf_we = 1'b0;
        buf_wdata = 8'd0;
        case (state)
            S_AAD_BYTE: buf_addr = aad_off_r + aad_pos;
            S_D1_BYTE:  buf_addr = data_off_r + data_pos;
            S_TR_BYTE: begin
                buf_addr = data_off_r + data_pos;
                buf_we = 1'b1;
                buf_wdata = tr_out;
            end
            S_ZERO: begin
                buf_addr = data_off_r + data_pos;
                buf_we = 1'b1;
                buf_wdata = 8'd0;
            end
            default: begin end
        endcase
    end

    always @(posedge clk) begin
        done <= 1'b0;
        a_start <= 1'b0;
        if (rst) begin
            state <= S_IDLE;
            tag_ok <= 1'b0; tag_calc <= 128'd0;
            gh_y <= 128'd0; cur <= 128'd0; ks <= 128'd0;
            h_r <= 128'd0; ej0_r <= 128'd0;
        end else begin
            case (state)
                S_IDLE: begin
                    if (start) begin
                        enc_r <= encrypt;
                        dec_pass2 <= 1'b0;
                        key_r <= key; iv_r <= iv;
                        aad_off_r <= aad_off; aad_len_r <= aad_len;
                        data_off_r <= data_off; data_len_r <= data_len;
                        tag_in_r <= tag_in;
                        tag_ok <= 1'b0;
                        state <= S_H_START;
                    end
                end
                S_H_START: begin
                    a_in <= 128'd0;
                    a_start <= 1'b1;
                    state <= S_H_WAIT;
                end
                S_H_WAIT: begin
                    if (a_done) begin
                        h_r <= a_out;
                        state <= S_J_START;
                    end
                end
                S_J_START: begin
                    a_in <= {iv_r, 32'd1};
                    a_start <= 1'b1;
                    state <= S_J_WAIT;
                end
                S_J_WAIT: begin
                    if (a_done) begin
                        ej0_r <= a_out;
                        gh_y <= 128'd0;
                        aad_pos <= 11'd0;
                        cur <= 128'd0;
                        if (aad_len_r != 11'd0) state <= S_AAD_BYTE;
                        else if (enc_r) begin
                            data_pos <= 11'd0; ctr <= 32'd2;
                            state <= (data_len_r != 11'd0) ? S_CTR_ST : S_LEN_GH;
                        end else begin
                            data_pos <= 11'd0;
                            state <= (data_len_r != 11'd0) ? S_D1_BYTE : S_LEN_GH;
                        end
                    end
                end
                S_AAD_BYTE: begin
                    cur[127 - 8*aad_pos[3:0] -: 8] <= buf_rdata;
                    aad_pos <= aad_pos + 11'd1;
                    if (aad_pos[3:0] == 4'd15 || aad_last) state <= S_AAD_GH;
                end
                S_AAD_GH: begin
                    gh_y <= gh_next;
                    cur <= 128'd0;
                    if (aad_pos == aad_len_r) begin
                        data_pos <= 11'd0;
                        if (enc_r) begin
                            ctr <= 32'd2;
                            state <= (data_len_r != 11'd0) ? S_CTR_ST : S_LEN_GH;
                        end else begin
                            state <= (data_len_r != 11'd0) ? S_D1_BYTE : S_LEN_GH;
                        end
                    end else state <= S_AAD_BYTE;
                end
                S_D1_BYTE: begin
                    cur[127 - 8*data_pos[3:0] -: 8] <= buf_rdata;
                    data_pos <= data_pos + 11'd1;
                    if (data_pos[3:0] == 4'd15 || data_last) state <= S_D1_GH;
                end
                S_D1_GH: begin
                    gh_y <= gh_next;
                    cur <= 128'd0;
                    state <= (data_pos == data_len_r) ? S_LEN_GH : S_D1_BYTE;
                end
                S_CTR_ST: begin
                    a_in <= {iv_r, ctr};
                    a_start <= 1'b1;
                    state <= S_CTR_WAIT;
                end
                S_CTR_WAIT: begin
                    if (a_done) begin
                        ks <= a_out;
                        byte_i <= 4'd0;
                        cur <= 128'd0;
                        state <= S_TR_BYTE;
                    end
                end
                S_TR_BYTE: begin
                    if (enc_r) cur[127 - 8*byte_i -: 8] <= tr_out;
                    data_pos <= data_pos + 11'd1;
                    byte_i <= byte_i + 4'd1;
                    if (blk_last || data_last) begin
                        ctr <= ctr + 32'd1;
                        if (enc_r) state <= S_TR_GH;
                        else if (data_last) begin
                            tag_ok <= 1'b1;
                            state <= S_DONE;
                        end else state <= S_CTR_ST;
                    end
                end
                S_TR_GH: begin
                    gh_y <= gh_next;
                    cur <= 128'd0;
                    state <= (data_pos == data_len_r) ? S_LEN_GH : S_CTR_ST;
                end
                S_LEN_GH: begin
                    gh_y <= gh_next;
                    state <= S_TAG;
                end
                S_TAG: begin
                    tag_calc <= tag_now;
                    if (enc_r) begin
                        tag_ok <= 1'b1;
                        state <= S_DONE;
                    end else if (tag_now == tag_in_r) begin
                        if (data_len_r == 11'd0) begin
                            tag_ok <= 1'b1;
                            state <= S_DONE;
                        end else begin
                            dec_pass2 <= 1'b1;
                            data_pos <= 11'd0;
                            ctr <= 32'd2;
                            state <= S_CTR_ST;
                        end
                    end else begin
                        data_pos <= 11'd0;
                        tag_ok <= 1'b0;
                        state <= (data_len_r != 11'd0) ? S_ZERO : S_DONE;
                    end
                end
                S_ZERO: begin
                    data_pos <= data_pos + 11'd1;
                    if (data_last) state <= S_DONE;
                end
                S_DONE: begin
                    done <= 1'b1;
                    state <= S_IDLE;
                end
                default: state <= S_IDLE;
            endcase
        end
    end
endmodule
