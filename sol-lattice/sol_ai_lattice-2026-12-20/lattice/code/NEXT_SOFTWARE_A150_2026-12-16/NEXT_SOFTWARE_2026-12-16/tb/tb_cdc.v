`timescale 1ns/1ps

module tb_cdc;
    integer checks, errors, i, pulses;
    reg clk;
    reg src_clk;
    reg rst_n;
    initial begin clk=0; forever #20 clk=~clk; end
    initial begin src_clk=0; forever #68.5 src_clk=~src_clk; end

    reg d_async;
    wire q_sync;
    sync2 #(.INIT(1'b0)) s2 (.clk(clk), .rst_n(rst_n),
        .d_async(d_async), .q_sync(q_sync));

    reg src_pulse;
    wire dst_pulse;
    sync_pulse sp (.src_clk(src_clk), .src_rst_n(rst_n),
        .src_pulse(src_pulse), .dst_clk(clk), .dst_rst_n(rst_n),
        .dst_pulse(dst_pulse));
    always @(posedge clk) if (dst_pulse) pulses=pulses+1;

    reg rst_async;
    wire rst_sync_n;
    reset_sync rs (.clk(clk), .rst_n_async(rst_async),
        .rst_n_sync(rst_sync_n));

    task check1(input cond, input [255:0] what);
        begin
            checks=checks+1;
            if (!cond) begin
                errors=errors+1;
                $display("FAIL %0s (t=%0t)", what, $time);
            end
        end
    endtask

    initial begin
        checks=0; errors=0; pulses=0;
        rst_n=0; d_async=0; src_pulse=0; rst_async=0;
        repeat (4) @(posedge clk);
        check1(q_sync===1'b0, "sync2 INIT");
        check1(rst_sync_n===1'b0, "reset asserted");
        @(negedge clk); rst_n=1; rst_async=1;
        @(posedge clk); #1;
        check1(rst_sync_n===1'b0, "reset deassert is synchronised (cycle1)");
        @(posedge clk); #1;
        check1(rst_sync_n===1'b1, "reset deasserted after 2 cycles");

        #7 d_async=1;
        @(posedge clk); #1;
        check1(q_sync===1'b0, "sync2 not through after 1 edge");
        @(posedge clk); #1;
        check1(q_sync===1'b1, "sync2 through after 2 edges");
        #7 d_async=0;
        repeat (2) @(posedge clk); #1;
        check1(q_sync===1'b0, "sync2 falling through");

        for (i=0;i<5;i=i+1) begin
            @(posedge src_clk); src_pulse<=1;
            @(posedge src_clk); src_pulse<=0;
            repeat (6) @(posedge clk);
        end
        repeat (6) @(posedge clk);
        check1(pulses==5, "5 pulses transferred exactly once each");

        #3 rst_async=0; #1;
        check1(rst_sync_n===1'b0, "async reset assert immediate");

        if (errors==0) $display("PASS tb_cdc checks=%0d errors=0", checks);
        else $display("FAIL tb_cdc checks=%0d errors=%0d", checks, errors);
        $finish;
    end
endmodule
