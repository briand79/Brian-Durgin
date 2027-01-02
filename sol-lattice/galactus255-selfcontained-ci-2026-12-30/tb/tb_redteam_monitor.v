// Self-checking testbench: redteam_monitor (defensive alert, freeze, all-stop, zeroize, operator clear).
`timescale 1ns/1ps
module tb_redteam_monitor;
`include "check.vh"
    reg clk=0, rst=1; always #5 clk=~clk;
    reg gv=0, gc=0, gt=0, mesh=1, unk=0, und=0, rev=0, ext=0, opc=0, pin=0, fclr=0, sclr=0, qok=0, hzd=0;
    reg [15:0] rlim=16'd4, drift=0, dlim=16'd10000;
    wire av, frozen, allstop, zero, zeroized, mesh_in; wire [7:0] code; wire [1:0] sev; wire [15:0] status;
    wire [31:0] cnt; wire [3:0] gcnt;
    redteam_monitor #(.RATE_WINDOW_LOG2(8)) dut(.clk(clk),.rst(rst),.glitch_volt(gv),.glitch_clk(gc),.glitch_temp(gt),
        .mesh_ok(mesh),.unknown_opcode(unk),.undeclared_access(und),.rate_event(rev),.rate_limit(rlim),
        .drift_value(drift),.drift_limit(dlim),.ext_allstop(ext),.host_zeroize_done(hzd),.op_chip_ok(opc),.pin_ok(pin),
        .freeze_clear_req(fclr),.allstop_clear_req(sclr),.quorum_ok(qok),.alert_valid(av),.alert_code(code),
        .alert_sev(sev),.frozen(frozen),.all_stop(allstop),.zeroize(zero),.zeroized(zeroized),
        .alert_status(status),.alert_count(cnt),.glitch_count(gcnt),.mesh_intact(mesh_in));
    // alert log
    reg [7:0] log_code [0:63]; reg [1:0] log_sev [0:63]; integer nlog = 0, nzero = 0, li;
    always @(posedge clk) begin #1;
        if (av) begin log_code[nlog] = code; log_sev[nlog] = sev; nlog = nlog + 1; end
        if (zero) nzero = nzero + 1;
    end
    task tick(input integer n); begin repeat(n) @(negedge clk); end endtask
    task pulse_glitch(input integer which);
    begin
        @(negedge clk); if (which==1) gv=1; if (which==2) gc=1; if (which==3) gt=1;
        tick(2); gv=0; gc=0; gt=0; tick(6);
    end
    endtask
    // which: 1 unknown_opcode, 2 undeclared_access, 3 rate_event, 4 ext_allstop
    task pulse(input integer which);
    begin
        @(negedge clk); unk=(which==1); und=(which==2); rev=(which==3); ext=(which==4);
        @(negedge clk); unk=0; und=0; rev=0; ext=0; tick(4);
    end
    endtask
    function seen(input [7:0] c, input [1:0] s, input integer from);
        integer j; begin seen = 0; for (j=from;j<nlog;j=j+1) if (log_code[j]==c && log_sev[j]==s) seen = 1; end
    endfunction
    task op_clear_freeze(input o, input p);
    begin @(negedge clk); opc=o; pin=p; fclr=1; @(negedge clk); fclr=0; tick(3); opc=0; pin=0; end
    endtask
    task op_clear_stop(input o, input p, input q);
    begin @(negedge clk); opc=o; pin=p; qok=q; sclr=1; @(negedge clk); sclr=0; tick(3); opc=0; pin=0; qok=0; end
    endtask
    integer m;
    initial begin
        tick(3); rst=0; tick(10);
        check(nlog==0 && !frozen && !allstop, "quiet board: no alerts, not frozen");
        m=nlog; pulse_glitch(1);
        check(seen(1,1,m) && frozen && !allstop && nzero==0, "voltage glitch -> alert(0x01) + proposals frozen");
        m=nlog; op_clear_freeze(1,0);
        check(seen(11,1,m) && frozen, "freeze clear with operator chip but no PIN: refused, still frozen");
        m=nlog; op_clear_freeze(0,1);
        check(seen(11,1,m) && frozen, "freeze clear with PIN but no operator chip: refused");
        @(negedge clk) gv=1; tick(3);
        m=nlog; op_clear_freeze(1,1);
        check(seen(11,1,m) && frozen, "freeze clear while glitch sensor still active: refused");
        @(negedge clk) gv=0; tick(4);
        m=nlog; op_clear_freeze(1,1);
        check(seen(12,0,m) && !frozen, "operator chip + PIN-valid with quiet sensors: freeze cleared");
        // (the held glitch above counted as glitch #2)
        m=nlog; pulse_glitch(2);
        check(seen(2,1,m) && frozen, "clock glitch -> alert(0x02) + freeze");
        op_clear_freeze(1,1);
        m=nlog; pulse(1);
        check(seen(5,1,m) && frozen, "unknown opcode flag -> alert(0x05) + freeze");
        op_clear_freeze(1,1);
        m=nlog; pulse(2);
        check(seen(6,1,m) && frozen, "undeclared access flag -> alert(0x06) + freeze");
        op_clear_freeze(1,1);
        m=nlog; @(negedge clk) drift=16'd12000; tick(4);
        check(seen(8,1,m) && frozen, "diagnostic drift 12 kHz/h > 10 kHz/h -> alert(0x08) + freeze");
        op_clear_freeze(1,1);
        check(frozen, "freeze clear refused while drift still above pass line");
        @(negedge clk) drift=16'd500; tick(3); op_clear_freeze(1,1);
        check(!frozen, "drift back within limit: operator clear succeeds");
        // rate ceiling 4 events / 256-cycle window
        @(posedge dut.win == 8'hFF); tick(2);
        m=nlog; repeat(4) pulse(3);
        check(!seen(7,1,m) && !frozen, "4 events within rate ceiling: no alert");
        repeat(3) pulse(3);
        check(seen(7,1,m) && frozen, "rate ceiling exceeded -> alert(0x07) + freeze");
        li=0; for (m=0;m<nlog;m=m+1) if (log_code[m]==7) li=li+1;
        check(li==1, "rate alert raised once per window (no alert storm)");
        op_clear_freeze(1,1);
        check(gcnt==3 && !allstop, "glitch counter tracks repeated fault injection (3 glitches, not yet severe)");
        m=nlog; pulse_glitch(3);
        check(seen(3,1,m), "temperature glitch -> alert(0x03)");
        check(seen(9,3,m) && allstop && zeroized && nzero==1, "4th glitch: escalation (0x09) -> severe ALL-STOP + ZEROIZE");
        op_clear_freeze(1,1);
        check(allstop && frozen, "freeze clear cannot lift an all-stop");
        m=nlog; op_clear_stop(1,1,0);
        check(seen(11,1,m) && allstop, "all-stop clear with operator+PIN but no 7-of-11 quorum: refused");
        m=nlog; op_clear_stop(0,0,1);
        check(seen(11,1,m) && allstop, "all-stop clear with quorum but no operator+PIN: refused");
        m=nlog; op_clear_stop(1,1,1);
        check(seen(13,0,m) && !allstop && !frozen && gcnt==0, "operator+PIN+quorum: all-stop cleared, counters reset");
        // tamper mesh
        m=nlog; @(negedge clk) mesh=0; tick(5);
        check(seen(4,3,m) && allstop && zeroized && nzero==2 && !mesh_in, "tamper-mesh break -> severe ALL-STOP + ZEROIZE (0x04)");
        tick(20);
        check(nzero==2, "zeroize pulse fires exactly once per severe event");
        m=nlog; op_clear_stop(1,1,1);
        check(seen(11,1,m) && allstop, "all-stop clear refused while mesh still broken");
        @(negedge clk) mesh=1; tick(4); op_clear_stop(1,1,1);
        check(!allstop, "mesh restored + operator+PIN+quorum: cleared");
        // external authenticated all-stop broadcast
        m=nlog; pulse(4);
        check(seen(10,2,m) && allstop && nzero==2, "0xFF broadcast all-stop -> ALL-STOP (0x0A), no zeroize");
        op_clear_stop(1,1,1);
        // simultaneous events: none lost, most severe first
        m=nlog; @(negedge clk) mesh=0; @(negedge clk); @(negedge clk); @(negedge clk) begin unk=1; und=1; end // lands on the synchronised mesh-break cycle
        @(negedge clk) begin unk=0; und=0; end tick(6);
        check(nlog-m==3 && log_code[m]==4, "simultaneous tamper+opcode+undeclared: 3 alerts, tamper first");
        check(log_code[m+1]==5 && log_code[m+2]==6, "queued alerts follow in priority order (opcode, undeclared)");
        check((status & 16'h1FFE) == 16'h3FFE || status[4] && status[5] && status[6] && status[9] && status[13], "sticky alert status bits recorded");
        check(cnt == nlog, "alert counter == alerts emitted");
        $display("  alerts emitted: %0d, zeroize pulses: %0d", nlog, nzero);
        $display("RESULT tb_redteam_monitor pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
