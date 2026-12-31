module q9_control_fsm (
    input wire clk,
    input wire reset_n,
    input wire start,
    input wire law_ok,
    input wire quorum_ok,
    input wire test_ok,
    input wire calibrate_done,
    input wire gate_done,
    input wire readout_done,
    input wire syndrome_nonzero,
    input wire all_stop,
    output reg [2:0] state,
    output reg drive_enable,
    output reg readout_enable,
    output reg correct_enable,
    output reg hold
);
    localparam IDLE = 3'd0;
    localparam CALIBRATE = 3'd1;
    localparam GATE = 3'd2;
    localparam READOUT = 3'd3;
    localparam CORRECT = 3'd4;
    localparam DONE = 3'd5;
    localparam HOLD = 3'd6;
    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            state <= IDLE;
        end else if (all_stop) begin
            state <= HOLD;
        end else begin
            case (state)
                IDLE: if (start && law_ok && quorum_ok && test_ok) state <= CALIBRATE;
                      else if (start) state <= HOLD;
                CALIBRATE: if (calibrate_done) state <= GATE;
                GATE: if (gate_done) state <= READOUT;
                READOUT: if (readout_done && syndrome_nonzero) state <= CORRECT;
                         else if (readout_done) state <= DONE;
                CORRECT: state <= DONE;
                DONE: state <= IDLE;
                HOLD: if (!all_stop && law_ok && quorum_ok && test_ok) state <= IDLE;
                default: state <= HOLD;
            endcase
        end
    end
    always @(*) begin
        drive_enable = (state == GATE);
        readout_enable = (state == READOUT);
        correct_enable = (state == CORRECT);
        hold = (state == HOLD);
    end
`ifdef FORMAL
    reg f_past_valid;
    reg f_reset_seen;
    initial f_past_valid = 1'b0;
    initial f_reset_seen = 1'b0;
    initial assume (!reset_n);
    always @(posedge clk) begin
        f_past_valid <= 1'b1;
        if (!reset_n) f_reset_seen <= 1'b1;
    end
    always @(*) begin
        if (f_reset_seen) begin
            assert (!drive_enable || state == GATE);
            assert (!readout_enable || state == READOUT);
            assert (!correct_enable || state == CORRECT);
            assert (!(drive_enable && readout_enable));
            assert (!(drive_enable && correct_enable));
            assert (!(readout_enable && correct_enable));
            assert (!hold || (!drive_enable && !readout_enable && !correct_enable));
            assert (state != 3'd7);
        end
    end
    always @(posedge clk) begin
        if (f_past_valid && $past(reset_n) && reset_n) begin
            if ($past(all_stop)) assert (state == HOLD);
            if ($past(state == IDLE) && $past(start) && !$past(all_stop) &&
                !($past(law_ok) && $past(quorum_ok) && $past(test_ok)))
                assert (state == HOLD);
            if ($past(state == IDLE) && $past(start) && !$past(all_stop) &&
                $past(law_ok) && $past(quorum_ok) && $past(test_ok))
                assert (state == CALIBRATE);
            if (state == GATE) assert ($past(state) == CALIBRATE || $past(state) == GATE);
            if (state == READOUT) assert ($past(state) == GATE || $past(state) == READOUT);
            if (state == CORRECT) assert ($past(state) == READOUT);
        end
    end
`endif
endmodule
