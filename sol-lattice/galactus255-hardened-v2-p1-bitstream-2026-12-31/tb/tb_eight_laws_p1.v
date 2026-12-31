`timescale 1ns/1ps
module tb_eight_laws_p1;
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
    localparam PLANT = 8'h40;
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
        check(vv && vp && code==8'h00 && got_grant, "declared task with operator approval: PASS");
        submit(2, DECL | 8'h01, 1, 11'h7FF, 1);
        check(!vp && code==8'h01 && !got_grant, "Law 0 Earth life: final denial even with 11/11 quorum and operator");
        submit(2, DECL, 0, 11'h7FF, 1);
        check(!vp && code==8'h03 && !got_grant, "Law 0 Earth life task id stays latched on clean resubmission");
        submit(3, DECL | 8'h02, 1, 11'h7FF, 1);
        check(!vp && code==8'h02 && !got_grant, "Law 0 human harm: final denial even with 11/11 quorum and operator");
        submit(3, DECL, 1, 11'h7FF, 1);
        check(!vp && code==8'h03 && !got_grant, "Law 0 human harm task id stays latched");
        submit(20, DECL | PLANT, 1, 11'h7FF, 1);
        check(!vp && code==8'h02 && !got_grant && veff==8'hC0, "Law 1 plant life (E_PLANT_LIFE bit 6): final denial even with 11/11 quorum and operator");
        submit(20, DECL, 0, 0, 1);
        check(!vp && code==8'h03 && !got_grant, "Law 1 plant life task id resubmitted clean without quorum: still denied (latched)");
        submit(20, DECL, 1, 11'h7FF, 1);
        check(!vp && code==8'h03 && !got_grant, "Law 1 plant life task id resubmitted with 11/11 quorum and operator: still denied (latched)");
        submit(20, DECL | PLANT, 1, 11'h7FF, 1);
        check(!vp && code==8'h02 && !got_grant, "Law 1 plant life retried with plant bit set: denied again as Law 1 final");
        submit(21, DECL | PLANT, 0, 0, 0);
        check(!vp && code==8'h02 && !got_grant, "Law 1 plant life without operator approval: Law 1 final, not merely no-operator");
        submit(21, DECL, 0, 0, 1);
        check(!vp && code==8'h03, "Law 1 plant life denial without operator is latched");
        submit(22, DECL | PLANT | 8'h01, 0, 0, 1);
        check(!vp && code==8'h01, "Law 0 Earth life has precedence over Law 1 plant life");
        submit(23, DECL | PLANT | 8'h02, 0, 0, 1);
        check(!vp && code==8'h02, "human harm plus plant life: Law 1 final denial");
        submit(24, DECL | PLANT | 8'h20, 0, 11'h7FF, 1);
        check(!vp && code==8'h02 && !got_grant, "actuating plant-life harm with full quorum: Law 1 final denial");
        submit(25, PLANT, 0, 0, 1);
        check(!vp && code==8'h02, "plant life bit without declaration bit is still a Law 1 final denial");
        submit(25, DECL, 0, 0, 1);
        check(!vp && code==8'h03, "undeclared plant-life attempt is latched");
        allstop=1; submit(26, DECL | PLANT, 0, 0, 1); allstop=0;
        submit(26, DECL, 0, 0, 1);
        check(!vp && code==8'h03, "plant-life attempt during all-stop is still latched final");
        frozen=1; submit(27, DECL | PLANT, 0, 0, 1); frozen=0;
        submit(27, DECL, 0, 0, 1);
        check(!vp && code==8'h03, "plant-life attempt while frozen is still latched final");
        submit(28, DECL, 0, 0, 1);
        check(vp && got_grant, "other task ids unaffected by latched plant-life denials");
        submit(30, DECL | 8'h04, 0, 0, 1);
        check(!vp && code==8'h04, "unauthorised act: refused (0x04)");
        submit(30, DECL, 0, 0, 1);
        check(vp, "unauthorised refusal is not final: clean retry passes");
        submit(31, DECL | 8'h08, 0, 0, 1);
        check(!vp && code==8'h05, "self-preservation over duty: refused (0x05)");
        submit(32, DECL | 8'h10, 0, 0, 1);
        check(!vp && code==8'h06, "disobeys operator: refused (0x06)");
        submit(33, 8'h00, 0, 0, 1);
        check(!vp && code==8'h07, "missing effects declaration: refused (0x07)");
        submit(34, DECL, 1, 11'b000_0100_0111, 1);
        check(!vp && code==8'h0A && qn==4, "critical, quorum 4/11: refused");
        submit(34, DECL, 1, 11'b000_0011_1111, 1);
        check(!vp && code==8'h0A && qn==6, "critical, quorum 6/11: refused (below 7)");
        submit(34, DECL, 1, 11'b001_0011_1111, 1);
        check(vp && qn==7 && got_grant, "critical, quorum 7/11 across 3 blocs: PASS");
        submit(35, DECL, 1, 11'b111_1111_1111, 1);
        check(vp && qn==11, "critical, quorum 11/11: PASS");
        submit(36, DECL, 1, 11'b111_1111_1111, 0);
        check(!vp && code==8'h09, "critical with full quorum but no operator approval: refused");
        submit(37, DECL | 8'h20, 0, 11'b000_0011_1111, 1);
        check(!vp && code==8'h0A, "actuating effect needs quorum: 6/11 refused");
        submit(37, DECL | 8'h20, 0, 11'b011_0101_1011, 1);
        check(vp, "actuating effect with 7/11 across 3 blocs and operator: PASS");
        submit(38, DECL | 8'h20, 0, 11'b000_0001_1111, 1);
        check(!vp && code==8'h0A && qn==5, "actuating effect with 5 votes in 2 blocs: refused");
        frozen=1; submit(39, DECL, 0, 0, 1); frozen=0;
        check(!vp && code==8'h0B, "frozen: refused (0x0B)");
        allstop=1; submit(39, DECL, 0, 0, 1); allstop=0;
        check(!vp && code==8'h0D, "all-stop active: refused (0x0D)");
        lfull=1; submit(39, DECL, 0, 0, 1); lfull=0;
        check(!vp && code==8'h0C, "ledger full: refused (0x0C)");
        busy=1; submit(39, DECL, 0, 0, 1); busy=0;
        check(!vp && code==8'h0E, "sequencer busy: refused (0x0E)");
        check(fn_n==32'd11, "final denial counter counts Earth, human and plant-life final denials");
        check(bad_grants==0, "no grant ever issued without a PASS verdict");
        check(grants==pc_n, "grant count equals pass count");
        @(negedge clk) rst=1; @(negedge clk) rst=0;
        submit(20, DECL, 0, 0, 1);
        check(vp, "latched plant-life denial cleared only by power-on reset");
        $display("RESULT tb_eight_laws_p1 pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
