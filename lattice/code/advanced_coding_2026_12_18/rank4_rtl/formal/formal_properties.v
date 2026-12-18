module formal_properties (
    input wire clk,
    input wire [8:0] act,
    input wire [8:0] law_viol,
    input wire effects_auth,
    input wire sig_ok,
    input wire congress_auth,
    input wire test_ok,
    input wire critical,
    input wire all_stop,
    input wire law7_hash_ok,
    input wire law7_patch,
    input wire law7_not_weaker,
    input wire trip_req,
    input wire clear_req,
    input wire [10:0] votes,
    input wire [10:0] votes_n,
    input wire votes_par,
    input wire signed [31:0] q0,
    input wire signed [31:0] q1,
    input wire signed [31:0] q2,
    input wire signed [31:0] q3,
    input wire signed [31:0] q4,
    input wire signed [31:0] q5,
    input wire signed [31:0] q6,
    input wire signed [31:0] q7,
    input wire signed [31:0] q8
);
    wire allow;
    wire [3:0] deny_reason;
    wire [3:0] blocker_law;
    wire final_denied;
    wire clear_authorized;
    wire law7_ok;
    wire quorum_ok;
    wire [3:0] vote_count;
    wire [1:0] bloc0_count;
    wire [1:0] bloc1_count;
    wire [1:0] bloc2_count;
    wire [1:0] bloc3_count;
    wire [2:0] bloc_span;
    wire encoding_ok;
    wire cap_ok;
    wire signed [63:0] j9;
    wire signed [63:0] c0_x9;
    wire signed [63:0] c1_x9;
    wire signed [63:0] c2_x9;
    wire signed [63:0] c3_x9;
    wire signed [63:0] c4_x9;
    wire signed [63:0] c5_x9;
    wire signed [63:0] c6_x9;
    wire signed [63:0] c7_x9;
    wire signed [63:0] c8_x9;
    wire q9_valid;
    reg prev_final_denied;
    reg prev_clear_authorized;
    reg prev_trip;
    reg seen_cycle;
    initial prev_final_denied = 1'b0;
    initial prev_clear_authorized = 1'b0;
    initial prev_trip = 1'b0;
    initial seen_cycle = 1'b0;
    quorum_anti_capture u_quorum (.votes(votes), .votes_n(votes_n), .votes_par(votes_par), .vote_count(vote_count), .bloc0_count(bloc0_count), .bloc1_count(bloc1_count), .bloc2_count(bloc2_count), .bloc3_count(bloc3_count), .bloc_span(bloc_span), .encoding_ok(encoding_ok), .cap_ok(cap_ok), .quorum_ok(quorum_ok));
    eight_laws_gate_fixed u_gate (.clk(clk), .act(act), .law_viol(law_viol), .effects_auth(effects_auth), .sig_ok(sig_ok), .congress_auth(congress_auth), .quorum_ok(quorum_ok), .test_ok(test_ok), .critical(critical), .all_stop(all_stop), .law7_hash_ok(law7_hash_ok), .law7_patch(law7_patch), .law7_not_weaker(law7_not_weaker), .trip_req(trip_req), .clear_req(clear_req), .allow(allow), .deny_reason(deny_reason), .blocker_law(blocker_law), .final_denied(final_denied), .clear_authorized(clear_authorized), .law7_ok(law7_ok));
    q9_parity_core u_q9 (.q0(q0), .q1(q1), .q2(q2), .q3(q3), .q4(q4), .q5(q5), .q6(q6), .q7(q7), .q8(q8), .j9(j9), .c0_x9(c0_x9), .c1_x9(c1_x9), .c2_x9(c2_x9), .c3_x9(c3_x9), .c4_x9(c4_x9), .c5_x9(c5_x9), .c6_x9(c6_x9), .c7_x9(c7_x9), .c8_x9(c8_x9), .valid(q9_valid));
    always @(posedge clk) begin
        if (allow) begin
            assert (effects_auth);
            assert (sig_ok);
            assert (!all_stop);
            assert (!final_denied);
            assert (law_viol == 9'd0);
            assert (act >= 9'd1 && act <= 9'd255);
            assert (law7_ok);
            assert (!critical || quorum_ok);
            assert (deny_reason == 4'd0);
        end
        if (!effects_auth)
            assert (!allow);
        if (final_denied)
            assert (!allow);
        if (all_stop)
            assert (!allow);
        if (act == 9'd0 || act > 9'd255)
            assert (!allow);
        if (quorum_ok) begin
            assert (encoding_ok);
            assert (cap_ok);
            assert (vote_count >= 4'd7);
            assert (bloc_span >= 3'd3);
            assert (bloc0_count <= 2'd2);
            assert (bloc1_count <= 2'd2);
            assert (bloc2_count <= 2'd2);
            assert (bloc3_count <= 2'd2);
        end
        if (blocker_law == 4'd3) begin
            assert (law_viol[3]);
            assert (!law_viol[0] && !law_viol[1] && !law_viol[2] && !law_viol[4] && !law_viol[5] && !law_viol[6] && !law_viol[7] && !law_viol[8]);
            assert (sig_ok);
            assert (law7_ok);
        end
        if (blocker_law == 4'd0)
            assert (law_viol[0]);
        if (blocker_law == 4'd5)
            assert (law_viol[5] && !law_viol[0] && !law_viol[1] && !law_viol[2] && sig_ok && !law_viol[4]);
        if (blocker_law == 4'd7)
            assert ((law_viol[7] || !law7_ok) && !law_viol[0] && !law_viol[1] && !law_viol[2] && sig_ok && !law_viol[4] && !law_viol[5] && !law_viol[6]);
        if (q9_valid) begin
            assert (c0_x9 == ((j9 <<< 1) - ({{32{q0[31]}}, q0} * 64'sd9)));
            assert (c4_x9 == ((j9 <<< 1) - ({{32{q4[31]}}, q4} * 64'sd9)));
            assert (c8_x9 == ((j9 <<< 1) - ({{32{q8[31]}}, q8} * 64'sd9)));
        end else begin
            assert (j9 == 64'sd0);
            assert (c0_x9 == 64'sd0);
        end
        if (seen_cycle && prev_final_denied && !final_denied)
            assert (prev_clear_authorized && !prev_trip);
        if (seen_cycle && prev_trip)
            assert (final_denied);
        prev_final_denied <= final_denied;
        prev_clear_authorized <= clear_authorized;
        prev_trip <= trip_req || (effects_auth && act >= 9'd1 && act <= 9'd255 && !all_stop && !final_denied && law_viol[0]);
        seen_cycle <= 1'b1;
    end
endmodule
