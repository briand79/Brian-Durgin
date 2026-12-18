`timescale 1ns/1ps
module eight_laws_gate_fixed (
    input wire clk,
    input wire rst_n,
    input wire [8:0] act,
    input wire [8:0] effects,
    input wire effects_auth,
    input wire sig_ok,
    input wire congress_auth,
    input wire critical,
    input wire quorum_ok,
    input wire test_ok,
    input wire law5_adapt_viol,
    input wire law7_hash_ok,
    input wire law7_patch_req,
    input wire law7_not_weaker,
    input wire clear_final_req,
    input wire all_stop,
    output wire allow,
    output reg [3:0] deny_reason,
    output reg [3:0] top_viol_law,
    output wire final_latched
);
    localparam [3:0] D_NONE=0,D_STOP=1,D_SOL=2,D_INVALID=3,D_EFFECTS=4,D_LAW=5,D_SIG=6,D_LAW7=7,D_LAW8=8,D_QUORUM=9,D_FINAL=10,D_LAW5=11;
    reg [255:0] final_denied;
    initial final_denied = 256'd0;
    assign final_latched = (act>=1 && act<=255) ? final_denied[act[7:0]] : 1'b0;
    wire law7_ok = law7_hash_ok || (law7_patch_req && quorum_ok && test_ok && law7_not_weaker && congress_auth);
    integer i;
    always @* begin
        top_viol_law = 4'hF;
        for (i=8;i>=0;i=i-1) if (effects[i]) top_viol_law = i[3:0];
    end
    always @* begin
        if (all_stop) deny_reason = D_STOP;
        else if (act==0) deny_reason = D_SOL;
        else if (act>256) deny_reason = D_INVALID;
        else if (!effects_auth) deny_reason = D_EFFECTS;
        else if (final_latched) deny_reason = D_FINAL;
        else if (effects[0]) deny_reason = D_LAW;
        else if (effects[1]) deny_reason = D_LAW;
        else if (effects[2] || !sig_ok) deny_reason = D_SIG;
        else if (effects[4]) deny_reason = D_LAW;
        else if (effects[5] || law5_adapt_viol) deny_reason = D_LAW5;
        else if (effects[6]) deny_reason = D_LAW;
        else if (effects[7] || !law7_ok) deny_reason = D_LAW7;
        else if (effects[8]) deny_reason = D_LAW8;
        else if (effects[3]) deny_reason = D_LAW;
        else if (critical && !quorum_ok) deny_reason = D_QUORUM;
        else deny_reason = D_NONE;
    end
    assign allow = (deny_reason==D_NONE) && act>=1 && act<=255;
    always @(posedge clk) begin
        if (effects_auth && act>=1 && act<=255 && (effects[0] || effects[1]))
            final_denied[act[7:0]] <= 1'b1;
        else if (clear_final_req && quorum_ok && test_ok && congress_auth && act>=1 && act<=255)
            final_denied[act[7:0]] <= 1'b0;
    end
endmodule
