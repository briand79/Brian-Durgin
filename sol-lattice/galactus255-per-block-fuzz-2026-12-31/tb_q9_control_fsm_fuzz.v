// tb_q9_control_fsm_fuzz: seeded random stimulus fuzz for q9_control_fsm.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
// Legal and illegal inputs are driven every cycle: random start attempts with
// random law, quorum and test flags, out-of-order done pulses, random all_stop,
// mid-run reset, and periodic illegal-state injection (state forced to 7).
// A cycle-exact reference model runs beside the DUT. Invariants checked:
//   state matches the reference model every cycle;
//   drive_enable only in GATE, readout_enable only in READOUT,
//   correct_enable only in CORRECT, hold only in HOLD;
//   all_stop forces HOLD on the next cycle; no-quorum start lands in HOLD.
`timescale 1ns/1ps
`default_nettype none
module tb_q9_control_fsm_fuzz;
    reg clk = 1'b0;
    always #5 clk = ~clk;
    reg reset_n = 1'b0;
    reg start = 1'b0, law_ok = 1'b0, quorum_ok = 1'b0, test_ok = 1'b0;
    reg calibrate_done = 1'b0, gate_done = 1'b0, readout_done = 1'b0;
    reg syndrome_nonzero = 1'b0, all_stop = 1'b0;
    wire [2:0] state;
    wire drive_enable, readout_enable, correct_enable, hold;
    q9_control_fsm dut (.clk(clk), .reset_n(reset_n), .start(start), .law_ok(law_ok),
        .quorum_ok(quorum_ok), .test_ok(test_ok), .calibrate_done(calibrate_done),
        .gate_done(gate_done), .readout_done(readout_done),
        .syndrome_nonzero(syndrome_nonzero), .all_stop(all_stop), .state(state),
        .drive_enable(drive_enable), .readout_enable(readout_enable),
        .correct_enable(correct_enable), .hold(hold));
    localparam IDLE = 3'd0, CALIBRATE = 3'd1, GATE = 3'd2, READOUT = 3'd3,
               CORRECT = 3'd4, DONE = 3'd5, HOLD = 3'd6;
    integer seed = 20261231;
    integer cycles = 20000;
    integer checks = 0, fails = 0;
    integer i, r;
    integer forced_pending = 0;
    integer rseed = 0;
    reg in_force = 1'b0;
    integer allstop_seen = 0, noquorum_seen = 0, illegal_seen = 0;
    reg [2:0] exp_state = IDLE;
    reg prev_all_stop = 1'b0;
    reg prev_reset_n = 1'b0;
    task check;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            if (cond !== 1'b1) begin
                fails = fails + 1;
                if (fails <= 20) $display("FAIL seed=%0d cycle=%0d %0s state=%0d exp=%0d", seed, i, name, state, exp_state);
            end
        end
    endtask
    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) exp_state <= IDLE;
        else if (forced_pending) exp_state <= HOLD;
        else if (all_stop) exp_state <= HOLD;
        else begin
            case (exp_state)
                IDLE: exp_state <= (start && law_ok && quorum_ok && test_ok) ? CALIBRATE :
                                   (start ? HOLD : IDLE);
                CALIBRATE: exp_state <= calibrate_done ? GATE : CALIBRATE;
                GATE: exp_state <= gate_done ? READOUT : GATE;
                READOUT: exp_state <= (readout_done && syndrome_nonzero) ? CORRECT :
                                      (readout_done ? DONE : READOUT);
                CORRECT: exp_state <= DONE;
                DONE: exp_state <= IDLE;
                HOLD: exp_state <= (!all_stop && law_ok && quorum_ok && test_ok) ? IDLE : HOLD;
                default: exp_state <= HOLD;
            endcase
        end
    end
    initial begin
        if (!$value$plusargs("seed=%d", seed)) seed = 20261231;
        if (!$value$plusargs("cycles=%d", cycles)) cycles = 20000;
        rseed = seed;
        r = $random(rseed);
        repeat (4) @(negedge clk);
        reset_n = 1'b1;
        for (i = 0; i < cycles; i = i + 1) begin
            @(negedge clk);
            r = $random(rseed);
            start = (r % 4 == 0);
            law_ok = ((r >> 3) % 5 != 0);
            quorum_ok = ((r >> 5) % 5 != 0);
            test_ok = ((r >> 7) % 5 != 0);
            calibrate_done = ((r >> 9) % 3 == 0);
            gate_done = ((r >> 11) % 3 == 0);
            readout_done = ((r >> 13) % 3 == 0);
            syndrome_nonzero = ((r >> 15) % 2 == 0);
            all_stop = ((r >> 17) % 23 == 0);
            reset_n = ((r >> 19) % 211 != 0);
            if (all_stop) allstop_seen = allstop_seen + 1;
            if (state == IDLE && start && !(law_ok && quorum_ok && test_ok) && !all_stop && reset_n)
                noquorum_seen = noquorum_seen + 1;
            if ((i % 5000) == 4999) begin
                in_force = 1'b1;
                reset_n = 1'b1; all_stop = 1'b0;
                force dut.state = 3'd7;
                #1;
                forced_pending = 1;
                illegal_seen = illegal_seen + 1;
                check(drive_enable === 1'b0 && readout_enable === 1'b0 &&
                      correct_enable === 1'b0 && hold === 1'b0,
                      "illegal state 7: no enables and no hold asserted");
                @(negedge clk);
                release dut.state;
                forced_pending = 0;
                exp_state = 3'd7;
                i = i + 1;
            end else begin
                forced_pending = 0;
            end
            #1;
            if (!in_force) check(state === exp_state, "state matches reference model");
            check(drive_enable === (state == GATE), "drive_enable only in GATE");
            check(readout_enable === (state == READOUT), "readout_enable only in READOUT");
            check(correct_enable === (state == CORRECT), "correct_enable only in CORRECT");
            check(hold === (state == HOLD), "hold only in HOLD");
            if (!in_force) check(state !== 3'd7, "state never rests at illegal value 7");
            if (!in_force && prev_all_stop && prev_reset_n && reset_n) check(state === HOLD, "all_stop forced HOLD");
            in_force = 1'b0;
            prev_all_stop = all_stop;
            prev_reset_n = reset_n;
        end
        check(allstop_seen > 0, "campaign exercised all_stop");
        check(noquorum_seen > 0, "campaign exercised no-quorum start attempts");
        check(illegal_seen > 0, "campaign exercised illegal state injection");
        $display("RESULT tb_q9_control_fsm_fuzz seed=%0d checks=%0d fails=%0d allstop=%0d noquorum=%0d illegal=%0d",
                 seed, checks, fails, allstop_seen, noquorum_seen, illegal_seen);
        $finish;
    end
endmodule
`default_nettype wire
