`timescale 1ns/1ps
module red_team_monitor_tb;
    reg clk = 0, rst = 1;
    reg unknown_opcode = 0, mesh_ok = 1;
    reg op_chip_ok = 0, pin_ok = 0, freeze_clear_req = 0;
    wire alert_valid, frozen, all_stop, zeroized;
    wire [7:0] alert_code;
    wire [1:0] alert_sev;

    always #5 clk = ~clk;

    redteam_monitor dut (
        .clk(clk), .rst(rst),
        .glitch_volt(1'b0), .glitch_clk(1'b0), .glitch_temp(1'b0),
        .mesh_ok(mesh_ok), .unknown_opcode(unknown_opcode), .undeclared_access(1'b0),
        .rate_event(1'b0), .rate_limit(16'd100), .drift_value(16'd0),
        .drift_limit(16'd100), .ext_allstop(1'b0),
        .op_chip_ok(op_chip_ok), .pin_ok(pin_ok), .freeze_clear_req(freeze_clear_req),
        .allstop_clear_req(1'b0), .quorum_ok(1'b0),
        .alert_valid(alert_valid), .alert_code(alert_code), .alert_sev(alert_sev),
        .frozen(frozen), .all_stop(all_stop), .zeroize(), .zeroized(zeroized),
        .alert_status(), .alert_count(), .glitch_count(), .coalesced(), .mesh_intact()
    );

    task sample;
        input integer tick;
        begin
            @(posedge clk); #1;
            $display("REDTEAM_V1 %0d %b %0d %0d %b %b %b",
                     tick, alert_valid, alert_code, alert_sev, frozen, all_stop, zeroized);
        end
    endtask

    initial begin
        repeat (2) @(posedge clk);
        @(negedge clk); rst = 0;
        sample(1);
        if (frozen !== 1'b0 || all_stop !== 1'b0 || alert_valid !== 1'b0)
            $fatal(1, "unexpected initial monitor state");
        @(negedge clk); unknown_opcode = 1;
        sample(2);
        if (alert_valid !== 1'b1 || alert_code !== 8'd5 || alert_sev !== 2'd1 || frozen !== 1'b1)
            $fatal(1, "unknown opcode did not freeze and alert");
        @(negedge clk); unknown_opcode = 0; freeze_clear_req = 1;
        sample(3);
        if (frozen !== 1'b1)
            $fatal(1, "unauthorized freeze clear");
        @(negedge clk); freeze_clear_req = 0;
        sample(4);
        if (frozen !== 1'b1)
            $fatal(1, "freeze did not remain latched");
        @(negedge clk); op_chip_ok = 1; pin_ok = 1; freeze_clear_req = 1;
        sample(5);
        if (frozen !== 1'b0 || alert_valid !== 1'b1 || alert_code !== 8'd12 || alert_sev !== 2'd0)
            $fatal(1, "authorized simulated clear failed");
        @(negedge clk); freeze_clear_req = 0;
        sample(6);
        @(negedge clk);
        sample(7);
        if (frozen !== 1'b0 || all_stop !== 1'b0)
            $fatal(1, "monitor did not remain clear");

        @(negedge clk); mesh_ok = 0;
        repeat (2) @(posedge clk);
        sample(8);
        if (frozen !== 1'b1 || all_stop !== 1'b1 || zeroized !== 1'b1 ||
            alert_valid !== 1'b1 || alert_code !== 8'd4 || alert_sev !== 2'd3)
            $fatal(1, "simulated mesh break did not latch severe state");
        $finish;
    end
endmodule
