module tb_q9;
    reg signed [63:0] sj;
    reg signed [63:0] si;
    wire signed [63:0] sc;
    wire svalid;
    reg signed [31:0] q0;
    reg signed [31:0] q1;
    reg signed [31:0] q2;
    reg signed [31:0] q3;
    reg signed [31:0] q4;
    reg signed [31:0] q5;
    reg signed [31:0] q6;
    reg signed [31:0] q7;
    reg signed [31:0] q8;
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
    wire valid;
    integer fd;
    integer out;
    integer code;
    integer scalar_checked;
    integer vector_checked;
    integer failures;
    reg signed [63:0] exp_c;
    reg signed [63:0] exp_valid;
    reg signed [63:0] v0;
    reg signed [63:0] v1;
    reg signed [63:0] v2;
    reg signed [63:0] v3;
    reg signed [63:0] v4;
    reg signed [63:0] v5;
    reg signed [63:0] v6;
    reg signed [63:0] v7;
    reg signed [63:0] v8;
    reg signed [63:0] exp_j;
    reg signed [63:0] e0;
    reg signed [63:0] e1;
    reg signed [63:0] e2;
    reg signed [63:0] e3;
    reg signed [63:0] e4;
    reg signed [63:0] e5;
    reg signed [63:0] e6;
    reg signed [63:0] e7;
    reg signed [63:0] e8;
    q9_c9_scalar u_scalar (.j9(sj), .i9(si), .c9_x9(sc), .valid(svalid));
    q9_parity_core dut (.q0(q0), .q1(q1), .q2(q2), .q3(q3), .q4(q4), .q5(q5), .q6(q6), .q7(q7), .q8(q8), .j9(j9), .c0_x9(c0), .c1_x9(c1), .c2_x9(c2), .c3_x9(c3), .c4_x9(c4), .c5_x9(c5), .c6_x9(c6), .c7_x9(c7), .c8_x9(c8), .valid(valid));
    initial begin
        scalar_checked = 0;
        vector_checked = 0;
        failures = 0;
        fd = $fopen("vectors/q9_scalar_vectors.txt", "r");
        if (fd == 0)
            failures = failures + 1;
        code = $fscanf(fd, "%d %d %d %d\n", sj, si, exp_c, exp_valid);
        while (code == 4) begin
            #1;
            scalar_checked = scalar_checked + 1;
            if (sc !== exp_c || svalid !== exp_valid[0])
                failures = failures + 1;
            code = $fscanf(fd, "%d %d %d %d\n", sj, si, exp_c, exp_valid);
        end
        $fclose(fd);
        fd = $fopen("vectors/q9_vector_vectors.txt", "r");
        if (fd == 0)
            failures = failures + 1;
        code = $fscanf(fd, "%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d\n", v0, v1, v2, v3, v4, v5, v6, v7, v8, exp_j, e0, e1, e2, e3, e4, e5, e6, e7, e8, exp_valid);
        while (code == 20) begin
            q0 = v0[31:0];
            q1 = v1[31:0];
            q2 = v2[31:0];
            q3 = v3[31:0];
            q4 = v4[31:0];
            q5 = v5[31:0];
            q6 = v6[31:0];
            q7 = v7[31:0];
            q8 = v8[31:0];
            #1;
            vector_checked = vector_checked + 1;
            if (j9 !== exp_j || c0 !== e0 || c1 !== e1 || c2 !== e2 || c3 !== e3 || c4 !== e4 || c5 !== e5 || c6 !== e6 || c7 !== e7 || c8 !== e8 || valid !== exp_valid[0])
                failures = failures + 1;
            code = $fscanf(fd, "%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d\n", v0, v1, v2, v3, v4, v5, v6, v7, v8, exp_j, e0, e1, e2, e3, e4, e5, e6, e7, e8, exp_valid);
        end
        $fclose(fd);
        out = $fopen("build/tb_q9.txt", "w");
        $fwrite(out, "scalar_checked=%0d vector_checked=%0d checked=%0d failures=%0d\n", scalar_checked, vector_checked, scalar_checked + vector_checked, failures);
        $fclose(out);
        if (failures == 0 && scalar_checked > 0 && vector_checked > 0)
            $finish_and_return(0);
        else
            $finish_and_return(1);
    end
endmodule
