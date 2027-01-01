// Minimal reproduction of the sat/smtbmc disagreement mechanism.
// An assertion that is true only under an $assume on the environment.
// All registers carry initial values, so initial-state semantics cannot
// be the cause: the ONLY difference between the two runs below is
// whether the solver enforces the $assume cell.
//   yosys sat -seq 4 -prove-asserts                  -> FAIL (assume ignored)
//   yosys sat -seq 4 -prove-asserts -set-assumes      -> SUCCESS
//   smtbmc (SBY, either engine)                       -> SUCCESS (assumes always enforced)
`default_nettype none
module min_assume (
    input wire clk,
    input wire rst,
    input wire start,
    input wire zeroize
);
    reg       st;       // 0 = idle, 1 = running
    reg       f_seen;   // harness bookkeeping: a zeroize has been seen
    reg       f_done;   // harness bookkeeping: the (abstracted) sweep completed
    initial begin
        st = 1'b0;
        f_seen = 1'b0;
        f_done = 1'b0;
    end
    always @(posedge clk) begin
        if (rst) begin
            st <= 1'b0;
            f_seen <= 1'b0;
            f_done <= 1'b0;
        end else if (zeroize) begin
            f_seen <= 1'b1;
            f_done <= 1'b1;   // sweep abstracted to a single cycle
            st <= 1'b0;       // zeroize parks the FSM, as S_ZERO does in the real design
        end else if (st == 1'b0 && start) begin
            st <= 1'b1;
        end else if (st == 1'b1) begin
            st <= 1'b0;
        end
    end
`ifdef FORMAL
    always @(*) begin
        if (f_seen) assume (!start);
        assert (!f_done || st == 1'b0);
    end
`endif
endmodule
`default_nettype wire
