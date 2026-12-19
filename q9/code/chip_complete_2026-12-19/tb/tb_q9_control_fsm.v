module tb_q9_control_fsm;
    reg clk = 0;
    reg reset_n = 0;
    reg start = 0;
    reg law_ok = 1;
    reg quorum_ok = 1;
    reg test_ok = 1;
    reg calibrate_done = 0;
    reg gate_done = 0;
    reg readout_done = 0;
    reg syndrome_nonzero = 0;
    reg all_stop = 0;
    wire [2:0] state;
    wire drive_enable;
    wire readout_enable;
    wire correct_enable;
    wire hold;
    q9_control_fsm dut (.clk(clk), .reset_n(reset_n), .start(start), .law_ok(law_ok),
        .quorum_ok(quorum_ok), .test_ok(test_ok), .calibrate_done(calibrate_done),
        .gate_done(gate_done), .readout_done(readout_done),
        .syndrome_nonzero(syndrome_nonzero), .all_stop(all_stop), .state(state),
        .drive_enable(drive_enable), .readout_enable(readout_enable),
        .correct_enable(correct_enable), .hold(hold));
    always #5 clk = ~clk;
    initial begin
        #12 reset_n = 1;
        start = 1; #10 start = 0;
        if (state !== 3'd1) begin $display("FAIL calibrate"); $finish; end
        calibrate_done = 1; #10 calibrate_done = 0;
        if (state !== 3'd2 || !drive_enable) begin $display("FAIL gate"); $finish; end
        gate_done = 1; #10 gate_done = 0;
        if (state !== 3'd3 || !readout_enable) begin $display("FAIL readout"); $finish; end
        syndrome_nonzero = 1; readout_done = 1; #10 readout_done = 0;
        if (state !== 3'd4 || !correct_enable) begin $display("FAIL correct"); $finish; end
        #10;
        if (state !== 3'd5) begin $display("FAIL done"); $finish; end
        #10;
        quorum_ok = 0; start = 1; #10 start = 0;
        if (state !== 3'd6 || !hold) begin $display("FAIL hold"); $finish; end
        quorum_ok = 1; #10;
        if (state !== 3'd0) begin $display("FAIL release"); $finish; end
        all_stop = 1; #10;
        if (state !== 3'd6 || !hold) begin $display("FAIL all_stop"); $finish; end
        $display("Q9_CONTROL_FSM_PASS");
        $finish;
    end
endmodule
