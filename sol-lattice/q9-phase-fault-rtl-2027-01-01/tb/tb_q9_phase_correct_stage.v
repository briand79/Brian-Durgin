// tb_q9_phase_correct_stage.v
// Bench for q9_phase_correct_stage: reset state, latch of a faulty
// readout under correct_enable with a one-cycle done pulse, latch
// of a clean readout, and done falling when enable drops. The
// faulty readout is the reference codeword with unit 4 shifted by
// 3 (a phase fault of exponent 3 at unit 4 in the dual domain).
`timescale 1ns/1ps
module tb_q9_phase_correct_stage;
    reg        clk;
    reg        reset_n;
    reg        correct_enable;
    reg  [3:0] u0;
    reg  [3:0] u1;
    reg  [3:0] u2;
    reg  [3:0] u3;
    reg  [3:0] u4;
    reg  [3:0] u5;
    reg  [3:0] u6;
    reg  [3:0] u7;
    reg  [3:0] u8;
    wire       syndrome_nonzero;
    wire [3:0] c0;
    wire [3:0] c1;
    wire [3:0] c2;
    wire [3:0] c3;
    wire [3:0] c4;
    wire [3:0] c5;
    wire [3:0] c6;
    wire [3:0] c7;
    wire [3:0] c8;
    wire [1:0] status_code;
    wire [3:0] fault_position;
    wire [3:0] correction_value;
    wire       done;

    integer errors;
    integer checks;

    q9_phase_correct_stage dut (
        .clk(clk), .reset_n(reset_n), .correct_enable(correct_enable),
        .unit0(u0), .unit1(u1), .unit2(u2), .unit3(u3), .unit4(u4),
        .unit5(u5), .unit6(u6), .unit7(u7), .unit8(u8),
        .syndrome_nonzero(syndrome_nonzero),
        .corrected0(c0), .corrected1(c1), .corrected2(c2),
        .corrected3(c3), .corrected4(c4), .corrected5(c5),
        .corrected6(c6), .corrected7(c7), .corrected8(c8),
        .status_code(status_code), .fault_position(fault_position),
        .correction_value(correction_value), .done(done)
    );

    task expect;
        input condition;
        input [8*48-1:0] label;
        begin
            checks = checks + 1;
            if (!condition) begin
                errors = errors + 1;
                $display("FAIL %0s", label);
            end
        end
    endtask

    always #5 clk = !clk;

    initial begin
        errors = 0;
        checks = 0;
        clk = 0;
        reset_n = 0;
        correct_enable = 0;
        // Reference codeword (0,1,8,2,3,4,7,5,6) with unit 4
        // shifted by 3: 3 becomes 6.
        u0 = 0; u1 = 1; u2 = 8; u3 = 2; u4 = 6;
        u5 = 4; u6 = 7; u7 = 5; u8 = 6;
        #12;
        expect(done == 0 && status_code == 2'd0 && c4 == 0,
               "reset clears outputs and done");
        expect(syndrome_nonzero == 1,
               "syndrome_nonzero live on faulty readout");
        reset_n = 1;
        correct_enable = 1;
        @(posedge clk); #1;
        expect(done == 1 && status_code == 2'd1 && fault_position == 4
               && correction_value == 6,
               "faulty readout latched with position and correction");
        expect(c0 == 0 && c1 == 1 && c2 == 8 && c3 == 2 && c4 == 3
               && c5 == 4 && c6 == 7 && c7 == 5 && c8 == 6,
               "latched corrected word is the reference codeword");
        correct_enable = 0;
        @(posedge clk); #1;
        expect(done == 0, "done falls one cycle after enable drops");
        expect(c4 == 3 && status_code == 2'd1,
               "latched result held while enable low");
        // Clean readout: the reference codeword itself.
        u4 = 3;
        #1;
        expect(syndrome_nonzero == 0, "clean readout syndrome zero");
        correct_enable = 1;
        @(posedge clk); #1;
        expect(done == 1 && status_code == 2'd0 && c4 == 3,
               "clean readout latched as clean");
        correct_enable = 0;
        @(posedge clk); #1;
        expect(done == 0, "done falls after clean latch");

        if (errors == 0)
            $display("TB_Q9_PHASE_CORRECT_STAGE_PASS checks=%0d errors=%0d",
                     checks, errors);
        else
            $display("TB_Q9_PHASE_CORRECT_STAGE_FAIL checks=%0d errors=%0d",
                     checks, errors);
        $finish;
    end
endmodule
