// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// entropy_health_tests: SP 800-90B-style online health tests over a raw
// bit stream, one accepted bit per clock (in_valid high). Two tests run
// continuously, following the structure of SP 800-90B section 4.4 for a
// binary (one bit per sample) source:
//
//  * Repetition Count Test (RCT, 90B 4.4.1): counts consecutive identical
//    bits. A run reaching RCT_CUTOFF identical bits in a row raises
//    fault_rct. For an unbiased binary source a run of 32 has probability
//    2^-31 per starting position, so the cutoff sits far outside healthy
//    behaviour and a stuck-at source trips it after exactly 32 bits.
//
//  * Adaptive Proportion Test (APT, 90B 4.4.2): non-overlapping windows of
//    APT_WINDOW (1024) bits. The first bit of a window is the target value;
//    the test counts how many bits in the window equal the target. A count
//    above APT_CUTOFF (600 of 1024, against an unbiased mean of 512 and a
//    standard deviation of 16) raises fault_apt at the end of that window.
//    A 75 percent biased stream counts about 768 and trips.
//
// Both faults are sticky: once raised they stay raised until rst or
// clear_fault, and the combined fault output is what the conditioner uses
// to block every conditioned output. The cutoffs are prototype parameters
// in the 90B form, not a 90B validation: a real source would have its
// cutoffs derived from its measured min-entropy per 90B, which is a
// silicon characterisation step (build mode), not coding.
`default_nettype none
module entropy_health_tests #(
    parameter integer RCT_CUTOFF = 32,
    parameter integer APT_WINDOW = 1024,
    parameter integer APT_CUTOFF = 600
) (
    input  wire clk,
    input  wire rst,
    input  wire clear_fault,
    input  wire in_valid,
    input  wire in_bit,
    output reg  fault,
    output reg  fault_rct,
    output reg  fault_apt,
    output reg  apt_window_done,   // one-cycle pulse: a window passed
    output reg  [10:0] apt_count,  // target count of the last finished window
    output reg  [31:0] bits_seen
);
    reg        prev_bit;
    reg        have_prev;
    reg [31:0] run_len;
    reg        apt_target;
    reg [10:0] apt_pos;            // 0 .. APT_WINDOW-1 within the window
    reg [10:0] apt_run_count;
    wire [10:0] apt_count_next = (apt_pos == 11'd0) ? 11'd1
                               : apt_run_count + (in_bit == apt_target ? 11'd1 : 11'd0);
    wire apt_last = in_valid && (apt_pos == APT_WINDOW - 1);
    always @(posedge clk) begin
        apt_window_done <= 1'b0;
        if (rst || clear_fault) begin
            fault <= 1'b0; fault_rct <= 1'b0; fault_apt <= 1'b0;
            prev_bit <= 1'b0; have_prev <= 1'b0; run_len <= 32'd0;
            apt_target <= 1'b0; apt_pos <= 11'd0; apt_run_count <= 11'd0;
            apt_count <= 11'd0; bits_seen <= 32'd0;
        end else if (in_valid) begin
            bits_seen <= bits_seen + 32'd1;
            // repetition count test
            if (!have_prev) begin
                have_prev <= 1'b1; prev_bit <= in_bit; run_len <= 32'd1;
            end else if (in_bit == prev_bit) begin
                run_len <= run_len + 32'd1;
                if (run_len + 32'd1 >= RCT_CUTOFF) begin
                    fault_rct <= 1'b1; fault <= 1'b1;
                end
            end else begin
                prev_bit <= in_bit; run_len <= 32'd1;
            end
            // adaptive proportion test
            if (apt_pos == 11'd0) apt_target <= in_bit;
            apt_run_count <= apt_count_next;
            if (apt_last) begin
                apt_pos <= 11'd0;
                apt_count <= apt_count_next;
                if (apt_count_next > APT_CUTOFF) begin
                    fault_apt <= 1'b1; fault <= 1'b1;
                end else begin
                    apt_window_done <= 1'b1;
                end
            end else begin
                apt_pos <= apt_pos + 11'd1;
            end
        end
    end
endmodule
`default_nettype wire
