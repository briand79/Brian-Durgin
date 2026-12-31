// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// tb_entropy_conditioner: benches entropy_conditioner with its health tests.
//  Scenario 1 (healthy model): entropy_source_model (simulation model only)
//    feeds the conditioner. Two conditioned blocks must be released, no
//    fault, the adaptive-proportion windows pass, the 128-bit entropy_in
//    tap equals the top half of the first digest, and the two digests
//    differ because the block counter increments. The first digest is
//    printed as ENTROPY_DIGEST1 for the Python reference comparison.
//  Scenario 2 (stuck-at): a constant 1 bit stream must trip the repetition
//    count test, raise the sticky fault, block raw_ready and release no
//    output. clear_fault then re-arms the input.
//  Scenario 3 (biased): a repeating 1110 stream (75 percent ones) must
//    trip the adaptive proportion test at the end of the first window
//    with a target count of 768, and release no output.
`default_nettype none
module tb_entropy_conditioner;
    reg clk = 1'b0, rst = 1'b1, clear_fault = 1'b0;
    reg use_model = 1'b1, drv_valid = 1'b0, drv_bit = 1'b0;
    wire model_bit, model_valid;
    wire raw_ready, out_valid, fault, fault_rct, fault_apt, apt_window_done;
    wire [255:0] conditioned;
    wire [127:0] entropy_in;
    wire [10:0] apt_count;
    wire [31:0] bits_seen, blocks_out, blocks_blocked;
    integer checks = 0, errors = 0, out_pulses = 0, apt_passes = 0, i = 0, guard = 0;
    integer bits_at_second = 0;
    reg [255:0] digest1, digest2;
    always #5 clk = ~clk;
    entropy_source_model u_model(.clk(clk), .rst(rst), .enable(raw_ready && use_model),
                                 .raw_bit(model_bit), .raw_valid(model_valid));
    wire raw_valid = use_model ? (model_valid && raw_ready) : drv_valid;
    wire raw_bit = use_model ? model_bit : drv_bit;
    entropy_conditioner dut(.clk(clk), .rst(rst), .clear_fault(clear_fault),
        .raw_valid(raw_valid), .raw_bit(raw_bit), .raw_ready(raw_ready),
        .out_valid(out_valid), .conditioned(conditioned), .entropy_in(entropy_in),
        .fault(fault), .fault_rct(fault_rct), .fault_apt(fault_apt),
        .apt_window_done(apt_window_done), .apt_count(apt_count),
        .bits_seen(bits_seen), .blocks_out(blocks_out), .blocks_blocked(blocks_blocked));
    always @(posedge clk) begin
        if (out_valid) begin
            if (out_pulses == 1) bits_at_second = bits_seen;
            out_pulses = out_pulses + 1;
        end
        if (apt_window_done) apt_passes = apt_passes + 1;
    end
    task chk(input cond, input [8*48-1:0] name);
    begin
        checks = checks + 1;
        if (!cond) begin errors = errors + 1; $display("FAIL %0s", name); end
    end endtask
    task do_reset;
    begin
        rst = 1'b1; drv_valid = 1'b0; clear_fault = 1'b0;
        repeat (4) @(posedge clk);
        @(negedge clk); rst = 1'b0;
        out_pulses = 0; apt_passes = 0;
    end endtask
    task send_bit(input b);
    begin
        @(negedge clk); drv_bit = b; drv_valid = 1'b1;
        @(posedge clk); #1;
    end endtask
    initial begin
        // ---- scenario 1: healthy model source ----
        use_model = 1'b1;
        do_reset;
        guard = 0;
        while (out_pulses < 1 && guard < 200000) begin @(posedge clk); #1; guard = guard + 1; end
        digest1 = conditioned;
        chk(out_pulses == 1, "healthy model releases first conditioned block");
        chk(entropy_in == digest1[255:128], "entropy_in is top half of first digest");
        chk(fault === 1'b0, "healthy model raises no fault");
        chk(apt_passes >= 1, "first APT window passed for healthy model");
        while (out_pulses < 2 && guard < 400000) begin @(posedge clk); #1; guard = guard + 1; end
        digest2 = conditioned;
        chk(out_pulses == 2, "healthy model releases second conditioned block");
        chk(blocks_out == 32'd2, "blocks_out counts two released blocks");
        chk(digest2 !== digest1, "block counter makes second digest differ");
        chk(fault === 1'b0, "no fault after two healthy blocks");
        chk(bits_at_second == 2048, "health tests saw exactly 2048 model bits");
        $display("ENTROPY_BITS_HEALTHY %0d", bits_at_second);
        $display("ENTROPY_DIGEST1 %h", digest1);
        $display("ENTROPY_DIGEST2 %h", digest2);
        // ---- scenario 2: stuck-at source trips the RCT ----
        use_model = 1'b0;
        do_reset;
        for (i = 0; i < 64; i = i + 1) send_bit(1'b1);
        @(negedge clk); drv_valid = 1'b0;
        repeat (4) @(posedge clk); #1;
        chk(fault_rct === 1'b1, "stuck-at stream trips repetition count test");
        chk(fault === 1'b1, "stuck-at stream raises sticky fault");
        chk(fault_apt === 1'b0, "stuck-at stream does not trip APT first");
        chk(out_pulses == 0, "stuck-at stream releases no conditioned output");
        chk(blocks_out == 32'd0, "blocks_out stays zero for stuck-at stream");
        chk(raw_ready === 1'b0, "fault blocks raw_ready");
        @(negedge clk); clear_fault = 1'b1;
        @(posedge clk); #1;
        @(negedge clk); clear_fault = 1'b0;
        chk(fault === 1'b0, "clear_fault clears the sticky fault");
        for (i = 0; i < 16; i = i + 1) send_bit(i[0]);
        @(negedge clk); drv_valid = 1'b0;
        chk(fault === 1'b0, "alternating bits after clear raise no fault");
        // ---- scenario 3: biased source trips the APT ----
        do_reset;
        for (i = 0; i < 1024; i = i + 1) send_bit((i % 4) != 3);
        @(negedge clk); drv_valid = 1'b0;
        repeat (6) @(posedge clk); #1;
        chk(fault_apt === 1'b1, "biased stream trips adaptive proportion test");
        chk(fault === 1'b1, "biased stream raises sticky fault");
        chk(apt_count == 11'd768, "APT target count is 768 of 1024");
        chk(out_pulses == 0, "biased stream releases no conditioned output");
        chk(blocks_out == 32'd0, "blocks_out stays zero for biased stream");
        chk(blocks_blocked >= 32'd1, "faulted window block is discarded");
        $display("TB_ENTROPY_CONDITIONER RESULT checks=%0d passed=%0d failed=%0d",
                 checks, checks - errors, errors);
        if (errors == 0) $display("TB_ENTROPY_CONDITIONER PASS");
        else $display("TB_ENTROPY_CONDITIONER FAIL");
        $finish;
    end
    initial begin
        #20000000;
        $display("TB_ENTROPY_CONDITIONER TIMEOUT");
        $display("TB_ENTROPY_CONDITIONER RESULT checks=%0d passed=%0d failed=%0d",
                 checks, checks - errors, errors + 1);
        $display("TB_ENTROPY_CONDITIONER FAIL");
        $finish;
    end
endmodule
`default_nettype wire
