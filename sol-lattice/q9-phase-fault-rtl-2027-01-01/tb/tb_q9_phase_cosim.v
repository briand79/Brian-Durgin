// tb_q9_phase_cosim.v
// File-driven co-simulation bench for q9_phase_corrector. Reads
// nine-symbol words (decimal, space separated, one word per line)
// from vectors.txt in the working directory, applies each to the
// corrector, and prints one VEC line per word with the full output
// set: the six syndrome sums, the status code, the corrected word,
// the fault position and the correction value. The pytest runner
// writes the vectors, runs this bench, and compares every VEC line
// against the Python code of record on the same inputs.
`timescale 1ns/1ps
module tb_q9_phase_cosim;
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

    integer fd;
    integer n;
    integer count;
    integer a0;
    integer a1;
    integer a2;
    integer a3;
    integer a4;
    integer a5;
    integer a6;
    integer a7;
    integer a8;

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

    initial begin
        count = 0;
        fd = $fopen("vectors.txt", "r");
        if (fd == 0) begin
            $display("COSIM_NO_FILE");
            $finish;
        end
        while (!$feof(fd)) begin
            n = $fscanf(fd, "%d %d %d %d %d %d %d %d %d",
                        a0, a1, a2, a3, a4, a5, a6, a7, a8);
            if (n == 9) begin
                u0 = a0; u1 = a1; u2 = a2;
                u3 = a3; u4 = a4; u5 = a5;
                u6 = a6; u7 = a7; u8 = a8;
                #1;
                $display("VEC %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                         a0, a1, a2, a3, a4, a5, a6, a7, a8,
                         rs0, rs1, rs2, cs0, cs1, cs2, status_code,
                         c0, c1, c2, c3, c4, c5, c6, c7, c8,
                         fault_position, correction_value);
                count = count + 1;
            end
        end
        $fclose(fd);
        $display("COSIM_DONE count=%0d", count);
        $finish;
    end
endmodule
