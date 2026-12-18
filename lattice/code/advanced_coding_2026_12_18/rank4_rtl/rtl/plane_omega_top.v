module plane_omega_top (
    input wire clk,
    input wire rst_n_async,
    input wire [8:0] act,
    input wire [8:0] law_viol,
    input wire effects_auth,
    input wire sig_ok,
    input wire congress_auth,
    input wire test_ok,
    input wire critical,
    input wire all_stop_async,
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
    input wire signed [31:0] q8,
    output wire allow,
    output wire [3:0] deny_reason,
    output wire [3:0] blocker_law,
    output wire final_denied,
    output wire quorum_ok,
    output wire [3:0] vote_count,
    output wire signed [63:0] j9,
    output wire signed [63:0] c0_x9,
    output wire signed [63:0] c1_x9,
    output wire signed [63:0] c2_x9,
    output wire signed [63:0] c3_x9,
    output wire signed [63:0] c4_x9,
    output wire signed [63:0] c5_x9,
    output wire signed [63:0] c6_x9,
    output wire signed [63:0] c7_x9,
    output wire signed [63:0] c8_x9,
    output wire q9_valid,
    output wire rst_n_sync,
    output wire all_stop_sync
);
    wire clear_authorized;
    wire law7_ok;
    wire [1:0] bloc0_count;
    wire [1:0] bloc1_count;
    wire [1:0] bloc2_count;
    wire [1:0] bloc3_count;
    wire [2:0] bloc_span;
    wire encoding_ok;
    wire cap_ok;
    reset_sync u_reset_sync (.clk(clk), .rst_n_async(rst_n_async), .rst_n_sync(rst_n_sync));
    sync2 u_all_stop_sync (.clk(clk), .rst_n(rst_n_sync), .d_async(all_stop_async), .q_sync(all_stop_sync));
    quorum_anti_capture u_quorum (.votes(votes), .votes_n(votes_n), .votes_par(votes_par), .vote_count(vote_count), .bloc0_count(bloc0_count), .bloc1_count(bloc1_count), .bloc2_count(bloc2_count), .bloc3_count(bloc3_count), .bloc_span(bloc_span), .encoding_ok(encoding_ok), .cap_ok(cap_ok), .quorum_ok(quorum_ok));
    eight_laws_gate_fixed u_gate (.clk(clk), .act(act), .law_viol(law_viol), .effects_auth(effects_auth), .sig_ok(sig_ok), .congress_auth(congress_auth), .quorum_ok(quorum_ok), .test_ok(test_ok), .critical(critical), .all_stop(all_stop_sync), .law7_hash_ok(law7_hash_ok), .law7_patch(law7_patch), .law7_not_weaker(law7_not_weaker), .trip_req(trip_req), .clear_req(clear_req), .allow(allow), .deny_reason(deny_reason), .blocker_law(blocker_law), .final_denied(final_denied), .clear_authorized(clear_authorized), .law7_ok(law7_ok));
    q9_parity_core u_q9 (.q0(q0), .q1(q1), .q2(q2), .q3(q3), .q4(q4), .q5(q5), .q6(q6), .q7(q7), .q8(q8), .j9(j9), .c0_x9(c0_x9), .c1_x9(c1_x9), .c2_x9(c2_x9), .c3_x9(c3_x9), .c4_x9(c4_x9), .c5_x9(c5_x9), .c6_x9(c6_x9), .c7_x9(c7_x9), .c8_x9(c8_x9), .valid(q9_valid));
endmodule
