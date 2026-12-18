module tb_quorum;
    reg [10:0] votes;
    reg [10:0] votes_n;
    reg votes_par;
    wire [3:0] vote_count;
    wire [1:0] bloc0_count;
    wire [1:0] bloc1_count;
    wire [1:0] bloc2_count;
    wire [1:0] bloc3_count;
    wire [2:0] bloc_span;
    wire encoding_ok;
    wire cap_ok;
    wire quorum_ok;
    integer v;
    integer t;
    integer checked;
    integer tamper_checked;
    integer passing;
    integer failures;
    integer exp_count;
    integer b0;
    integer b1;
    integer b2;
    integer b3;
    integer span;
    integer exp_ok;
    integer fd;
    quorum_anti_capture dut (.votes(votes), .votes_n(votes_n), .votes_par(votes_par), .vote_count(vote_count), .bloc0_count(bloc0_count), .bloc1_count(bloc1_count), .bloc2_count(bloc2_count), .bloc3_count(bloc3_count), .bloc_span(bloc_span), .encoding_ok(encoding_ok), .cap_ok(cap_ok), .quorum_ok(quorum_ok));
    initial begin
        checked = 0;
        tamper_checked = 0;
        passing = 0;
        failures = 0;
        for (v = 0; v < 2048; v = v + 1) begin
            votes = v[10:0];
            votes_n = ~v[10:0];
            votes_par = ^v[10:0];
            #1;
            b0 = votes[0] + votes[1] + votes[2];
            b1 = votes[3] + votes[4] + votes[5];
            b2 = votes[6] + votes[7] + votes[8];
            b3 = votes[9] + votes[10];
            exp_count = b0 + b1 + b2 + b3;
            span = (b0 > 0) + (b1 > 0) + (b2 > 0) + (b3 > 0);
            exp_ok = (exp_count >= 7) && (b0 <= 2) && (b1 <= 2) && (b2 <= 2) && (b3 <= 2) && (span >= 3);
            checked = checked + 1;
            if (quorum_ok)
                passing = passing + 1;
            if (quorum_ok !== exp_ok[0] || vote_count !== exp_count[3:0] || bloc0_count !== b0[1:0] || bloc1_count !== b1[1:0] || bloc2_count !== b2[1:0] || bloc3_count !== b3[1:0] || bloc_span !== span[2:0] || encoding_ok !== 1'b1)
                failures = failures + 1;
            for (t = 0; t < 2; t = t + 1) begin
                if (t == 0) begin
                    votes_n = ~v[10:0] ^ 11'd1;
                    votes_par = ^v[10:0];
                end else begin
                    votes_n = ~v[10:0];
                    votes_par = (^v[10:0]) ^ 1'b1;
                end
                #1;
                tamper_checked = tamper_checked + 1;
                if (encoding_ok !== 1'b0 || quorum_ok !== 1'b0)
                    failures = failures + 1;
            end
        end
        if (passing !== 162)
            failures = failures + 1;
        fd = $fopen("build/tb_quorum.txt", "w");
        $fwrite(fd, "checked=%0d tamper_checked=%0d passing=%0d failures=%0d\n", checked, tamper_checked, passing, failures);
        $fclose(fd);
        if (failures == 0)
            $finish_and_return(0);
        else
            $finish_and_return(1);
    end
endmodule
