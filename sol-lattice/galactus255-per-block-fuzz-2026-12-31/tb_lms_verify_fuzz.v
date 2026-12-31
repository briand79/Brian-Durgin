// tb_lms_verify_fuzz: seeded mutation fuzz for lms_verify.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
// The RFC 8554 Appendix F Test Case 1 vector (HSS, L=2) is loaded once as the
// valid baseline. Every trial restores the baseline, then applies one seeded
// mutation: byte flips in the signature, public key, or message; malformed
// typecodes in the public key or signature; corrupted L, Nspk, or q fields;
// truncated or extended signature or message lengths; zeroed signature
// chunks; or randomized RAM offsets. Invariants checked:
//   the unmutated baseline verifies ok exactly once per seed;
//   every mutated trial finishes with done set, ok clear, and err nonzero;
//   ok is never asserted while busy; ram_addr stays inside the 8 KiB RAM;
//   no trial hangs past the cycle budget (a hang is reported as a failure).
`timescale 1ns/1ps
`default_nettype none
module tb_lms_verify_fuzz;
    reg clk = 1'b0, rst = 1'b1;
    always #5 clk = ~clk;
    reg start = 1'b0;
    reg [12:0] pk_o = 13'h000, sig_o = 13'h400, msg_o = 13'h100;
    reg [12:0] sl = 13'd2644, ml = 13'd162;
    wire [12:0] ra;
    reg [7:0] rd = 8'd0;
    wire busy, done, ok;
    wire [3:0] err;
    reg [7:0] mem [0:8191];
    reg [7:0] base [0:8191];
    always @(posedge clk) rd <= mem[ra];
    lms_verify dut (.clk(clk), .rst(rst), .start(start), .pk_off(pk_o), .sig_off(sig_o),
        .sig_len(sl), .msg_off(msg_o), .msg_len(ml), .ram_addr(ra), .ram_rdata(rd),
        .busy(busy), .done(done), .ok(ok), .err(err));
    integer seed = 20261231;
    integer rseed = 0;
    integer checks = 0, fails = 0;
    integer trials = 0, valid_seen = 0, reject_seen = 0, hang_seen = 0;
    integer i, r, kind, cyc;
    integer orig_lms_type = 0, orig_ots_type = 0, orig_sig_ots = 0, mut_v = 0;
    reg [8*128-1:0] vecfile;
    reg expect_ok;
    task check;
        input cond;
        input [8*96-1:0] name;
        begin
            checks = checks + 1;
            if (cond !== 1'b1) begin
                fails = fails + 1;
                if (fails <= 20) $display("FAIL seed=%0d trial=%0d kind=%0d %0s ok=%0d err=%0d busy=%0d",
                                          seed, trials, kind, name, ok, err, busy);
            end
        end
    endtask
    always @(negedge clk) begin
        if (!rst && busy) begin
            check(ok === 1'b0, "ok never asserted while busy");
            check(ra <= 13'd8191, "ram_addr inside 8 KiB RAM");
        end
    end
    task set32;
        input [12:0] a;
        input [31:0] v;
        begin
            mem[a] = v[31:24]; mem[a + 13'd1] = v[23:16]; mem[a + 13'd2] = v[15:8]; mem[a + 13'd3] = v[7:0];
        end
    endtask
    task run_trial;
        input exp_ok;
        begin
            trials = trials + 1;
            expect_ok = exp_ok;
            @(negedge clk); start = 1'b1; @(negedge clk); start = 1'b0;
            cyc = 0;
            while (!done && cyc < 5000000) begin @(negedge clk); cyc = cyc + 1; end
            $display("TRIAL kind=%0d done=%0d ok=%0d err=%0d cyc=%0d", kind, done, ok, err, cyc);
            if (!done) begin
                hang_seen = hang_seen + 1;
                check(1'b0, "trial finished before cycle budget (no hang)");
                @(negedge clk); rst = 1'b1; repeat (3) @(negedge clk); rst = 1'b0;
            end else if (exp_ok) begin
                valid_seen = valid_seen + 1;
                check(ok === 1'b1 && err == 4'd0, "baseline vector verifies ok with err 0");
            end else begin
                reject_seen = reject_seen + 1;
                check(ok === 1'b0, "mutated input never accepted");
                check(err != 4'd0, "mutated input rejected with nonzero err");
            end
        end
    endtask
    task restore;
        begin
            for (i = 0; i < 8192; i = i + 1) mem[i] = base[i];
            pk_o = 13'h000; sig_o = 13'h400; msg_o = 13'h100; sl = 13'd2644; ml = 13'd162;
        end
    endtask
    initial begin
        if (!$value$plusargs("seed=%d", seed)) seed = 20261231;
        if (!$value$plusargs("vec=%s", vecfile)) vecfile = "tb/vec/lms_00.hex";
        rseed = seed;
        r = $random(rseed);
        for (i = 0; i < 8192; i = i + 1) base[i] = 8'd0;
        $readmemh(vecfile, base);
        orig_lms_type = {base[4], base[5], base[6], base[7]};
        orig_ots_type = {base[8], base[9], base[10], base[11]};
        orig_sig_ots = {base[1032], base[1033], base[1034], base[1035]};
        repeat (3) @(negedge clk);
        rst = 1'b0;
        restore;
        run_trial(1'b1);
        for (kind = 1; kind <= 15; kind = kind + 1) begin
            restore;
            r = $random(rseed);
            case (kind)
                1: mem[sig_o + ((r % 2644) + 2644) % 2644] = mem[sig_o + ((r % 2644) + 2644) % 2644] ^ (8'h01 + ((r >> 8) % 255));
                2: mem[pk_o + ((r % 60) + 60) % 60] = mem[pk_o + ((r % 60) + 60) % 60] ^ (8'h01 + ((r >> 8) % 255));
                3: mem[msg_o + ((r % 162) + 162) % 162] = mem[msg_o + ((r % 162) + 162) % 162] ^ (8'h01 + ((r >> 8) % 255));
                4: sl = 13'd2644 - (13'd1 + ((r % 200) + 200) % 200);
                5: sl = 13'd2644 + (13'd1 + ((r % 200) + 200) % 200);
                6: set32(pk_o, (r % 16) == 2 ? 32'd9 : (r % 16));
                7: begin mut_v = ((r % 14) + 14) % 14; if (mut_v == orig_lms_type) mut_v = mut_v + 3; set32(pk_o + 13'd4, mut_v); end
                8: begin mut_v = ((r % 7) + 7) % 7; if (mut_v == orig_ots_type) mut_v = mut_v + 2; set32(pk_o + 13'd8, mut_v); end
                9: begin mut_v = ((r % 7) + 7) % 7; if (mut_v == orig_sig_ots) mut_v = mut_v + 2; set32(sig_o + 13'd8, mut_v); end
                10: set32(sig_o + 13'd4, r | 32'h4000_0000);
                11: ml = ((r % 2) == 0) ? (13'd162 - (13'd1 + ((r >> 3) % 100))) : (13'd162 + (13'd1 + ((r >> 3) % 100)));
                12: begin pk_o = ((r % 8) * 13'd64); sig_o = 13'h400 + ((r >> 4) % 8) * 13'd64; msg_o = 13'h100 + ((r >> 8) % 8) * 13'd64; end
                13: for (i = 0; i < 32; i = i + 1) mem[sig_o + 13'd100 + ((r % 2000) + 2000) % 2000 + i] = 8'd0;
                14: sl = ((r % 120) + 120) % 120;
                15: set32(sig_o, r % 8 == 1 ? 32'd7 : (r % 8));
                default: ;
            endcase
            run_trial(1'b0);
        end
        for (kind = 16; kind <= 19; kind = kind + 1) begin
            restore;
            r = $random(rseed);
            mem[sig_o + ((r % 2644) + 2644) % 2644] = mem[sig_o + ((r % 2644) + 2644) % 2644] ^ (8'h01 + ((r >> 8) % 255));
            r = $random(rseed);
            mem[pk_o + ((r % 60) + 60) % 60] = mem[pk_o + ((r % 60) + 60) % 60] ^ (8'h01 + ((r >> 11) % 255));
            run_trial(1'b0);
        end
        check(valid_seen == 1, "exactly one baseline acceptance per seed");
        check(hang_seen == 0, "no trial hung");
        $display("RESULT tb_lms_verify_fuzz seed=%0d checks=%0d fails=%0d trials=%0d valid=%0d rejected=%0d hangs=%0d",
                 seed, checks, fails, trials, valid_seen, reject_seen, hang_seen);
        $finish;
    end
endmodule
`default_nettype wire
