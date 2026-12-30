// Self-checking testbench: ledger_hash_chain (append-only, SHA-256 chained, tamper detection).
// Expected hashes are computed independently with Python hashlib (tb/ledger_vectors.vh).
`timescale 1ns/1ps
module tb_ledger_hash_chain;
`include "check.vh"
    reg clk=0, rst=1; always #5 clk=~clk;
    reg ev_valid=0; reg [7:0] ev_type=0, ev_code=0; reg [31:0] ev_data=0; reg [47:0] ev_ts=0;
    reg [3:0] rd_idx=0; reg verify_start=0;
    wire ev_ready, full, overflow, vbusy, vdone, vok; wire [4:0] count; wire [15:0] drops;
    wire [255:0] tip, rd_hash; wire [127:0] rd_rec; wire [3:0] bad;
    ledger_hash_chain #(.DEPTH_LOG2(4)) dut(.clk(clk),.rst(rst),.ev_valid(ev_valid),.ev_ready(ev_ready),
        .ev_type(ev_type),.ev_code(ev_code),.ev_data(ev_data),.ev_ts(ev_ts),.count(count),.full(full),
        .overflow(overflow),.drops(drops),.tip_hash(tip),.rd_idx(rd_idx),.rd_record(rd_rec),.rd_hash(rd_hash),
        .verify_start(verify_start),.verify_busy(vbusy),.verify_done(vdone),.verify_ok(vok),.verify_bad_idx(bad));
    reg [255:0] exp_hash [0:5];
    integer i, ok;
    reg [127:0] saved_rec; reg [255:0] saved_hash;
    task append(input [7:0] t, input [7:0] c, input [31:0] d, input [47:0] ts);
    begin
        @(negedge clk); while (!ev_ready) @(negedge clk);
        ev_valid=1; ev_type=t; ev_code=c; ev_data=d; ev_ts=ts;
        @(negedge clk); ev_valid=0;
        repeat(70) @(negedge clk);
    end
    endtask
    task verify;
    begin
        @(negedge clk); verify_start=1; @(negedge clk); verify_start=0;
        while (!vdone) @(negedge clk);
    end
    endtask
    initial begin
`include "ledger_vectors.vh"
        repeat(3) @(negedge clk); rst=0;
        check(count==0 && tip==256'd0, "genesis: empty ledger, tip = 0");
        for (i=0;i<6;i=i+1) append(1+(i%3), i, 32'hA5A50000+i, 1000+7*i);
        check(count==6, "6 records appended (count=6)");
        ok=1;
        for (i=0;i<6;i=i+1) begin
            @(negedge clk) rd_idx=i; @(negedge clk); @(negedge clk);
            if (rd_hash !== exp_hash[i]) begin ok=0; $display("  idx %0d got %h exp %h", i, rd_hash, exp_hash[i]); end
        end
        check(ok, "every stored hash == hashlib SHA256(prev || record) (6/6)");
        check(tip == exp_hash[5], "tip register == independent chain tip");
        @(negedge clk) rd_idx=2; @(negedge clk); @(negedge clk);
        check(rd_rec == {32'd2, 48'd1014, 8'd3, 8'd2, 32'hA5A50002}, "record 2 fields read back exactly");
        verify;
        check(vok, "verify walk: intact chain verifies OK");
        // tamper 1: alter a record's data field in place
        saved_rec = dut.rec_mem[2];
        dut.rec_mem[2] = saved_rec ^ 128'h1;
        verify;
        check(!vok && bad==2, "tamper: modified record 2 data detected at index 2");
        dut.rec_mem[2] = saved_rec;
        verify; check(vok, "restored record 2: verify OK again");
        // tamper 2: overwrite a stored hash
        saved_hash = dut.hash_mem[4];
        dut.hash_mem[4] = saved_hash ^ (256'd1 << 200);
        verify; check(!vok && bad==4, "tamper: forged stored hash 4 detected at index 4");
        dut.hash_mem[4] = saved_hash;
        // tamper 3: rewrite record 1 AND recompute its hash consistently -> link 2 breaks
        dut.rec_mem[1] = {32'd1, 48'd1007, 8'd2, 8'd1, 32'hDEADBEEF};
        dut.hash_mem[1] = 256'h0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef;
        verify; check(!vok && bad==1, "tamper: rewritten record 1 + fake hash detected");
        dut.rec_mem[1] = {32'd1, 48'd1007, 8'd2, 8'd1, 32'hA5A50001}; dut.hash_mem[1] = exp_hash[1];
        // tamper 4: index field renumbered (record reorder)
        saved_rec = dut.rec_mem[3];
        dut.rec_mem[3] = {32'd7, saved_rec[95:0]};
        verify; check(!vok && bad==3, "tamper: renumbered/reordered record 3 detected");
        dut.rec_mem[3] = saved_rec;
        // tamper 5: last record replaced with a self-consistent fake -> tip register mismatch
        saved_rec = dut.rec_mem[5]; saved_hash = dut.hash_mem[5];
        dut.hash_mem[5] = 256'hfeedface;
        verify; check(!vok, "tamper: forged final record/hash caught (tip mismatch)");
        dut.rec_mem[5] = saved_rec; dut.hash_mem[5] = saved_hash;
        verify; check(vok, "chain fully restored verifies OK");
        // append-only: fill to capacity, then further appends refused (fail-closed overflow)
        for (i=6;i<16;i=i+1) append(8'h02, i, i, 2000+i);
        check(count==16 && full && !overflow, "ledger filled to DEPTH=16");
        append(8'h02, 8'hEE, 32'hEE, 9999);
        check(count==16 && overflow && drops==1, "append beyond capacity refused (overflow flagged, nothing overwritten)");
        @(negedge clk) rd_idx=0; @(negedge clk); @(negedge clk);
        check(rd_hash == exp_hash[0], "record 0 unchanged after overflow attempt");
        verify; check(vok, "16-record chain verifies OK");
        $display("RESULT tb_ledger_hash_chain pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
