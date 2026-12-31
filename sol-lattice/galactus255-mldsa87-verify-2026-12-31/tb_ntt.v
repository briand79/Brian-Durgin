// tb_ntt: NTT engine bench. Loads poly A (base 0) and poly B (base 256),
// checks NTT(A) against the expected file, then NTT(B), pointwise product,
// inverse NTT, and checks against the naive negacyclic product file.
// Plusargs: A, B, NTTA, PROD (memh file names, 23-bit hex words).
`timescale 1ns/1ps
module tb_ntt;
    reg clk = 0;
    reg rst = 1;
    reg start = 0;
    reg inverse = 0;
    reg [12:0] base = 0;
    wire busy;
    wire done;
    wire [12:0] eng_addr;
    wire eng_wen;
    wire [22:0] eng_wdata;
    reg [12:0] tb_addr;
    reg tb_wen;
    reg [22:0] tb_wdata;
    reg use_eng = 0;
    wire [12:0] ram_addr = use_eng ? eng_addr : tb_addr;
    wire ram_wen = use_eng ? eng_wen : tb_wen;
    wire [22:0] ram_wdata = use_eng ? eng_wdata : tb_wdata;
    wire [22:0] ram_rdata;

    poly_ram ram (.clk(clk), .addr(ram_addr), .wen(ram_wen), .wdata(ram_wdata), .rdata(ram_rdata));
    ntt_engine eng (
        .clk(clk), .rst(rst), .start(start), .inverse(inverse), .base(base),
        .busy(busy), .done(done), .ram_addr(eng_addr), .ram_wen(eng_wen),
        .ram_wdata(eng_wdata), .ram_rdata(ram_rdata)
    );

    always #5 clk = ~clk;

    reg [22:0] a_data [0:255];
    reg [22:0] b_data [0:255];
    reg [22:0] ntta_data [0:255];
    reg [22:0] prod_data [0:255];
    reg [22:0] na [0:255];
    reg [22:0] nb [0:255];
    reg [8*256:1] a_name, b_name, ntta_name, prod_name;
    integer i, errors;
    reg [22:0] rd;
    reg [45:0] tmp46;

    task ram_write;
        input [12:0] a;
        input [22:0] v;
        begin
            @(negedge clk);
            tb_addr = a;
            tb_wdata = v;
            tb_wen = 1;
            @(negedge clk);
            tb_wen = 0;
        end
    endtask

    task ram_read;
        input [12:0] a;
        output [22:0] v;
        begin
            @(negedge clk);
            tb_addr = a;
            tb_wen = 0;
            @(posedge clk);
            @(negedge clk);
            v = ram_rdata;
        end
    endtask

    task run_ntt;
        input inv;
        input [12:0] b;
        begin
            @(negedge clk);
            inverse = inv;
            base = b;
            use_eng = 1;
            start = 1;
            @(negedge clk);
            start = 0;
            while (!done) @(negedge clk);
            @(negedge clk);
            use_eng = 0;
        end
    endtask

    initial begin
        if (!$value$plusargs("A=%s", a_name)) a_name = "a.memh";
        if (!$value$plusargs("B=%s", b_name)) b_name = "b.memh";
        if (!$value$plusargs("NTTA=%s", ntta_name)) ntta_name = "ntta.memh";
        if (!$value$plusargs("PROD=%s", prod_name)) prod_name = "prod.memh";
        $readmemh(a_name, a_data);
        $readmemh(b_name, b_data);
        $readmemh(ntta_name, ntta_data);
        $readmemh(prod_name, prod_data);
        errors = 0;
        tb_addr = 0;
        tb_wen = 0;
        tb_wdata = 0;
        repeat (4) @(posedge clk);
        @(negedge clk);
        rst = 0;
        for (i = 0; i < 256; i = i + 1) begin
            ram_write(i[12:0], a_data[i]);
            ram_write(13'd256 + i[12:0], b_data[i]);
        end
        run_ntt(0, 13'd0);
        for (i = 0; i < 256; i = i + 1) begin
            ram_read(i[12:0], rd);
            na[i] = rd;
            if (rd !== ntta_data[i]) begin
                errors = errors + 1;
                if (errors < 6) $display("NTTA MISMATCH %0d got %0d want %0d", i, rd, ntta_data[i]);
            end
        end
        run_ntt(0, 13'd256);
        for (i = 0; i < 256; i = i + 1) begin
            ram_read(13'd256 + i[12:0], rd);
            nb[i] = rd;
        end
        for (i = 0; i < 256; i = i + 1) begin
            tmp46 = na[i] * nb[i];
            ram_write(i[12:0], tmp46 % 8380417);
        end
        run_ntt(1, 13'd0);
        for (i = 0; i < 256; i = i + 1) begin
            ram_read(i[12:0], rd);
            if (rd !== prod_data[i]) begin
                errors = errors + 1;
                if (errors < 12) $display("PROD MISMATCH %0d got %0d want %0d", i, rd, prod_data[i]);
            end
        end
        if (errors == 0)
            $display("TB_NTT PASS");
        else
            $display("TB_NTT FAIL errors=%0d", errors);
        $finish;
    end

    initial begin
        #500000000;
        $display("TB_NTT TIMEOUT");
        $finish;
    end
endmodule
