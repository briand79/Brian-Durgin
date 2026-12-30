`timescale 1ns/1ps
// KAT bench: RFC 8439 §2.3.2 ChaCha20 block, §2.5.2 Poly1305, §2.8.2 AEAD and Appendix A.5
// AEAD decryption, through chacha20_core / poly1305_core / aead_chacha20_poly1305 RTL. Plus
// random vectors produced by the 'cryptography' library, and tamper / wrong-key refusals.
module tb_chacha20_poly1305;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
`include "rfc8439_vectors.vh"
    integer pass = 0, fail = 0, i, cyc, nmsg, nct, naad;
    task chk(input c, input [8*64-1:0] name);
    begin if (c === 1'b1) begin pass = pass + 1; $display("PASS %0s", name); end
          else begin fail = fail + 1; $display("FAIL %0s", name); end end
    endtask
    // ---- ChaCha20 block ----
    reg cs = 0; reg [255:0] ck = 0; reg [31:0] cctr = 0; reg [95:0] cn = 0; wire cd, cb; wire [511:0] co;
    chacha20_core u_cc(.clk(clk),.rst(rst),.start(cs),.key(ck),.counter(cctr),.nonce(cn),.done(cd),.block_out(co),.busy(cb));
    // ---- Poly1305 ----
    reg pi = 0, pa = 0, pf = 0; reg [255:0] pkey = 0; reg [127:0] pb = 0; reg [4:0] pl = 0;
    wire pr, ptv; wire [127:0] ptag;
    poly1305_core u_p(.clk(clk),.rst(rst),.init(pi),.key(pkey),.absorb(pa),.blk(pb),.blk_len(pl),.finish(pf),
                      .ready(pr),.tag_valid(ptv),.tag(ptag));
    reg [7:0] msg [0:1023];
    task run_poly(input [8*24-1:0] name, input [127:0] exp);
        integer off, n, j;
    begin
        @(negedge clk); pi = 1; @(negedge clk); pi = 0;
        for (off = 0; off < nmsg; off = off + 16) begin
            n = (nmsg - off > 16) ? 16 : nmsg - off; pb = 0;
            for (j = 0; j < n; j = j + 1) pb[8*j +: 8] = msg[off + j];
            pl = n; while (!pr) @(negedge clk); pa = 1; @(negedge clk); pa = 0; @(negedge clk);
        end
        while (!pr) @(negedge clk); pf = 1; @(negedge clk); pf = 0;
        cyc = 0; while (!ptv && cyc < 1000) begin @(negedge clk); cyc = cyc + 1; end
        chk(ptv && ptag === exp, {"poly1305 ", name});
        if (ptag !== exp) $display("  got %h exp %h", ptag, exp);
    end
    endtask
    // ---- AEAD engine with a 2 KB buffer ----
    reg as = 0; reg [255:0] akey = 0; reg [95:0] anonce = 0; reg [127:0] atag = 0;
    wire [10:0] ba; wire [7:0] bwd; wire bwe, abusy, adone, aok; wire [127:0] atc;
    reg [7:0] bufm [0:2047]; reg [7:0] brd;
    always @(posedge clk) begin if (bwe) bufm[ba] <= bwd; brd <= bufm[ba]; end
    aead_chacha20_poly1305 u_a(.clk(clk),.rst(rst),.start(as),.key(akey),.nonce(anonce),.aad_off(11'd0),
        .aad_len(naad[4:0]),.ct_off(11'd16),.ct_len(nct[10:0]),.tag_in(atag),.buf_addr(ba),.buf_rdata(brd),
        .buf_we(bwe),.buf_wdata(bwd),.busy(abusy),.done(adone),.tag_ok(aok),.tag_calc(atc));
    reg [7:0] aadm [0:15]; reg [7:0] ctm [0:511]; reg [7:0] ptm [0:511];
    reg okp, untouched;
    task run_aead(input [8*24-1:0] name, input expect_ok);
    begin
        for (i = 0; i < 16; i = i + 1) bufm[i] = (i < naad) ? aadm[i] : 8'h00;
        for (i = 0; i < nct; i = i + 1) bufm[16 + i] = ctm[i];
        @(negedge clk); as = 1; @(negedge clk); as = 0;
        cyc = 0; while (!adone && cyc < 400000) begin @(negedge clk); cyc = cyc + 1; end
        okp = 1; untouched = 1;
        for (i = 0; i < nct; i = i + 1) begin
            if (bufm[16 + i] !== ptm[i]) okp = 0;
            if (bufm[16 + i] !== ctm[i]) untouched = 0;
        end
        if (expect_ok) chk(adone && aok && okp, {"aead decrypt ", name});
        else chk(adone && !aok && (untouched || nct == 0), {"aead refuse ", name});
        if (expect_ok && !(aok && okp)) $display("  tag_calc %h exp %h", atc, atag);
    end
    endtask
    task load_rfc(input which);
    begin
        if (which == 0) begin
            akey = A1_KEY; anonce = A1_NONCE; atag = A1_TAG; nct = A1_CT_LEN; naad = A1_AAD_LEN;
            for (i = 0; i < naad; i = i + 1) aadm[i] = A1_AAD[8*i +: 8];
            for (i = 0; i < nct; i = i + 1) begin ctm[i] = A1_CT[8*i +: 8]; ptm[i] = A1_PT[8*i +: 8]; end
        end else begin
            akey = A2_KEY; anonce = A2_NONCE; atag = A2_TAG; nct = A2_CT_LEN; naad = A2_AAD_LEN;
            for (i = 0; i < naad; i = i + 1) aadm[i] = A2_AAD[8*i +: 8];
            for (i = 0; i < nct; i = i + 1) begin ctm[i] = A2_CT[8*i +: 8]; ptm[i] = A2_PT[8*i +: 8]; end
        end
    end
    endtask
    initial begin
        repeat (3) @(negedge clk); rst = 0;
        // RFC 8439 §2.3.2
        ck = BLK_KEY; cn = BLK_NONCE; cctr = 1; @(negedge clk); cs = 1; @(negedge clk); cs = 0;
        cyc = 0; while (!cd && cyc < 200) begin @(negedge clk); cyc = cyc + 1; end
        chk(cd && co === BLK_OUT, "chacha20 RFC8439 2.3.2 block");
        $display("  chacha20 block latency %0d cycles", cyc + 1);
        // RFC 8439 §2.5.2
        pkey = POLY_KEY; nmsg = POLY_MLEN; for (i = 0; i < nmsg; i = i + 1) msg[i] = POLY_MSG[8*i +: 8];
        run_poly("RFC8439 2.5.2", POLY_TAG);
`include "poly_extra_vectors.vh"
        // RFC 8439 §2.8.2 and A.5
        load_rfc(0); run_aead("RFC8439 2.8.2", 1);
        $display("  aead 114-byte decrypt latency %0d cycles", cyc);
        load_rfc(1); run_aead("RFC8439 A.5", 1);
        // tamper / wrong key refusals (plaintext must not be released)
        load_rfc(0); atag[0] = ~atag[0]; run_aead("tag bit flipped", 0);
        load_rfc(0); ctm[5] = ctm[5] ^ 8'h01; run_aead("ciphertext byte flipped", 0);
        load_rfc(0); aadm[0] = aadm[0] ^ 8'h80; run_aead("AAD byte flipped", 0);
        load_rfc(0); akey[7] = ~akey[7]; run_aead("wrong key", 0);
        load_rfc(0); anonce[95] = ~anonce[95]; run_aead("wrong nonce", 0);
`include "aead_extra_vectors.vh"
        $display("RESULT tb_chacha20_poly1305 pass=%0d fail=%0d", pass, fail);
        $finish;
    end
endmodule
