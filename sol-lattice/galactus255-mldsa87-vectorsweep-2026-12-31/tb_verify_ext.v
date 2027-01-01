// tb_verify_ext: extended ML-DSA-87 verify bench over the byte-load
// interface, for published vectors the fixed-length tb_verify bench
// cannot present. Design by Brian Joseph Durgin.
//
// The DUT (mldsa87_verify_top) is used unmodified. This bench differs
// from tb_verify only in what it drives onto the core's existing load
// port and in what it reports:
//
//   - Arbitrary published lengths: plusargs PLEN, SLEN, MLEN, CLEN
//     give the exact published byte counts; exactly that many bytes
//     are driven on the port, in order, with no padding, truncation,
//     or regeneration of the vector itself.
//   - Deterministic tails: where a published input is shorter than
//     the core's fixed buffer (pk 2592, sig 4627, msg 256, ctx 255),
//     the bench first fills that bank with zero bytes through the
//     port, pulses load_clear (which resets only the load counters,
//     not the buffers), then drives the published bytes. The core
//     therefore reads published bytes followed by a defined zero
//     fill. The core has no public-key or signature length input, so
//     this zero-filled fixed window is the only presentation a
//     short input has; over-length trailing bytes are driven on the
//     port and fall off the end of the fixed buffers, exactly as the
//     core's geometry dictates.
//   - Length ports keep the core's own widths: msg_len takes
//     MLEN[8:0] and ctx_len takes CLEN[7:0], the same expressions
//     tb_verify uses. A 256-byte context therefore reaches the core
//     with length 0, and a message longer than 511 bytes wraps its
//     9-bit length; the message buffer itself holds 256 bytes, so a
//     long message stream wraps inside it (the runner records the
//     SHA-256 of the exact byte string the core absorbs, dumped from
//     the core's buffers below, for every extended case).
//   - Absorbed-byte dump: before start, the bench writes the exact
//     byte strings the mu computation will consume -- msg_buf[0 ..
//     msg_len-1] as feed_at will read them (bytes past the 256-entry
//     buffer read as xx) and ctx_buf[0 .. ctx_len-1] -- to
//     absorbed_msg.memh / absorbed_ctx.memh in the case directory.
//   - X discipline: an X in tr_buf/mu_buf poisons only an ACCEPT
//     (every reject path is driven by concrete data or by an early
//     fail that leaves the hash buffers unwritten). A poisoned or
//     X-valued accept is reported as TBX XVERDICT, never as a pass.
`timescale 1ns/1ps
module tb_verify_ext;
    reg clk = 0;
    reg rst = 1;
    reg load_clear = 0;
    reg load_valid = 0;
    reg [1:0] load_sel = 0;
    reg [7:0] load_byte = 0;
    reg [8:0] msg_len = 0;
    reg [7:0] ctx_len = 0;
    reg start = 0;
    wire busy;
    wire done;
    wire valid;

    mldsa87_verify_top dut (
        .clk(clk), .rst(rst), .load_clear(load_clear), .load_valid(load_valid),
        .load_sel(load_sel), .load_byte(load_byte), .msg_len(msg_len),
        .ctx_len(ctx_len), .start(start), .busy(busy), .done(done), .valid(valid)
    );

    always #5 clk = ~clk;

    reg [7:0] pk_data [0:16383];
    reg [7:0] sig_data [0:16383];
    reg [7:0] msg_data [0:16383];
    reg [7:0] ctx_data [0:511];
    reg [8*256:1] pk_name, sig_name, msg_name, ctx_name, case_name;
    integer plen, slen, mlen, clen, expect, i;
    integer xfound;
    integer fmsg, fctx;
    reg [7:0] abyte;

    task send_byte;
        input [1:0] sel;
        input [7:0] b;
        begin
            @(negedge clk);
            load_sel = sel;
            load_byte = b;
            load_valid = 1;
            @(negedge clk);
            load_valid = 0;
        end
    endtask

    initial begin
        if (!$value$plusargs("PK=%s", pk_name)) pk_name = "pk.memh";
        if (!$value$plusargs("SIG=%s", sig_name)) sig_name = "sig.memh";
        if (!$value$plusargs("MSG=%s", msg_name)) msg_name = "msg.memh";
        if (!$value$plusargs("CTX=%s", ctx_name)) ctx_name = "ctx.memh";
        if (!$value$plusargs("CASE=%s", case_name)) case_name = "case";
        if (!$value$plusargs("PLEN=%d", plen)) plen = 2592;
        if (!$value$plusargs("SLEN=%d", slen)) slen = 4627;
        if (!$value$plusargs("MLEN=%d", mlen)) mlen = 0;
        if (!$value$plusargs("CLEN=%d", clen)) clen = 0;
        if (!$value$plusargs("EXPECT=%d", expect)) expect = 1;
        for (i = 0; i < 16384; i = i + 1) begin
            pk_data[i] = 8'd0;
            sig_data[i] = 8'd0;
            msg_data[i] = 8'd0;
        end
        for (i = 0; i < 512; i = i + 1) ctx_data[i] = 8'd0;
        $readmemh(pk_name, pk_data);
        $readmemh(sig_name, sig_data);
        $readmemh(msg_name, msg_data);
        $readmemh(ctx_name, ctx_data);
        repeat (4) @(posedge clk);
        @(negedge clk);
        rst = 0;
        // Zero-fill any bank whose published input is short, so the
        // tail the core reads is defined (see header).
        if (plen < 2592) for (i = 0; i < 2592; i = i + 1) send_byte(2'd0, 8'd0);
        if (slen < 4627) for (i = 0; i < 4627; i = i + 1) send_byte(2'd1, 8'd0);
        if (mlen < 256)  for (i = 0; i < 256; i = i + 1)  send_byte(2'd2, 8'd0);
        if (clen < 255)  for (i = 0; i < 255; i = i + 1)  send_byte(2'd3, 8'd0);
        // Reset the load counters only; the buffers keep the fill.
        @(negedge clk);
        load_clear = 1;
        @(negedge clk);
        load_clear = 0;
        // Drive exactly the published bytes on the port.
        for (i = 0; i < plen; i = i + 1) send_byte(2'd0, pk_data[i]);
        for (i = 0; i < slen; i = i + 1) send_byte(2'd1, sig_data[i]);
        for (i = 0; i < mlen; i = i + 1) send_byte(2'd2, msg_data[i]);
        for (i = 0; i < clen; i = i + 1) send_byte(2'd3, ctx_data[i]);
        @(negedge clk);
        msg_len = mlen[8:0];
        ctx_len = clen[7:0];
        // Dump the exact byte strings the mu computation will absorb.
        fmsg = $fopen("absorbed_msg.memh", "w");
        for (i = 0; i < mlen[8:0]; i = i + 1) begin
            if (i < 256) abyte = dut.msg_buf[i[8:0]];
            else abyte = 8'hxx;
            $fwrite(fmsg, "%h\n", abyte);
        end
        $fclose(fmsg);
        fctx = $fopen("absorbed_ctx.memh", "w");
        for (i = 0; i < clen[7:0]; i = i + 1) begin
            abyte = dut.ctx_buf[i[7:0]];
            $fwrite(fctx, "%h\n", abyte);
        end
        $fclose(fctx);
        start = 1;
        @(negedge clk);
        start = 0;
        while (!done) @(negedge clk);
        @(negedge clk);
        xfound = 0;
        for (i = 0; i < 64; i = i + 1) begin
            if (^dut.mu_buf[i] === 1'bx) xfound = 1;
            if (^dut.tr_buf[i] === 1'bx) xfound = 1;
        end
        if ((valid === 1'bx) || (valid === 1'bz) || ((valid === 1'b1) && xfound))
            $display("TBX XVERDICT case=%0s expect=%0d valid=%b", case_name, expect, valid);
        else if (valid == expect[0])
            $display("TBX PASS case=%0s expect=%0d got=%0d", case_name, expect, valid);
        else
            $display("TBX FAIL case=%0s expect=%0d got=%0d", case_name, expect, valid);
        $finish;
    end

    initial begin
        #20000000000;
        $display("TBX TIMEOUT case=%0s", case_name);
        $finish;
    end
endmodule
