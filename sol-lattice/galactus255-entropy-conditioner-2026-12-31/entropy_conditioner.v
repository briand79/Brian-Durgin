// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// entropy_conditioner: hash-based entropy conditioner with SP 800-90B-style
// health tests, sitting where a board entropy source would feed the
// galactus_crypto boot nonce input (entropy_in, 128 bits, today a board
// placeholder latched at the first SEAL).
//
// Raw bits arrive one per clock on raw_bit while raw_valid && raw_ready.
// entropy_health_tests watches every accepted bit (repetition count and
// adaptive proportion tests). Accepted bits are packed MSB first into one
// 1024-bit block, which is exactly one adaptive-proportion window, so no
// conditioned output can be released before the window that produced it
// has passed the adaptive proportion test.
//
// Conditioning (this package's definition, matched bit for bit by the
// Python reference in the test runner):
//   conditioned = SHA-256("G255/ENTROPY/v1" || 0x00 || raw_block_128_bytes
//                         || block_counter_32_bit_big_endian)
// using the repository's own sha256_stream / sha256_core (FIPS 180-4),
// the same SHA-256 convention galactus_crypto uses for its challenge,
// action and PIN digests. block_counter starts at 0 after reset and
// increments once per released block, so identical raw blocks never
// repeat a conditioned output. The 128-bit entropy_in output for
// galactus_crypto is the top half of the digest, entropy_in =
// conditioned[255:128].
//
// Blocking: a health fault is sticky. It discards any partial block,
// stops raw_ready, prevents the hash from starting, and suppresses
// out_valid until rst or clear_fault. A fault raised at the end of a
// window discards that whole window's block before any output.
//
// The conditioner and the health tests are real coding. They create no
// entropy: whatever feeds raw_bit decides the entropy, and in this
// package the only feeder is entropy_source_model, a simulation model.
// Real entropy is silicon (build mode).
`default_nettype none
module entropy_conditioner (
    input  wire         clk,
    input  wire         rst,
    input  wire         clear_fault,
    input  wire         raw_valid,
    input  wire         raw_bit,
    output wire         raw_ready,
    output reg          out_valid,
    output reg  [255:0] conditioned,
    output wire [127:0] entropy_in,
    output wire         fault,
    output wire         fault_rct,
    output wire         fault_apt,
    output wire         apt_window_done,
    output wire [10:0]  apt_count,
    output wire [31:0]  bits_seen,
    output reg  [31:0]  blocks_out,
    output reg  [31:0]  blocks_blocked
);
    localparam ST_COLLECT=3'd0, ST_CHECK=3'd1, ST_START=3'd2, ST_FEED=3'd3,
               ST_WAIT=3'd4, ST_BLOCKED=3'd5;
    localparam [8*16-1:0] S_DOM = {"G255/ENTROPY/v1", 8'h00};
    localparam integer FEED_LEN = 148;   // 16 domain + 128 raw + 4 counter
    reg [2:0]   st;
    reg [1023:0] blk;
    reg [7:0]   cur_byte;
    reg [2:0]   bit_pos;
    reg [6:0]   byte_cnt;
    reg [31:0]  block_ctr;
    reg [7:0]   feed_idx;
    reg         sh_start, sh_fe;
    wire        sh_v, sh_last;
    wire        sh_rdy, sh_done;
    wire [255:0] sh_dig;
    assign raw_ready = (st == ST_COLLECT) && !fault;
    assign entropy_in = conditioned[255:128];
    assign sh_v = (st == ST_FEED) && sh_rdy;
    assign sh_last = sh_v && (feed_idx == FEED_LEN - 1);
    entropy_health_tests u_health(
        .clk(clk), .rst(rst), .clear_fault(clear_fault),
        .in_valid(raw_valid && raw_ready), .in_bit(raw_bit),
        .fault(fault), .fault_rct(fault_rct), .fault_apt(fault_apt),
        .apt_window_done(apt_window_done), .apt_count(apt_count),
        .bits_seen(bits_seen));
    sha256_stream u_sh(
        .clk(clk), .rst(rst), .start(sh_start), .in_valid(sh_v),
        .in_byte(feed_byte), .in_last(sh_last), .finish_empty(sh_fe),
        .in_ready(sh_rdy), .done(sh_done), .digest(sh_dig));
    function [7:0] dom_byte(input [7:0] j);
        reg [127:0] t;
        begin t = S_DOM >> (8 * (15 - j)); dom_byte = t[7:0]; end
    endfunction
    function [7:0] blk_byte(input [7:0] j);
        reg [1023:0] t;
        begin t = blk >> (8 * (127 - j)); blk_byte = t[7:0]; end
    endfunction
    function [7:0] ctr_byte(input [7:0] j);
        reg [31:0] t;
        begin t = block_ctr >> (8 * (3 - j)); ctr_byte = t[7:0]; end
    endfunction
    reg [7:0] feed_byte;
    always @(*) begin
        if (feed_idx < 8'd16) feed_byte = dom_byte(feed_idx);
        else if (feed_idx < 8'd144) feed_byte = blk_byte(feed_idx - 8'd16);
        else feed_byte = ctr_byte(feed_idx - 8'd144);
    end
    wire [7:0] byte_next = {cur_byte[6:0], raw_bit};
    always @(posedge clk) begin
        sh_start <= 1'b0; sh_fe <= 1'b0;
        out_valid <= 1'b0;
        if (rst) begin
            st <= ST_COLLECT; blk <= 1024'd0; cur_byte <= 8'd0; bit_pos <= 3'd0;
            byte_cnt <= 7'd0; block_ctr <= 32'd0; feed_idx <= 8'd0;
            conditioned <= 256'd0; blocks_out <= 32'd0; blocks_blocked <= 32'd0;
        end else case (st)
            ST_COLLECT: begin
                if (fault) begin
                    st <= ST_BLOCKED; blocks_blocked <= blocks_blocked + 32'd1;
                    bit_pos <= 3'd0; byte_cnt <= 7'd0; cur_byte <= 8'd0;
                end else if (raw_valid && raw_ready) begin
                    cur_byte <= byte_next;
                    if (bit_pos == 3'd7) begin
                        blk <= {blk[1015:0], byte_next};
                        bit_pos <= 3'd0; cur_byte <= 8'd0;
                        if (byte_cnt == 7'd127) begin
                            byte_cnt <= 7'd0; st <= ST_CHECK;
                        end else byte_cnt <= byte_cnt + 7'd1;
                    end else bit_pos <= bit_pos + 3'd1;
                end
            end
            ST_CHECK: begin
                if (fault) begin
                    st <= ST_BLOCKED; blocks_blocked <= blocks_blocked + 32'd1;
                end else begin
                    sh_start <= 1'b1; feed_idx <= 8'd0; st <= ST_FEED;
                end
            end
            ST_FEED: begin
                if (sh_rdy) begin
                    feed_idx <= feed_idx + 8'd1;
                    if (feed_idx == FEED_LEN - 1) st <= ST_WAIT;
                end
            end
            ST_WAIT: begin
                if (sh_done) begin
                    conditioned <= sh_dig;
                    out_valid <= 1'b1;
                    blocks_out <= blocks_out + 32'd1;
                    block_ctr <= block_ctr + 32'd1;
                    st <= ST_COLLECT;
                end
            end
            ST_BLOCKED: begin
                if (clear_fault) begin
                    st <= ST_COLLECT; bit_pos <= 3'd0; byte_cnt <= 7'd0; cur_byte <= 8'd0;
                end
            end
            default: st <= ST_COLLECT;
        endcase
    end
endmodule
`default_nettype wire
