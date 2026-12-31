// tb_q9_qec_decoder.v
// Directed and exhaustive bench for q9_qec_decoder.
// Covers: no-fault passthrough for all nine values, every single-unit
// fault (9 values x 3 units x 8 shifts) with syndrome values checked
// per fault position, all 729 possible readout triples dumped as VEC
// lines for the Python cross-check, and double and triple fault
// behaviour counted exactly (detected, aliased, returned original).
`timescale 1ns/1ps
module tb_q9_qec_decoder;
    reg  [3:0] unit0;
    reg  [3:0] unit1;
    reg  [3:0] unit2;
    wire [3:0] syndrome1;
    wire [3:0] syndrome2;
    wire       syndrome_nonzero;
    wire       inputs_valid;
    wire [3:0] corrected0;
    wire [3:0] corrected1;
    wire [3:0] corrected2;
    wire [3:0] corrected_value;
    wire [2:0] fault_code;
    wire       correctable;

    integer errors;
    integer checks;
    integer k;
    integer u;
    integer d;
    integer d2;
    integer d3;
    integer a;
    integer b;
    integer c;
    integer e1;
    integer e2;
    integer dbl_total;
    integer dbl_detected;
    integer dbl_aliased;
    integer dbl_returned;
    integer tpl_total;
    integer tpl_detected;
    integer tpl_aliased;
    integer tpl_returned;

    q9_qec_decoder dut (
        .unit0(unit0), .unit1(unit1), .unit2(unit2),
        .syndrome1(syndrome1), .syndrome2(syndrome2),
        .syndrome_nonzero(syndrome_nonzero), .inputs_valid(inputs_valid),
        .corrected0(corrected0), .corrected1(corrected1),
        .corrected2(corrected2), .corrected_value(corrected_value),
        .fault_code(fault_code), .correctable(correctable)
    );

    task expect;
        input condition;
        input [8*48-1:0] label;
        begin
            checks = checks + 1;
            if (!condition) begin
                errors = errors + 1;
                $display("FAIL %0s at u=%0d %0d %0d", label, unit0, unit1, unit2);
            end
        end
    endtask

    initial begin
        errors = 0;
        checks = 0;
        dbl_total = 0; dbl_detected = 0; dbl_aliased = 0; dbl_returned = 0;
        tpl_total = 0; tpl_detected = 0; tpl_aliased = 0; tpl_returned = 0;

        for (k = 0; k < 9; k = k + 1) begin
            unit0 = k; unit1 = k; unit2 = k; #1;
            expect(corrected0 == k && corrected1 == k && corrected2 == k
                   && corrected_value == k, "no-fault passthrough value");
            expect(fault_code == 3'd0 && !syndrome_nonzero && correctable
                   && syndrome1 == 0 && syndrome2 == 0 && inputs_valid,
                   "no-fault passthrough syndrome");
        end

        for (k = 0; k < 9; k = k + 1) begin
            for (d = 1; d < 9; d = d + 1) begin
                unit0 = (k + d) % 9; unit1 = k; unit2 = k; #1;
                e1 = (9 - d) % 9; e2 = 0;
                expect(syndrome1 == e1 && syndrome2 == e2, "unit0 fault syndrome");
                expect(fault_code == 3'd1 && corrected_value == k
                       && corrected0 == k && corrected1 == k && corrected2 == k,
                       "unit0 fault corrected");
                unit0 = k; unit1 = (k + d) % 9; unit2 = k; #1;
                e1 = d; e2 = (9 - d) % 9;
                expect(syndrome1 == e1 && syndrome2 == e2, "unit1 fault syndrome");
                expect(fault_code == 3'd2 && corrected_value == k
                       && corrected0 == k && corrected1 == k && corrected2 == k,
                       "unit1 fault corrected");
                unit0 = k; unit1 = k; unit2 = (k + d) % 9; #1;
                e1 = 0; e2 = d;
                expect(syndrome1 == e1 && syndrome2 == e2, "unit2 fault syndrome");
                expect(fault_code == 3'd3 && corrected_value == k
                       && corrected0 == k && corrected1 == k && corrected2 == k,
                       "unit2 fault corrected");
            end
        end

        for (a = 0; a < 9; a = a + 1) begin
            for (b = 0; b < 9; b = b + 1) begin
                for (c = 0; c < 9; c = c + 1) begin
                    unit0 = a; unit1 = b; unit2 = c; #1;
                    $display("VEC %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                             a, b, c, syndrome1, syndrome2, fault_code,
                             corrected0, corrected1, corrected2, corrected_value);
                end
            end
        end

        for (k = 0; k < 9; k = k + 1) begin
            for (d = 1; d < 9; d = d + 1) begin
                for (d2 = 1; d2 < 9; d2 = d2 + 1) begin
                    unit0 = (k + d) % 9; unit1 = (k + d2) % 9; unit2 = k; #1;
                    dbl_total = dbl_total + 1;
                    if (fault_code == 3'd4) dbl_detected = dbl_detected + 1;
                    else if (corrected0 == k && corrected1 == k && corrected2 == k) dbl_returned = dbl_returned + 1;
                    else dbl_aliased = dbl_aliased + 1;
                    unit0 = (k + d) % 9; unit1 = k; unit2 = (k + d2) % 9; #1;
                    dbl_total = dbl_total + 1;
                    if (fault_code == 3'd4) dbl_detected = dbl_detected + 1;
                    else if (corrected0 == k && corrected1 == k && corrected2 == k) dbl_returned = dbl_returned + 1;
                    else dbl_aliased = dbl_aliased + 1;
                    unit0 = k; unit1 = (k + d) % 9; unit2 = (k + d2) % 9; #1;
                    dbl_total = dbl_total + 1;
                    if (fault_code == 3'd4) dbl_detected = dbl_detected + 1;
                    else if (corrected0 == k && corrected1 == k && corrected2 == k) dbl_returned = dbl_returned + 1;
                    else dbl_aliased = dbl_aliased + 1;
                end
            end
        end
        $display("DOUBLE total=%0d detected=%0d aliased=%0d returned=%0d",
                 dbl_total, dbl_detected, dbl_aliased, dbl_returned);

        for (k = 0; k < 9; k = k + 1) begin
            for (d = 1; d < 9; d = d + 1) begin
                for (d2 = 1; d2 < 9; d2 = d2 + 1) begin
                    for (d3 = 1; d3 < 9; d3 = d3 + 1) begin
                        unit0 = (k + d) % 9; unit1 = (k + d2) % 9; unit2 = (k + d3) % 9; #1;
                        tpl_total = tpl_total + 1;
                        if (fault_code == 3'd4) tpl_detected = tpl_detected + 1;
                        else if (corrected0 == k && corrected1 == k && corrected2 == k) tpl_returned = tpl_returned + 1;
                        else tpl_aliased = tpl_aliased + 1;
                    end
                end
            end
        end
        $display("TRIPLE total=%0d detected=%0d aliased=%0d returned=%0d",
                 tpl_total, tpl_detected, tpl_aliased, tpl_returned);

        unit0 = 4'd9; unit1 = 4'd0; unit2 = 4'd0; #1;
        expect(!inputs_valid, "out of range readout flagged invalid");

        if (errors == 0)
            $display("TB_Q9_QEC_DECODER_PASS checks=%0d errors=%0d", checks, errors);
        else
            $display("TB_Q9_QEC_DECODER_FAIL checks=%0d errors=%0d", checks, errors);
        $finish;
    end
endmodule
