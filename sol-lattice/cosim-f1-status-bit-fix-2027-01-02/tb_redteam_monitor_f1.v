// Self-checking testbench: redteam_monitor host_zeroize_done input (F1 fix,
// 2027-01-02). Verifies that a completed host-commanded crypto zeroize sets
// the sticky zeroized latch (STATUS bit 4 at the top) without raising
// all-stop, without freezing and without emitting a zeroize pulse; that the
// latch stays sticky; that the ordinary all-stop clear path clears a
// host-set latch; and that the pre-existing severe-tamper and freeze paths
// are unchanged. Sensors are tied pre-synced (SENSORS_SYNCED=1) so the
// stimulus timing is cycle-simple.
`timescale 1ns/1ps
module tb_redteam_monitor_f1;
    integer n_pass = 0, n_fail = 0;
    task check(input cond, input [8*120-1:0] name);
    begin
        if (cond === 1'b1) begin n_pass = n_pass + 1; $display("PASS %0s", name); end
        else begin n_fail = n_fail + 1; $display("FAIL %0s", name); end
    end
    endtask

    reg clk=0, rst=1; always #5 clk=~clk;
    reg gv=0, gc=0, gt=0, mesh=1, unk=0, und=0, rev=0, ext=0, hzd=0, opc=0, pin=0, fclr=0, sclr=0, qok=0;
    reg [15:0] rlim=16'd1000, drift=0, dlim=16'd10000;
    wire av, frozen, allstop, zero, zeroized, mesh_in;
    wire [7:0] code; wire [1:0] sev; wire [15:0] status, coal;
    wire [31:0] cnt; wire [3:0] gcnt;
    integer nzero = 0;

    redteam_monitor #(.RATE_WINDOW_LOG2(8), .SENSORS_SYNCED(1)) dut(
        .clk(clk), .rst(rst), .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt),
        .mesh_ok(mesh), .unknown_opcode(unk), .undeclared_access(und), .rate_event(rev),
        .rate_limit(rlim), .drift_value(drift), .drift_limit(dlim), .ext_allstop(ext),
        .host_zeroize_done(hzd), .op_chip_ok(opc), .pin_ok(pin),
        .freeze_clear_req(fclr), .allstop_clear_req(sclr), .quorum_ok(qok),
        .alert_valid(av), .alert_code(code), .alert_sev(sev), .frozen(frozen),
        .all_stop(allstop), .zeroize(zero), .zeroized(zeroized),
        .alert_status(status), .alert_count(cnt), .glitch_count(gcnt),
        .coalesced(coal), .mesh_intact(mesh_in));

    always @(posedge clk) begin #1; if (zero) nzero = nzero + 1; end

    task tick(input integer n); begin repeat(n) @(negedge clk); end endtask
    task do_reset; begin
        @(negedge clk) rst=1; tick(3); @(negedge clk) rst=0; tick(2);
    end endtask
    task host_pulse; begin
        @(negedge clk) hzd=1; @(negedge clk) hzd=0; tick(2);
    end endtask
    task clear_stop; begin   // operator chip + PIN + quorum, sensors quiet
        @(negedge clk) begin opc=1; pin=1; qok=1; sclr=1; end
        tick(2);
        @(negedge clk) begin opc=0; pin=0; qok=0; sclr=0; end
        tick(2);
    end endtask

    initial begin
        // reset state
        do_reset;
        check(zeroized === 1'b0, "after reset: zeroized latch is 0");
        check(allstop === 1'b0 && frozen === 1'b0, "after reset: no all-stop, no freeze");

        // a completed host-commanded zeroize sets the latch, and nothing else
        host_pulse;
        check(zeroized === 1'b1, "host_zeroize_done pulse: zeroized latch sets");
        check(allstop === 1'b0, "host pulse: all_stop stays 0");
        check(frozen === 1'b0, "host pulse: frozen stays 0");
        check(nzero == 0, "host pulse: no zeroize output pulse emitted");
        tick(10);
        check(zeroized === 1'b1, "latch sticky: still 1 ten cycles later");

        // the ordinary all-stop clear clears a host-set latch too
        clear_stop;
        check(zeroized === 1'b0, "all-stop clear (op+PIN+quorum, quiet): host-set latch clears");
        check(allstop === 1'b0, "after clear: all_stop 0");

        // severe tamper path unchanged
        @(negedge clk) mesh=0; tick(4);
        check(allstop === 1'b1 && zeroized === 1'b1, "mesh break: all_stop + zeroized (severe path unchanged)");
        check(nzero == 1, "mesh break: exactly one zeroize pulse");
        @(negedge clk) mesh=1; tick(3);
        clear_stop;
        check(allstop === 1'b0 && zeroized === 1'b0, "mesh restored + clear: all_stop and latch clear");

        // a freeze-only alert does not set the latch
        @(negedge clk) unk=1; @(negedge clk) unk=0; tick(3);
        check(frozen === 1'b1 && zeroized === 1'b0, "unknown opcode: freeze only, latch stays 0");
        @(negedge clk) begin opc=1; pin=1; fclr=1; end
        tick(2);
        @(negedge clk) begin opc=0; pin=0; fclr=0; end
        tick(2);
        check(frozen === 1'b0, "freeze cleared by operator+PIN");

        // the latch can be set again after a clear
        host_pulse;
        check(zeroized === 1'b1, "host pulse after resume: latch sets again");
        clear_stop;
        check(zeroized === 1'b0, "final clear: latch 0");

        $display("RESULT tb_redteam_monitor_f1 pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
