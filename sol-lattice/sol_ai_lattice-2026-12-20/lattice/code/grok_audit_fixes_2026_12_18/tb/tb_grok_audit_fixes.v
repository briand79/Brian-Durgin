`timescale 1ns/1ps
module tb_grok_audit_fixes;
reg clk=0,rst_n=0,effects_auth=1,sig_ok=1,congress_auth=0,critical=0,quorum_ok=1,test_ok=1,law5=0,hash_ok=1,patch=0,not_weaker=0,clear_req=0,all_stop=0;
reg [8:0] act=10,effects=0;
wire allow,latched; wire [3:0] deny,top;
eight_laws_gate_fixed g(.clk(clk),.rst_n(rst_n),.act(act),.effects(effects),.effects_auth(effects_auth),.sig_ok(sig_ok),.congress_auth(congress_auth),.critical(critical),.quorum_ok(quorum_ok),.test_ok(test_ok),.law5_adapt_viol(law5),.law7_hash_ok(hash_ok),.law7_patch_req(patch),.law7_not_weaker(not_weaker),.clear_final_req(clear_req),.all_stop(all_stop),.allow(allow),.deny_reason(deny),.top_viol_law(top),.final_latched(latched));
reg [10:0] votes; wire [3:0] cnt; wire qok;
quorum_anticapture q(.votes(votes),.vote_count(cnt),.quorum_ok(qok));
integer errors=0; integer v; integer pass;
always #5 clk=~clk;
task check; input cond; input [255:0] name; begin if(!cond) begin errors=errors+1; $display("FAIL %0s",name); end end endtask
initial begin
 #12 rst_n=1;
 effects=9'b000001000; #1 check(!allow && top==3,"law3 alone denied last");
 effects=9'b000001100; #1 check(!allow && top==2,"law2 before law3 priority");
 effects=0; effects_auth=0; #1 check(!allow,"unauth effects hold");
 effects_auth=1; #1 check(allow,"valid allow");
 effects=9'b000000001; @(posedge clk); #1 effects=0; check(latched && !allow,"law0 latched");
 rst_n=0; #20 rst_n=1; #1 check(latched && !allow,"reset does not clear final");
 clear_req=1; @(posedge clk); #1 clear_req=0; check(latched,"clear without congress held");
 congress_auth=1; clear_req=1; @(posedge clk); #1 clear_req=0; check(!latched && allow,"authorised clear works");
 law5=1; #1 check(!allow,"law5 gate"); law5=0;
 hash_ok=0; #1 check(!allow,"law7 hash gate");
 patch=1; not_weaker=1; #1 check(allow,"law7 authorised patch doable");
 pass=0; for(v=0;v<2048;v=v+1) begin votes=v[10:0]; #1 if(qok) pass=pass+1; end
 $display("QUORUM_PASS %0d / 2048",pass);
 check(pass>0 && pass<562,"anticapture nonvacuous doable");
 if(errors==0) $display("TB_PASS"); else $display("TB_FAIL %0d",errors);
 $finish;
end
endmodule
