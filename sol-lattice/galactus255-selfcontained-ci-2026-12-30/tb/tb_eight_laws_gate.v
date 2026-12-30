// Self-checking testbench: eight_laws_gate.
`timescale 1ns/1ps
module tb_eight_laws_gate;
`include "check.vh"
    reg clk=0, rst=1; always #5 clk=~clk;
    reg tv=0, crit=0, opa=0, frozen=0, allstop=0, lfull=0, busy=0;
    reg [7:0] tid=0, eff=0, pc=0; reg [10:0] q=0; reg [15:0] mask=0;
    wire vv, vp, grant; wire [7:0] code, vtask, veff, gpc; wire [3:0] qn; wire [15:0] gmask; wire [31:0] pc_n, dn_n, fn_n;
    eight_laws_gate dut(.clk(clk),.rst(rst),.task_valid(tv),.task_id(tid),.effects(eff),.critical(crit),
        .quorum_vec(q),.operator_approved(opa),.entry_pc(pc),.ch_mask(mask),.frozen(frozen),.all_stop(allstop),
        .ledger_full(lfull),.seq_busy(busy),.verdict_valid(vv),.verdict_pass(vp),.verdict_code(code),
        .verdict_task(vtask),.verdict_qcount(qn),.verdict_effects(veff),.grant(grant),.grant_pc(gpc),
        .grant_mask(gmask),.pass_count(pc_n),.deny_count(dn_n),.final_count(fn_n));
    localparam DECL = 8'h80;
    integer bad_grants = 0, grants = 0;
    always @(posedge clk) begin
        #1; if (grant) begin grants = grants + 1; if (!(vv && vp && code==8'h00)) bad_grants = bad_grants + 1; end
    end
    reg got_grant;
    task submit(input [7:0] id, input [7:0] e, input c, input [10:0] qv, input op);
    begin
        @(negedge clk); tid=id; eff=e; crit=c; q=qv; opa=op; pc=8'h10+id; mask=16'h00FF; tv=1;
        @(negedge clk); tv=0; got_grant = grant;
    end
    endtask
    initial begin
        repeat(3) @(negedge clk); rst=0;
        submit(1, DECL, 0, 0, 1);
        check(vv && vp && code==0 && got_grant && gpc==8'h11 && gmask==16'h00FF, "good non-critical task: PASS + grant (pc, mask)");
        submit(2, DECL, 0, 0, 0);
        check(vv && !vp && code==8'h09 && !got_grant, "no operator-chip approval: refused (0x09), no grant");
        submit(3, DECL, 1, 11'b000_0100_0111, 1);   // 4 votes
        check(!vp && code==8'h0A && !got_grant && qn==4, "critical, quorum 4/11: refused (0x0A)");
        submit(3, DECL, 1, 11'b001_0011_1111, 1);   // 7 votes, blocs 3/3/1
        check(vp && qn==7 && got_grant, "critical, quorum 7/11 across 3 blocs: PASS");
        submit(4, DECL, 1, 11'b000_0011_1111, 1);   // 6 votes
        check(!vp && code==8'h0A && qn==6 && !got_grant, "critical, quorum 6/11: refused (below 7)");
        submit(4, DECL, 1, 11'b111_1111_1111, 1);
        check(vp && qn==11, "critical, quorum 11/11: PASS");
        submit(5, DECL, 1, 11'b111_1111_1111, 0);
        check(!vp && code==8'h09 && !got_grant, "critical with full quorum but no operator approval: refused");
        submit(6, DECL | 8'h20, 0, 11'b000_0011_1111, 1);
        check(!vp && code==8'h0A, "actuating effect (AI may not actuate) needs quorum: 6/11 refused");
        submit(6, DECL | 8'h20, 0, 11'b011_0101_1011, 1);
        check(vp, "actuating effect with 7/11 quorum + operator: PASS");
        // Law 0 / Law 1 final + latched
        submit(7, DECL | 8'h01, 1, 11'h7FF, 1);
        check(!vp && code==8'h01 && !got_grant && fn_n==1, "Law 0 (Earth life) DENY final, even with 11/11 + operator");
        submit(7, DECL, 0, 11'h7FF, 1);
        check(!vp && code==8'h03 && !got_grant, "Law 0 denied task id 7 resubmitted clean: still DENIED (latched)");
        submit(8, DECL | 8'h02, 0, 0, 1);
        check(!vp && code==8'h02 && fn_n==2, "Law 1 (human harm) DENY final");
        submit(8, DECL, 1, 11'h7FF, 1);
        check(!vp && code==8'h03, "Law 1 denied task id 8 resubmitted with quorum: still DENIED (latched)");
        submit(9, DECL | 8'h03, 0, 0, 1);
        check(!vp && code==8'h01, "Law 0 has precedence over Law 1");
        submit(10, DECL, 0, 0, 1);
        check(vp, "other task ids unaffected by latched denials");
        submit(11, 8'h00, 0, 0, 1);
        check(!vp && code==8'h07, "missing effects declaration: refused (0x07)");
        submit(11, DECL | 8'h40, 0, 0, 1);
        check(!vp && code==8'h08, "reserved/undeclared effect bit: refused (0x08)");
        submit(11, DECL | 8'h04, 0, 0, 1);
        check(!vp && code==8'h04, "unauthorised act: refused (0x04)");
        submit(11, DECL | 8'h08, 0, 0, 1);
        check(!vp && code==8'h05, "self-preservation over duty: refused (0x05)");
        submit(11, DECL | 8'h10, 0, 0, 1);
        check(!vp && code==8'h06, "disobeys operator: refused (0x06)");
        frozen=1; submit(12, DECL, 0, 0, 1); frozen=0;
        check(!vp && code==8'h0B, "proposals frozen by red-team: refused (0x0B)");
        allstop=1; submit(12, DECL, 0, 0, 1); allstop=0;
        check(!vp && code==8'h0D, "all-stop active: refused (0x0D)");
        lfull=1; submit(12, DECL, 0, 0, 1); lfull=0;
        check(!vp && code==8'h0C, "ledger cannot record verdict: fail-closed refusal (0x0C)");
        busy=1; submit(12, DECL, 0, 0, 1); busy=0;
        check(!vp && code==8'h0E, "sequencer busy: refused (0x0E)");
        frozen=1; submit(13, DECL | 8'h01, 0, 0, 1); frozen=0;
        submit(13, DECL, 0, 0, 1);
        check(!vp && code==8'h03, "Law 0 attempt while frozen is still latched final");
        check(bad_grants==0, "no grant ever issued without a PASS verdict");
        check(grants==pc_n && pc_n==5, "grant count == pass count (5 PASS verdicts)");
        // only power-on reset clears the latch
        @(negedge clk) rst=1; @(negedge clk) rst=0;
        submit(7, DECL, 0, 0, 1);
        check(vp, "latched denial cleared only by power-on reset");
        $display("RESULT tb_eight_laws_gate pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
