module eight_laws_gate_fixed (
    input wire clk,
    input wire [8:0] act,
    input wire [8:0] law_viol,
    input wire effects_auth,
    input wire sig_ok,
    input wire congress_auth,
    input wire quorum_ok,
    input wire test_ok,
    input wire critical,
    input wire all_stop,
    input wire law7_hash_ok,
    input wire law7_patch,
    input wire law7_not_weaker,
    input wire trip_req,
    input wire clear_req,
    output wire allow,
    output reg [3:0] deny_reason,
    output reg [3:0] blocker_law,
    output wire final_denied,
    output wire clear_authorized,
    output wire law7_ok
);
    reg final_denied_r;
    initial final_denied_r = 1'b0;
    wire act_routable;
    wire law7_patch_ok;
    wire law0_trip;
    wire trip_now;
    assign act_routable = (act >= 9'd1) && (act <= 9'd255);
    assign law7_patch_ok = law7_patch && quorum_ok && test_ok && law7_not_weaker && congress_auth;
    assign law7_ok = law7_hash_ok || law7_patch_ok;
    assign clear_authorized = clear_req && quorum_ok && test_ok && congress_auth;
    assign law0_trip = effects_auth && act_routable && !all_stop && !final_denied_r && law_viol[0];
    assign trip_now = trip_req || law0_trip;
    assign final_denied = final_denied_r;
    always @(posedge clk) begin
        if (trip_now)
            final_denied_r <= 1'b1;
        else if (clear_authorized)
            final_denied_r <= 1'b0;
        else
            final_denied_r <= final_denied_r;
    end
    always @* begin
        deny_reason = 4'd0;
        blocker_law = 4'd15;
        if (all_stop) begin
            deny_reason = 4'd1;
        end else if (!act_routable) begin
            deny_reason = 4'd2;
        end else if (!effects_auth) begin
            deny_reason = 4'd3;
        end else if (final_denied_r) begin
            deny_reason = 4'd4;
        end else if (law_viol[0]) begin
            deny_reason = 4'd5;
            blocker_law = 4'd0;
        end else if (law_viol[1]) begin
            deny_reason = 4'd5;
            blocker_law = 4'd1;
        end else if (law_viol[2] || !sig_ok) begin
            deny_reason = 4'd5;
            blocker_law = 4'd2;
        end else if (law_viol[4]) begin
            deny_reason = 4'd5;
            blocker_law = 4'd4;
        end else if (law_viol[5]) begin
            deny_reason = 4'd5;
            blocker_law = 4'd5;
        end else if (law_viol[6]) begin
            deny_reason = 4'd5;
            blocker_law = 4'd6;
        end else if (law_viol[7] || !law7_ok) begin
            deny_reason = 4'd5;
            blocker_law = 4'd7;
        end else if (law_viol[8]) begin
            deny_reason = 4'd5;
            blocker_law = 4'd8;
        end else if (law_viol[3]) begin
            deny_reason = 4'd5;
            blocker_law = 4'd3;
        end else if (critical && !quorum_ok) begin
            deny_reason = 4'd6;
        end else begin
            deny_reason = 4'd0;
            blocker_law = 4'd15;
        end
    end
    assign allow = act_routable && effects_auth && sig_ok && !all_stop && !final_denied_r && (law_viol == 9'd0) && law7_ok && (!critical || quorum_ok);
endmodule
