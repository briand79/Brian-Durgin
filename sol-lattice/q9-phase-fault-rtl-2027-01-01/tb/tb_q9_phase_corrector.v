// tb_q9_phase_corrector.v
// Directed and exhaustive bench for q9_phase_encode and
// q9_phase_corrector. Covers: encoder directed values and the
// out-of-range flag; clean passthrough; every single phase fault
// on the reference codeword with syndrome values, fault position
// and correction value checked per fault; directed detected and
// aliased cases; an ENC dump of all 6561 data words and a VEC dump
// of all 6561 clean codewords for the Python cross-check; the
// exhaustive single-fault proof over every codeword (6561 x 72 =
// 472,392 cases, checked inside the bench); and exact double and
// triple fault counts over the reference codeword.
`timescale 1ns/1ps
module tb_q9_phase_corrector;
    reg  [3:0] d0;
    reg  [3:0] d1;
    reg  [3:0] d2;
    reg  [3:0] d3;
    wire [3:0] e0;
    wire [3:0] e1;
    wire [3:0] e2;
    wire [3:0] e3;
    wire [3:0] e4;
    wire [3:0] e5;
    wire [3:0] e6;
    wire [3:0] e7;
    wire [3:0] e8;
    wire       enc_valid;

    reg  [3:0] u0;
    reg  [3:0] u1;
    reg  [3:0] u2;
    reg  [3:0] u3;
    reg  [3:0] u4;
    reg  [3:0] u5;
    reg  [3:0] u6;
    reg  [3:0] u7;
    reg  [3:0] u8;
    wire [3:0] rs0;
    wire [3:0] rs1;
    wire [3:0] rs2;
    wire [3:0] cs0;
    wire [3:0] cs1;
    wire [3:0] cs2;
    wire       syndrome_nonzero;
    wire       inputs_valid;
    wire [3:0] c0;
    wire [3:0] c1;
    wire [3:0] c2;
    wire [3:0] c3;
    wire [3:0] c4;
    wire [3:0] c5;
    wire [3:0] c6;
    wire [3:0] c7;
    wire [3:0] c8;
    wire [1:0] status_code;
    wire [3:0] fault_position;
    wire [3:0] correction_value;
    wire       correctable;

    integer errors;
    integer checks;
    integer cw [0:8];
    integer fw [0:8];
    integer er [0:2];
    integer ec [0:2];
    integer i;
    integer p;
    integer q;
    integer r;
    integer e;
    integer f;
    integer g;
    integer single_total;
    integer single_corrected;
    integer single_errors;
    integer dbl_total;
    integer dbl_detected;
    integer dbl_miscorrected;
    integer dbl_returned;
    integer dbl_clean;
    integer tpl_total;
    integer tpl_detected;
    integer tpl_miscorrected;
    integer tpl_returned;
    integer tpl_clean;
    reg corr_eq_cw;
    reg corr_eq_fw;

    q9_phase_encode enc (
        .data0(d0), .data1(d1), .data2(d2), .data3(d3),
        .unit0(e0), .unit1(e1), .unit2(e2), .unit3(e3), .unit4(e4),
        .unit5(e5), .unit6(e6), .unit7(e7), .unit8(e8),
        .inputs_valid(enc_valid)
    );

    q9_phase_corrector dut (
        .unit0(u0), .unit1(u1), .unit2(u2), .unit3(u3), .unit4(u4),
        .unit5(u5), .unit6(u6), .unit7(u7), .unit8(u8),
        .row_sum0(rs0), .row_sum1(rs1), .row_sum2(rs2),
        .col_sum0(cs0), .col_sum1(cs1), .col_sum2(cs2),
        .syndrome_nonzero(syndrome_nonzero), .inputs_valid(inputs_valid),
        .corrected0(c0), .corrected1(c1), .corrected2(c2),
        .corrected3(c3), .corrected4(c4), .corrected5(c5),
        .corrected6(c6), .corrected7(c7), .corrected8(c8),
        .status_code(status_code), .fault_position(fault_position),
        .correction_value(correction_value), .correctable(correctable)
    );

    task expect;
        input condition;
        input [8*48-1:0] label;
        begin
            checks = checks + 1;
            if (!condition) begin
                errors = errors + 1;
                $display("FAIL %0s", label);
            end
        end
    endtask

    task load_fw;
        begin
            u0 = fw[0]; u1 = fw[1]; u2 = fw[2];
            u3 = fw[3]; u4 = fw[4]; u5 = fw[5];
            u6 = fw[6]; u7 = fw[7]; u8 = fw[8];
        end
    endtask

    task latch_cw;
        begin
            cw[0] = e0; cw[1] = e1; cw[2] = e2;
            cw[3] = e3; cw[4] = e4; cw[5] = e5;
            cw[6] = e6; cw[7] = e7; cw[8] = e8;
        end
    endtask

    task cmp_corrected;
        begin
            corr_eq_cw = (c0 == cw[0]) && (c1 == cw[1]) && (c2 == cw[2])
                      && (c3 == cw[3]) && (c4 == cw[4]) && (c5 == cw[5])
                      && (c6 == cw[6]) && (c7 == cw[7]) && (c8 == cw[8]);
            corr_eq_fw = (c0 == fw[0]) && (c1 == fw[1]) && (c2 == fw[2])
                      && (c3 == fw[3]) && (c4 == fw[4]) && (c5 == fw[5])
                      && (c6 == fw[6]) && (c7 == fw[7]) && (c8 == fw[8]);
        end
    endtask

    task copy_cw_to_fw;
        integer t;
        begin
            for (t = 0; t < 9; t = t + 1)
                fw[t] = cw[t];
        end
    endtask

    initial begin
        errors = 0;
        checks = 0;
        single_total = 0; single_corrected = 0; single_errors = 0;
        dbl_total = 0; dbl_detected = 0; dbl_miscorrected = 0;
        dbl_returned = 0; dbl_clean = 0;
        tpl_total = 0; tpl_detected = 0; tpl_miscorrected = 0;
        tpl_returned = 0; tpl_clean = 0;

        // Encoder directed values.
        d0 = 0; d1 = 1; d2 = 2; d3 = 3; #1;
        expect(e0 == 0 && e1 == 1 && e2 == 8 && e3 == 2 && e4 == 3
               && e5 == 4 && e6 == 7 && e7 == 5 && e8 == 6 && enc_valid,
               "encode reference data (0,1,2,3)");
        d0 = 0; d1 = 0; d2 = 0; d3 = 0; #1;
        expect(e0 == 0 && e1 == 0 && e2 == 0 && e3 == 0 && e4 == 0
               && e5 == 0 && e6 == 0 && e7 == 0 && e8 == 0,
               "encode zero data");
        d0 = 8; d1 = 8; d2 = 8; d3 = 8; #1;
        expect(e0 == 8 && e1 == 8 && e2 == 2 && e3 == 8 && e4 == 8
               && e5 == 2 && e6 == 2 && e7 == 2 && e8 == 5,
               "encode all-eight data");
        d0 = 9; d1 = 0; d2 = 0; d3 = 0; #1;
        expect(!enc_valid, "encoder out of range data flagged invalid");

        // Reference codeword (0,1,8,2,3,4,7,5,6), clean.
        d0 = 0; d1 = 1; d2 = 2; d3 = 3; #1;
        latch_cw;
        copy_cw_to_fw;
        load_fw; #1;
        cmp_corrected;
        expect(status_code == 2'd0 && corr_eq_cw && !syndrome_nonzero
               && correctable && inputs_valid
               && rs0 == 0 && rs1 == 0 && rs2 == 0
               && cs0 == 0 && cs1 == 0 && cs2 == 0,
               "reference codeword clean passthrough");

        // Every single phase fault on the reference codeword,
        // directed: syndrome values, position, correction checked.
        for (p = 0; p < 9; p = p + 1) begin
            for (e = 1; e < 9; e = e + 1) begin
                copy_cw_to_fw;
                fw[p] = (cw[p] + e) % 9;
                load_fw; #1;
                cmp_corrected;
                er[0] = 0; er[1] = 0; er[2] = 0;
                ec[0] = 0; ec[1] = 0; ec[2] = 0;
                er[p / 3] = e;
                ec[p % 3] = e;
                expect(rs0 == er[0] && rs1 == er[1] && rs2 == er[2]
                       && cs0 == ec[0] && cs1 == ec[1] && cs2 == ec[2],
                       "single fault syndrome values");
                expect(status_code == 2'd1 && corr_eq_cw
                       && fault_position == p
                       && correction_value == (9 - e) % 9,
                       "single fault corrected to codeword");
            end
        end

        // Directed detected cases: two faults in one row, one column.
        copy_cw_to_fw;
        fw[0] = (cw[0] + 1) % 9;
        fw[1] = (cw[1] + 1) % 9;
        load_fw; #1;
        cmp_corrected;
        expect(status_code == 2'd2 && corr_eq_fw && !correctable,
               "two faults in one row detected, word unchanged");
        copy_cw_to_fw;
        fw[0] = (cw[0] + 1) % 9;
        fw[3] = (cw[3] + 1) % 9;
        load_fw; #1;
        cmp_corrected;
        expect(status_code == 2'd2 && corr_eq_fw && !correctable,
               "two faults in one column detected, word unchanged");

        // Directed aliased triple: exponents (1, 8, 8) at units
        // (0, 1, 3) sum to a single-error syndrome at unit 4.
        copy_cw_to_fw;
        fw[0] = (cw[0] + 1) % 9;
        fw[1] = (cw[1] + 8) % 9;
        fw[3] = (cw[3] + 8) % 9;
        load_fw; #1;
        cmp_corrected;
        expect(status_code == 2'd1 && fault_position == 4
               && correction_value == 1 && !corr_eq_cw,
               "aliased triple miscorrected at unit 4");

        // Out-of-range readout flagged.
        copy_cw_to_fw;
        load_fw;
        u0 = 4'd9; #1;
        expect(!inputs_valid, "out of range readout flagged invalid");

        // ENC dump of all 6561 data words and VEC dump of all 6561
        // clean codewords for the Python cross-check.
        for (i = 0; i < 6561; i = i + 1) begin
            d0 = (i / 729) % 9;
            d1 = (i / 81) % 9;
            d2 = (i / 9) % 9;
            d3 = i % 9;
            #1;
            $display("ENC %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                     d0, d1, d2, d3, e0, e1, e2, e3, e4, e5, e6, e7, e8);
            latch_cw;
            copy_cw_to_fw;
            load_fw; #1;
            $display("VEC %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                     cw[0], cw[1], cw[2], cw[3], cw[4], cw[5], cw[6], cw[7], cw[8],
                     rs0, rs1, rs2, cs0, cs1, cs2, status_code,
                     c0, c1, c2, c3, c4, c5, c6, c7, c8,
                     fault_position, correction_value);
        end

        // Exhaustive single-fault proof: every codeword, every
        // unit, every exponent 1-8. The bench checks the corrected
        // word, status, position and correction value on each case.
        for (i = 0; i < 6561; i = i + 1) begin
            d0 = (i / 729) % 9;
            d1 = (i / 81) % 9;
            d2 = (i / 9) % 9;
            d3 = i % 9;
            #1;
            latch_cw;
            for (p = 0; p < 9; p = p + 1) begin
                for (e = 1; e < 9; e = e + 1) begin
                    copy_cw_to_fw;
                    fw[p] = (cw[p] + e) % 9;
                    load_fw; #1;
                    cmp_corrected;
                    single_total = single_total + 1;
                    if (status_code == 2'd1 && corr_eq_cw
                        && fault_position == p
                        && correction_value == (9 - e) % 9)
                        single_corrected = single_corrected + 1;
                    else begin
                        single_errors = single_errors + 1;
                        if (single_errors <= 5)
                            $display("SINGLE_FAIL data=%0d %0d %0d %0d unit=%0d exp=%0d status=%0d",
                                     d0, d1, d2, d3, p, e, status_code);
                    end
                end
            end
        end
        $display("SINGLE total=%0d corrected=%0d errors=%0d",
                 single_total, single_corrected, single_errors);
        if (single_errors != 0)
            errors = errors + 1;

        // Double fault counts over the reference codeword.
        d0 = 0; d1 = 1; d2 = 2; d3 = 3; #1;
        latch_cw;
        for (p = 0; p < 9; p = p + 1) begin
            for (q = p + 1; q < 9; q = q + 1) begin
                for (e = 1; e < 9; e = e + 1) begin
                    for (f = 1; f < 9; f = f + 1) begin
                        copy_cw_to_fw;
                        fw[p] = (cw[p] + e) % 9;
                        fw[q] = (cw[q] + f) % 9;
                        load_fw; #1;
                        cmp_corrected;
                        dbl_total = dbl_total + 1;
                        if (status_code == 2'd2)
                            dbl_detected = dbl_detected + 1;
                        else if (status_code == 2'd0)
                            dbl_clean = dbl_clean + 1;
                        else if (corr_eq_cw)
                            dbl_returned = dbl_returned + 1;
                        else
                            dbl_miscorrected = dbl_miscorrected + 1;
                    end
                end
            end
        end
        $display("DOUBLE total=%0d detected=%0d miscorrected=%0d returned=%0d clean=%0d",
                 dbl_total, dbl_detected, dbl_miscorrected,
                 dbl_returned, dbl_clean);

        // Triple fault counts over the reference codeword.
        for (p = 0; p < 9; p = p + 1) begin
            for (q = p + 1; q < 9; q = q + 1) begin
                for (r = q + 1; r < 9; r = r + 1) begin
                    for (e = 1; e < 9; e = e + 1) begin
                        for (f = 1; f < 9; f = f + 1) begin
                            for (g = 1; g < 9; g = g + 1) begin
                                copy_cw_to_fw;
                                fw[p] = (cw[p] + e) % 9;
                                fw[q] = (cw[q] + f) % 9;
                                fw[r] = (cw[r] + g) % 9;
                                load_fw; #1;
                                cmp_corrected;
                                tpl_total = tpl_total + 1;
                                if (status_code == 2'd2)
                                    tpl_detected = tpl_detected + 1;
                                else if (status_code == 2'd0)
                                    tpl_clean = tpl_clean + 1;
                                else if (corr_eq_cw)
                                    tpl_returned = tpl_returned + 1;
                                else
                                    tpl_miscorrected = tpl_miscorrected + 1;
                            end
                        end
                    end
                end
            end
        end
        $display("TRIPLE total=%0d detected=%0d miscorrected=%0d returned=%0d clean=%0d",
                 tpl_total, tpl_detected, tpl_miscorrected,
                 tpl_returned, tpl_clean);

        if (errors == 0)
            $display("TB_Q9_PHASE_CORRECTOR_PASS checks=%0d errors=%0d",
                     checks, errors);
        else
            $display("TB_Q9_PHASE_CORRECTOR_FAIL checks=%0d errors=%0d",
                     checks, errors);
        $finish;
    end
endmodule
