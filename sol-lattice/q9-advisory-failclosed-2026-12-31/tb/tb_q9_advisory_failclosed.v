`timescale 1ns/1ps
module tb_q9_advisory_failclosed;
    reg         clk = 0;
    reg         reset_n = 0;
    reg         req_valid = 0;
    reg         adv_valid = 0;
    reg  [31:0] adv_data = 0;
    reg  [7:0]  adv_checksum = 0;
    reg         adv_error = 0;
    wire        out_valid;
    wire [31:0] out_data;
    wire        proceed;
    wire        drop;
    wire [1:0]  drop_reason;
    wire        busy;
    wire [1:0]  state;

    integer checks = 0;
    integer failures = 0;
    integer downstream_steps = 0;
    integer downstream_with_advisory = 0;
    integer downstream_without_advisory = 0;
    integer guard = 0;
    reg     saw_proceed = 0;
    reg     saw_out_valid = 0;
    reg     saw_drop = 0;
    reg [1:0] saw_reason = 0;
    reg [31:0] saw_data = 0;

    q9_advisory_failclosed #(.DATA_WIDTH(32), .TIMEOUT_CLKS(8)) dut (
        .clk(clk), .reset_n(reset_n), .req_valid(req_valid),
        .adv_valid(adv_valid), .adv_data(adv_data),
        .adv_checksum(adv_checksum), .adv_error(adv_error),
        .out_valid(out_valid), .out_data(out_data), .proceed(proceed),
        .drop(drop), .drop_reason(drop_reason), .busy(busy), .state(state)
    );

    always #5 clk = ~clk;

    integer decision_count = 0;
    reg     last_out_valid = 0;
    reg     last_drop = 0;
    reg [1:0] last_reason = 0;
    reg [31:0] last_data = 0;
    integer start_count = 0;

    always @(posedge clk) begin
        if (proceed) begin
            downstream_steps = downstream_steps + 1;
            decision_count = decision_count + 1;
            last_out_valid = out_valid;
            last_drop = drop;
            last_reason = drop_reason;
            last_data = out_data;
            if (out_valid) downstream_with_advisory = downstream_with_advisory + 1;
            else downstream_without_advisory = downstream_without_advisory + 1;
        end
    end

    task check_ok;
        input condition;
        input [511:0] label;
        begin
            checks = checks + 1;
            if (!condition) begin
                failures = failures + 1;
                $display("FAIL %0s", label);
            end else begin
                $display("CHECK_PASS %0s", label);
            end
        end
    endtask

    task do_req;
        begin
            @(negedge clk); req_valid = 1;
            @(negedge clk); req_valid = 0;
        end
    endtask

    task wait_decision;
        begin
            start_count = decision_count;
            saw_proceed = 0; guard = 0;
            while (!saw_proceed && guard < 80) begin
                @(negedge clk);
                if (decision_count > start_count) saw_proceed = 1;
                guard = guard + 1;
            end
            saw_out_valid = last_out_valid;
            saw_drop = last_drop;
            saw_reason = last_reason;
            saw_data = last_data;
        end
    endtask

    task present_adv;
        input [31:0] data;
        input [7:0] checksum;
        input err;
        begin
            @(negedge clk);
            adv_data = data; adv_checksum = checksum; adv_error = err; adv_valid = 1;
            @(negedge clk);
            adv_valid = 0; adv_error = 0;
        end
    endtask

    initial begin
        repeat (3) @(negedge clk);
        reset_n = 1;
        @(negedge clk);

        do_req;
        present_adv(32'h12345678, 8'h08, 0);
        wait_decision;
        check_ok(saw_proceed == 1, "clean_proceed");
        check_ok(saw_out_valid == 1, "clean_out_valid");
        check_ok(saw_data == 32'h12345678, "clean_data_matches");
        check_ok(saw_drop == 0, "clean_no_drop");

        do_req;
        present_adv(32'hDEADBEEF, 8'h22, 1);
        wait_decision;
        check_ok(saw_proceed == 1, "error_proceed_without_advisory");
        check_ok(saw_out_valid == 0, "error_input_dropped");
        check_ok(saw_drop == 1, "error_drop_flag");
        check_ok(saw_reason == 2'd1, "error_reason_code");

        do_req;
        wait_decision;
        check_ok(saw_proceed == 1, "timeout_proceed_without_advisory");
        check_ok(saw_out_valid == 0, "timeout_input_dropped");
        check_ok(saw_drop == 1, "timeout_drop_flag");
        check_ok(saw_reason == 2'd2, "timeout_reason_code");

        do_req;
        present_adv(32'hAABBCCDD, 8'hFF, 0);
        wait_decision;
        check_ok(saw_proceed == 1, "malformed_proceed_without_advisory");
        check_ok(saw_out_valid == 0, "malformed_input_dropped");
        check_ok(saw_drop == 1, "malformed_drop_flag");
        check_ok(saw_reason == 2'd3, "malformed_reason_code");

        do_req;
        present_adv(32'h0BADF00D, 8'h00, 1);
        wait_decision;
        check_ok(saw_proceed == 1, "error_precedence_proceed");
        check_ok(saw_reason == 2'd1, "error_precedence_over_malformed");

        do_req;
        present_adv(32'h00000001, 8'h01, 0);
        wait_decision;
        check_ok(saw_proceed == 1, "recovery_proceed");
        check_ok(saw_out_valid == 1, "recovery_clean_passes_after_drops");
        check_ok(saw_data == 32'h00000001, "recovery_data_matches");

        @(posedge clk); #1;
        check_ok(downstream_steps == 6, "downstream_proceeded_all_six_decisions");
        check_ok(downstream_with_advisory == 2, "downstream_with_advisory_twice");
        check_ok(downstream_without_advisory == 4, "downstream_without_advisory_four_drops");

        $display("CHECKS %0d FAILURES %0d", checks, failures);
        if (failures == 0) $display("Q9_ADVISORY_FAILCLOSED_PASS");
        else $display("Q9_ADVISORY_FAILCLOSED_FAIL");
        $finish;
    end
endmodule
