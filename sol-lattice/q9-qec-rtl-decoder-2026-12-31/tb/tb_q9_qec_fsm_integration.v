// tb_q9_qec_fsm_integration.v
// Integration bench: the unmodified q9_control_fsm from
// chip_complete_2026-12-19 drives q9_qec_correct_stage. A unit1 fault
// is presented at READOUT; the FSM must enter CORRECT, correct_enable
// must latch the corrected word in the stage, and the FSM must reach
// DONE. A clean readout must skip CORRECT entirely.
`timescale 1ns/1ps
module tb_q9_qec_fsm_integration;
    reg clk = 0;
    reg reset_n = 0;
    reg start = 0;
    reg law_ok = 1;
    reg quorum_ok = 1;
    reg test_ok = 1;
    reg calibrate_done = 0;
    reg gate_done = 0;
    reg readout_done = 0;
    reg all_stop = 0;
    reg [3:0] unit0;
    reg [3:0] unit1;
    reg [3:0] unit2;
    wire [2:0] state;
    wire drive_enable;
    wire readout_enable;
    wire correct_enable;
    wire hold;
    wire syndrome_nonzero;
    wire [3:0] corrected0;
    wire [3:0] corrected1;
    wire [3:0] corrected2;
    wire [3:0] corrected_value;
    wire [2:0] fault_code;
    wire stage_done;
    integer errors;

    q9_control_fsm fsm (
        .clk(clk), .reset_n(reset_n), .start(start), .law_ok(law_ok),
        .quorum_ok(quorum_ok), .test_ok(test_ok),
        .calibrate_done(calibrate_done), .gate_done(gate_done),
        .readout_done(readout_done), .syndrome_nonzero(syndrome_nonzero),
        .all_stop(all_stop), .state(state), .drive_enable(drive_enable),
        .readout_enable(readout_enable), .correct_enable(correct_enable),
        .hold(hold)
    );

    q9_qec_correct_stage stage (
        .clk(clk), .reset_n(reset_n), .correct_enable(correct_enable),
        .unit0(unit0), .unit1(unit1), .unit2(unit2),
        .syndrome_nonzero(syndrome_nonzero),
        .corrected0(corrected0), .corrected1(corrected1),
        .corrected2(corrected2), .corrected_value(corrected_value),
        .fault_code(fault_code), .done(stage_done)
    );

    always #5 clk = ~clk;

    initial begin
        errors = 0;
        unit0 = 4'd5; unit1 = 4'd7; unit2 = 4'd5;
        #12 reset_n = 1;
        start = 1; #10 start = 0;
        if (state !== 3'd1) begin errors = errors + 1; $display("FAIL calibrate"); end
        calibrate_done = 1; #10 calibrate_done = 0;
        if (state !== 3'd2 || !drive_enable) begin errors = errors + 1; $display("FAIL gate"); end
        gate_done = 1; #10 gate_done = 0;
        if (state !== 3'd3 || !readout_enable || !syndrome_nonzero) begin errors = errors + 1; $display("FAIL readout"); end
        readout_done = 1; #10 readout_done = 0;
        if (state !== 3'd4 || !correct_enable) begin errors = errors + 1; $display("FAIL correct state"); end
        #10;
        if (state !== 3'd5) begin errors = errors + 1; $display("FAIL done state"); end
        if (!stage_done) begin errors = errors + 1; $display("FAIL stage done"); end
        if (corrected0 !== 4'd5 || corrected1 !== 4'd5 || corrected2 !== 4'd5
            || corrected_value !== 4'd5 || fault_code !== 3'd2) begin
            errors = errors + 1; $display("FAIL corrected word");
        end
        #10;
        if (stage_done) begin errors = errors + 1; $display("FAIL stage done pulse width"); end
        if (state !== 3'd0) begin errors = errors + 1; $display("FAIL back to idle"); end

        unit0 = 4'd3; unit1 = 4'd3; unit2 = 4'd3;
        start = 1; #10 start = 0;
        calibrate_done = 1; #10 calibrate_done = 0;
        gate_done = 1; #10 gate_done = 0;
        if (state !== 3'd3 || syndrome_nonzero) begin errors = errors + 1; $display("FAIL clean readout"); end
        readout_done = 1; #10 readout_done = 0;
        if (state !== 3'd5 || correct_enable) begin errors = errors + 1; $display("FAIL clean skips correct"); end

        if (errors == 0)
            $display("TB_Q9_QEC_FSM_INTEGRATION_PASS");
        else
            $display("TB_Q9_QEC_FSM_INTEGRATION_FAIL errors=%0d", errors);
        $finish;
    end
endmodule
