`timescale 1ns/1ps

module tb_security_quorum;
    integer checks, errors, v, i, pc;
    reg clk, rst_n;
    initial begin clk=0; forever #20 clk=~clk; end

    reg [10:0] votes, votes_n;
    reg votes_par;
    wire [3:0] vote_count;
    wire encoding_ok, quorum_ok;
    quorum_7of11 q (.votes(votes), .votes_n(votes_n),
        .votes_par(votes_par), .vote_count(vote_count),
        .encoding_ok(encoding_ok), .quorum_ok(quorum_ok));

    reg state_we, secret_we, zeroize_req, tamper_in;
    reg [7:0] state_in;
    reg [2:0] secret_addr, secret_rd_addr;
    reg [31:0] secret_in;
    wire [7:0] state_o;
    wire state_ok, zeroize_active, zeroized_o, tamper_o;
    wire [31:0] secret_rd;
    security_state #(.WORDS(8)) sec (
        .clk(clk), .rst_n(rst_n), .state_we(state_we),
        .state_in(state_in), .state_o(state_o), .state_ok(state_ok),
        .secret_we(secret_we), .secret_addr(secret_addr),
        .secret_in(secret_in), .secret_rd_addr(secret_rd_addr),
        .secret_rd(secret_rd), .zeroize_req(zeroize_req),
        .tamper_in(tamper_in), .zeroize_active(zeroize_active),
        .zeroized_o(zeroized_o), .tamper_o(tamper_o));

    task check1(input cond, input [255:0] what);
        begin
            checks=checks+1;
            if (!cond) begin
                errors=errors+1;
                $display("FAIL %0s (t=%0t)", what, $time);
            end
        end
    endtask

    task load_secrets;
        begin
            for (i=0;i<8;i=i+1) begin
                @(posedge clk);
                secret_we<=1; secret_addr<=i[2:0];
                secret_in<=32'hA5A50000 + i;
            end
            @(posedge clk); secret_we<=0;
        end
    endtask

    task check_all_zero;
        begin
            for (i=0;i<8;i=i+1) begin
                secret_rd_addr=i[2:0]; #1;
                check1(secret_rd===32'd0, "secret word zero after wipe");
            end
        end
    endtask

    initial begin
        checks=0; errors=0;
        rst_n=0; state_we=0; secret_we=0; zeroize_req=0; tamper_in=0;
        state_in=0; secret_addr=0; secret_rd_addr=0; secret_in=0;
        votes=0; votes_n=11'h7FF; votes_par=0;

        for (v=0; v<2048; v=v+1) begin
            votes=v[10:0]; votes_n=~v[10:0]; votes_par=^v[10:0]; #1;
            pc=0; for (i=0;i<11;i=i+1) pc=pc+v[i];
            checks=checks+1;
            if (vote_count!==pc[3:0] || encoding_ok!==1'b1 ||
                quorum_ok!==(pc>=7)) begin
                errors=errors+1;
                $display("FAIL quorum v=%b count=%0d pc=%0d ok=%b", votes, vote_count, pc, quorum_ok);
            end
        end

        votes=11'b11111110000; votes_n=~votes; votes_par=^votes; #1;
        check1(quorum_ok===1'b1, "7 votes quorum");
        votes_n[3]=~votes_n[3]; #1;
        check1(encoding_ok===1'b0 && quorum_ok===1'b0, "complement fault closes quorum");
        votes_n=~votes; votes_par=~votes_par; #1;
        check1(encoding_ok===1'b0 && quorum_ok===1'b0, "parity fault closes quorum");
        votes=11'b11111100000; votes_n=~votes; votes_par=^votes; #1;
        check1(quorum_ok===1'b0, "6 votes no quorum");

        repeat (3) @(posedge clk); rst_n=1;
        repeat (2) @(posedge clk);
        @(posedge clk); state_we<=1; state_in<=8'h3C;
        @(posedge clk); state_we<=0;
        @(posedge clk); #1;
        check1(state_o===8'h3C && state_ok===1'b1, "state write/read");
        force sec.state_nq = 8'h00;
        #1;
        check1(state_ok===1'b0 && state_o===8'h00, "corrupt state reads LOCKED");
        repeat (3) @(posedge clk);
        check1(tamper_o===1'b1, "corrupt state raises tamper");
        release sec.state_nq;

        wait (zeroized_o===1'b1);
        check1(zeroize_active===1'b0, "corruption zeroize completes");

        rst_n=0; repeat (3) @(posedge clk); rst_n=1;
        repeat (3) @(posedge clk); #1;
        check1(state_ok===1'b1 && state_o===8'h00, "reset restores LOCKED state");

        load_secrets;
        secret_rd_addr=3; #1;
        check1(secret_rd===32'hA5A50003, "secret loaded (placeholder)");
        @(posedge clk); zeroize_req<=1;
        @(posedge clk); zeroize_req<=0;
        wait (zeroized_o===1'b1);
        check_all_zero;

        load_secrets;
        @(posedge clk); zeroize_req<=1;
        @(posedge clk); zeroize_req<=0;
        repeat (3) @(posedge clk);
        check1(zeroize_active===1'b1, "wipe active before reset");
        rst_n=0;
        repeat (5) @(posedge clk);
        check1(zeroize_active===1'b1, "zeroize pending survives reset");
        rst_n=1;
        wait (zeroized_o===1'b1);
        check1(zeroize_active===1'b0, "wipe completes after reset");
        check_all_zero;

        load_secrets;
        @(posedge clk); tamper_in<=1;
        @(posedge clk); tamper_in<=0;
        wait (zeroize_active===1'b1);
        wait (zeroized_o===1'b1);
        check1(tamper_o===1'b1, "tamper latched");
        check_all_zero;

        if (errors==0) $display("PASS tb_security_quorum checks=%0d errors=0", checks);
        else $display("FAIL tb_security_quorum checks=%0d errors=%0d", checks, errors);
        $finish;
    end

    initial begin
        #200000;
        $display("FAIL tb_security_quorum timeout checks=%0d errors=%0d", checks, errors+1);
        $finish;
    end
endmodule
