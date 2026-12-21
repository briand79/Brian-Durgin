module tb_top;
    reg clk;
    reg rst_n_async;
    reg [8:0] act;
    reg [8:0] law_viol;
    reg effects_auth;
    reg sig_ok;
    reg congress_auth;
    reg test_ok;
    reg critical;
    reg all_stop_async;
    reg law7_hash_ok;
    reg law7_patch;
    reg law7_not_weaker;
    reg trip_req;
    reg clear_req;
    reg [10:0] votes;
    reg [10:0] votes_n;
    reg votes_par;
    reg signed [31:0] q0;
    reg signed [31:0] q1;
    reg signed [31:0] q2;
    reg signed [31:0] q3;
    reg signed [31:0] q4;
    reg signed [31:0] q5;
    reg signed [31:0] q6;
    reg signed [31:0] q7;
    reg signed [31:0] q8;
    wire allow;
    wire [3:0] deny_reason;
    wire [3:0] blocker_law;
    wire final_denied;
    wire quorum_ok;
    wire [3:0] vote_count;
    wire signed [63:0] j9;
    wire signed [63:0] c0;
    wire signed [63:0] c1;
    wire signed [63:0] c2;
    wire signed [63:0] c3;
    wire signed [63:0] c4;
    wire signed [63:0] c5;
    wire signed [63:0] c6;
    wire signed [63:0] c7;
    wire signed [63:0] c8;
    wire q9_valid;
    wire rst_n_sync;
    wire all_stop_sync;
    integer checked;
    integer failures;
    integer fd;
    plane_omega_top dut (.clk(clk), .rst_n_async(rst_n_async), .act(act), .law_viol(law_viol), .effects_auth(effects_auth), .sig_ok(sig_ok), .congress_auth(congress_auth), .test_ok(test_ok), .critical(critical), .all_stop_async(all_stop_async), .law7_hash_ok(law7_hash_ok), .law7_patch(law7_patch), .law7_not_weaker(law7_not_weaker), .trip_req(trip_req), .clear_req(clear_req), .votes(votes), .votes_n(votes_n), .votes_par(votes_par), .q0(q0), .q1(q1), .q2(q2), .q3(q3), .q4(q4), .q5(q5), .q6(q6), .q7(q7), .q8(q8), .allow(allow), .deny_reason(deny_reason), .blocker_law(blocker_law), .final_denied(final_denied), .quorum_ok(quorum_ok), .vote_count(vote_count), .j9(j9), .c0_x9(c0), .c1_x9(c1), .c2_x9(c2), .c3_x9(c3), .c4_x9(c4), .c5_x9(c5), .c6_x9(c6), .c7_x9(c7), .c8_x9(c8), .q9_valid(q9_valid), .rst_n_sync(rst_n_sync), .all_stop_sync(all_stop_sync));
    task tick;
        begin
            #5 clk = 1'b1;
            #5 clk = 1'b0;
            #1;
        end
    endtask
    initial begin
        clk = 1'b0;
        rst_n_async = 1'b0;
        act = 9'd8;
        law_viol = 9'd0;
        effects_auth = 1'b1;
        sig_ok = 1'b1;
        congress_auth = 1'b1;
        test_ok = 1'b1;
        critical = 1'b1;
        all_stop_async = 1'b0;
        law7_hash_ok = 1'b1;
        law7_patch = 1'b0;
        law7_not_weaker = 1'b0;
        trip_req = 1'b0;
        clear_req = 1'b0;
        votes = 11'b01011011011;
        votes_n = ~11'b01011011011;
        votes_par = ^11'b01011011011;
        q0 = 32'sd65536;
        q1 = 32'sd0;
        q2 = 32'sd0;
        q3 = 32'sd0;
        q4 = 32'sd0;
        q5 = 32'sd0;
        q6 = 32'sd0;
        q7 = 32'sd0;
        q8 = 32'sd0;
        checked = 0;
        failures = 0;
        #1;
        checked = checked + 1;
        if (rst_n_sync !== 1'b0 || quorum_ok !== 1'b1 || vote_count !== 4'd7)
            failures = failures + 1;
        rst_n_async = 1'b1;
        tick;
        tick;
        checked = checked + 1;
        if (rst_n_sync !== 1'b1 || all_stop_sync !== 1'b0 || allow !== 1'b1 || j9 !== 64'sd65536 || c0 !== -64'sd458752 || c1 !== 64'sd131072 || q9_valid !== 1'b1)
            failures = failures + 1;
        all_stop_async = 1'b1;
        tick;
        checked = checked + 1;
        if (all_stop_sync !== 1'b0)
            failures = failures + 1;
        tick;
        checked = checked + 1;
        if (all_stop_sync !== 1'b1 || allow !== 1'b0)
            failures = failures + 1;
        all_stop_async = 1'b0;
        tick;
        tick;
        checked = checked + 1;
        if (all_stop_sync !== 1'b0 || allow !== 1'b1)
            failures = failures + 1;
        votes = 11'd127;
        votes_n = ~11'd127;
        votes_par = ^11'd127;
        #1;
        checked = checked + 1;
        if (quorum_ok !== 1'b0 || allow !== 1'b0 || deny_reason !== 4'd6)
            failures = failures + 1;
        fd = $fopen("build/tb_top.txt", "w");
        $fwrite(fd, "checked=%0d failures=%0d\n", checked, failures);
        $fclose(fd);
        if (failures == 0)
            $finish_and_return(0);
        else
            $finish_and_return(1);
    end
endmodule
