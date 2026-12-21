module tb_eight_laws;
    reg clk;
    reg [8:0] act;
    reg [8:0] law_viol;
    reg effects_auth;
    reg sig_ok;
    reg congress_auth;
    reg quorum_ok;
    reg test_ok;
    reg critical;
    reg all_stop;
    reg law7_hash_ok;
    reg law7_patch;
    reg law7_not_weaker;
    reg trip_req;
    reg clear_req;
    wire allow;
    wire [3:0] deny_reason;
    wire [3:0] blocker_law;
    wire final_denied;
    wire clear_authorized;
    wire law7_ok;
    integer viol;
    integer ea;
    integer sg;
    integer h7;
    integer cr;
    integer qo;
    integer checked;
    integer accepted;
    integer failures;
    integer exp_blocker;
    integer exp_allow;
    integer law7_expected;
    integer latch_checked;
    integer latch_clears;
    integer q;
    integer te;
    integer co;
    integer tr;
    integer fd;
    eight_laws_gate_fixed dut (.clk(clk), .act(act), .law_viol(law_viol), .effects_auth(effects_auth), .sig_ok(sig_ok), .congress_auth(congress_auth), .quorum_ok(quorum_ok), .test_ok(test_ok), .critical(critical), .all_stop(all_stop), .law7_hash_ok(law7_hash_ok), .law7_patch(law7_patch), .law7_not_weaker(law7_not_weaker), .trip_req(trip_req), .clear_req(clear_req), .allow(allow), .deny_reason(deny_reason), .blocker_law(blocker_law), .final_denied(final_denied), .clear_authorized(clear_authorized), .law7_ok(law7_ok));
    task tick;
        begin
            #5 clk = 1'b1;
            #5 clk = 1'b0;
            #1;
        end
    endtask
    initial begin
        clk = 1'b0;
        act = 9'd8;
        law_viol = 9'd0;
        effects_auth = 1'b1;
        sig_ok = 1'b1;
        congress_auth = 1'b0;
        quorum_ok = 1'b1;
        test_ok = 1'b1;
        critical = 1'b1;
        all_stop = 1'b0;
        law7_hash_ok = 1'b1;
        law7_patch = 1'b0;
        law7_not_weaker = 1'b0;
        trip_req = 1'b0;
        clear_req = 1'b0;
        checked = 0;
        accepted = 0;
        failures = 0;
        latch_checked = 0;
        latch_clears = 0;
        #1;
        if (final_denied !== 1'b0)
            failures = failures + 1;
        for (viol = 0; viol < 512; viol = viol + 1) begin
            for (ea = 0; ea < 2; ea = ea + 1) begin
                for (sg = 0; sg < 2; sg = sg + 1) begin
                    for (h7 = 0; h7 < 2; h7 = h7 + 1) begin
                        for (cr = 0; cr < 2; cr = cr + 1) begin
                            for (qo = 0; qo < 2; qo = qo + 1) begin
                                law_viol = viol[8:0];
                                effects_auth = ea[0];
                                sig_ok = sg[0];
                                law7_hash_ok = h7[0];
                                critical = cr[0];
                                quorum_ok = qo[0];
                                congress_auth = 1'b0;
                                law7_patch = 1'b0;
                                law7_not_weaker = 1'b0;
                                test_ok = 1'b1;
                                all_stop = 1'b0;
                                act = 9'd8;
                                trip_req = 1'b0;
                                clear_req = 1'b0;
                                #1;
                                law7_expected = h7;
                                exp_blocker = 15;
                                if (ea == 1) begin
                                    if (law_viol[0]) exp_blocker = 0;
                                    else if (law_viol[1]) exp_blocker = 1;
                                    else if (law_viol[2] || sg == 0) exp_blocker = 2;
                                    else if (law_viol[4]) exp_blocker = 4;
                                    else if (law_viol[5]) exp_blocker = 5;
                                    else if (law_viol[6]) exp_blocker = 6;
                                    else if (law_viol[7] || law7_expected == 0) exp_blocker = 7;
                                    else if (law_viol[8]) exp_blocker = 8;
                                    else if (law_viol[3]) exp_blocker = 3;
                                end
                                exp_allow = (ea == 1) && (sg == 1) && (viol == 0) && (h7 == 1) && ((cr == 0) || (qo == 1));
                                checked = checked + 1;
                                if (allow)
                                    accepted = accepted + 1;
                                if (allow !== exp_allow[0] || blocker_law !== exp_blocker[3:0])
                                    failures = failures + 1;
                                if (exp_blocker == 3 && viol != 8)
                                    failures = failures + 1;
                            end
                        end
                    end
                end
            end
        end
        law_viol = 9'd0;
        effects_auth = 1'b1;
        sig_ok = 1'b1;
        law7_hash_ok = 1'b0;
        law7_patch = 1'b1;
        law7_not_weaker = 1'b1;
        congress_auth = 1'b1;
        quorum_ok = 1'b1;
        test_ok = 1'b1;
        critical = 1'b1;
        #1;
        checked = checked + 1;
        if (allow !== 1'b1 || law7_ok !== 1'b1)
            failures = failures + 1;
        for (q = 0; q < 2; q = q + 1) begin
            for (te = 0; te < 2; te = te + 1) begin
                for (co = 0; co < 2; co = co + 1) begin
                    law7_hash_ok = 1'b0;
                    law7_patch = 1'b1;
                    law7_not_weaker = 1'b1;
                    quorum_ok = q[0];
                    test_ok = te[0];
                    congress_auth = co[0];
                    critical = 1'b0;
                    #1;
                    checked = checked + 1;
                    if (law7_ok !== (q[0] && te[0] && co[0]))
                        failures = failures + 1;
                    if (allow !== (q[0] && te[0] && co[0]))
                        failures = failures + 1;
                end
            end
        end
        act = 9'd0;
        law7_hash_ok = 1'b1;
        critical = 1'b0;
        #1;
        checked = checked + 1;
        if (allow !== 1'b0 || deny_reason !== 4'd2)
            failures = failures + 1;
        act = 9'd256;
        #1;
        checked = checked + 1;
        if (allow !== 1'b0 || deny_reason !== 4'd2)
            failures = failures + 1;
        act = 9'd511;
        #1;
        checked = checked + 1;
        if (allow !== 1'b0 || deny_reason !== 4'd2)
            failures = failures + 1;
        act = 9'd8;
        all_stop = 1'b1;
        #1;
        checked = checked + 1;
        if (allow !== 1'b0 || deny_reason !== 4'd1)
            failures = failures + 1;
        all_stop = 1'b0;
        for (q = 0; q < 2; q = q + 1) begin
            for (te = 0; te < 2; te = te + 1) begin
                for (co = 0; co < 2; co = co + 1) begin
                    for (tr = 0; tr < 2; tr = tr + 1) begin
                        law_viol = 9'd0;
                        effects_auth = 1'b1;
                        sig_ok = 1'b1;
                        law7_hash_ok = 1'b1;
                        trip_req = 1'b1;
                        clear_req = 1'b0;
                        tick;
                        if (final_denied !== 1'b1)
                            failures = failures + 1;
                        trip_req = tr[0];
                        clear_req = 1'b1;
                        quorum_ok = q[0];
                        test_ok = te[0];
                        congress_auth = co[0];
                        tick;
                        latch_checked = latch_checked + 1;
                        if (q == 1 && te == 1 && co == 1 && tr == 0) begin
                            latch_clears = latch_clears + 1;
                            if (final_denied !== 1'b0)
                                failures = failures + 1;
                        end else begin
                            if (final_denied !== 1'b1)
                                failures = failures + 1;
                        end
                        trip_req = 1'b0;
                        clear_req = 1'b1;
                        quorum_ok = 1'b1;
                        test_ok = 1'b1;
                        congress_auth = 1'b1;
                        tick;
                        if (final_denied !== 1'b0)
                            failures = failures + 1;
                    end
                end
            end
        end
        law_viol = 9'b000000001;
        effects_auth = 1'b1;
        act = 9'd8;
        all_stop = 1'b0;
        trip_req = 1'b0;
        clear_req = 1'b0;
        #1;
        if (allow !== 1'b0 || blocker_law !== 4'd0)
            failures = failures + 1;
        tick;
        latch_checked = latch_checked + 1;
        if (final_denied !== 1'b1)
            failures = failures + 1;
        law_viol = 9'd0;
        clear_req = 1'b1;
        quorum_ok = 1'b1;
        test_ok = 1'b1;
        congress_auth = 1'b1;
        tick;
        if (final_denied !== 1'b0)
            failures = failures + 1;
        fd = $fopen("build/tb_eight_laws.txt", "w");
        $fwrite(fd, "checked=%0d accepted=%0d latch_checked=%0d latch_clears=%0d failures=%0d\n", checked, accepted, latch_checked, latch_clears, failures);
        $fclose(fd);
        if (failures == 0)
            $finish_and_return(0);
        else
            $finish_and_return(1);
    end
endmodule
