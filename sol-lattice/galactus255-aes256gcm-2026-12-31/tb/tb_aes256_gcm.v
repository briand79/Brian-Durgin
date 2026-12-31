`timescale 1ns/1ps
// KAT bench for aead_aes256_gcm against the published AES-256 GCM test cases
// 13-16 (McGrew and Viega, The Galois/Counter Mode of Operation, the same
// vectors quoted by the Go standard library test source), cross-checked against
// the repository C reference aes_gcm.c compiled locally (OpenSSL EVP).
// Encrypt and decrypt paths are both exercised; tamper cases must be refused
// with the data region zeroed, matching the C reference behaviour.
module tb_aes256_gcm;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
    integer pass = 0, fail = 0, i, cyc;
    task chk(input c, input [8*64-1:0] name);
    begin if (c === 1'b1) begin pass = pass + 1; $display("PASS %0s", name); end
          else begin fail = fail + 1; $display("FAIL %0s", name); end end
    endtask

    reg [7:0] bufm [0:2047];
    reg start = 0, enc = 0;
    reg [255:0] key = 0; reg [95:0] iv = 0; reg [127:0] tagin = 0;
    reg [10:0] naad = 0, ndata = 0;
    wire [10:0] ba; wire [7:0] bwd; wire bwe, bsy, dn, tok; wire [127:0] tcalc;
    reg [7:0] brd;
    always @* brd = bufm[ba];
    always @(posedge clk) if (bwe) bufm[ba] <= bwd;
    aead_aes256_gcm u(.clk(clk),.rst(rst),.start(start),.encrypt(enc),.key(key),.iv(iv),
        .aad_off(11'd0),.aad_len(naad),.data_off(11'd64),.data_len(ndata),.tag_in(tagin),
        .buf_addr(ba),.buf_rdata(brd),.buf_we(bwe),.buf_wdata(bwd),
        .busy(bsy),.done(dn),.tag_ok(tok),.tag_calc(tcalc));

    reg [7:0] aadm [0:63]; reg [7:0] ptm [0:127]; reg [7:0] ctm [0:127];
    reg [127:0] exptag;
    reg okp, zeroed;
    task run_enc(input [8*40-1:0] name);
    begin
        for (i = 0; i < 2048; i = i + 1) bufm[i] = 8'h00;
        for (i = 0; i < naad; i = i + 1) bufm[i] = aadm[i];
        for (i = 0; i < ndata; i = i + 1) bufm[64 + i] = ptm[i];
        enc = 1; tagin = 128'd0;
        @(negedge clk); start = 1; @(negedge clk); start = 0;
        cyc = 0; while (!dn && cyc < 200000) begin @(negedge clk); cyc = cyc + 1; end
        okp = 1;
        for (i = 0; i < ndata; i = i + 1) if (bufm[64 + i] !== ctm[i]) okp = 0;
        chk(dn && tok && okp && (tcalc === exptag), {"gcm encrypt ", name});
        if (!(tok && okp && (tcalc === exptag))) $display("  tag got %h exp %h okp %b tok %b", tcalc, exptag, okp, tok);
    end
    endtask
    task run_dec(input [8*40-1:0] name, input expect_ok);
    begin
        for (i = 0; i < 2048; i = i + 1) bufm[i] = 8'h00;
        for (i = 0; i < naad; i = i + 1) bufm[i] = aadm[i];
        for (i = 0; i < ndata; i = i + 1) bufm[64 + i] = ctm[i];
        enc = 0; tagin = exptag;
        @(negedge clk); start = 1; @(negedge clk); start = 0;
        cyc = 0; while (!dn && cyc < 200000) begin @(negedge clk); cyc = cyc + 1; end
        okp = 1; zeroed = 1;
        for (i = 0; i < ndata; i = i + 1) begin
            if (bufm[64 + i] !== ptm[i]) okp = 0;
            if (bufm[64 + i] !== 8'h00) zeroed = 0;
        end
        if (expect_ok) chk(dn && tok && okp, {"gcm decrypt ", name});
        else chk(dn && !tok && (zeroed || ndata == 0), {"gcm refuse ", name});
        if (expect_ok && !(tok && okp)) $display("  tag got %h exp %h okp %b tok %b", tcalc, exptag, okp, tok);
    end
    endtask

    localparam [511:0] PT15 = 512'hd9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a721c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b391aafd255;
    localparam [511:0] CT15 = 512'h522dc1f099567d07f47f37a32a84427d643a8cdcbfe5c0c97598a2bd2555d1aa8cb08e48590dbb3da7b08b1056828838c5f61e6393ba7a0abcc9f662898015ad;
    localparam [479:0] CT16 = 480'h522dc1f099567d07f47f37a32a84427d643a8cdcbfe5c0c97598a2bd2555d1aa8cb08e48590dbb3da7b08b1056828838c5f61e6393ba7a0abcc9f662;
    localparam [127:0] CT14 = 128'hcea7403d4d606b6e074ec5d3baf39d18;
    localparam [255:0] K1516 = 256'hfeffe9928665731c6d6a8f9467308308feffe9928665731c6d6a8f9467308308;
    localparam [95:0] IV1516 = 96'hcafebabefacedbaddecaf888;
    localparam [159:0] AAD16 = 160'hfeedfacedeadbeeffeedfacedeadbeefabaddad2;

    task load13; begin
        key = 0; iv = 0; naad = 0; ndata = 0; exptag = 128'h530f8afbc74536b9a963b4f1c4cb738b;
    end endtask
    task load14; begin
        key = 0; iv = 0; naad = 0; ndata = 16; exptag = 128'hd0d1c8a799996bf0265b98b5d48ab919;
        for (i = 0; i < 16; i = i + 1) begin ptm[i] = 8'h00; ctm[i] = CT14[127-8*i -: 8]; end
    end endtask
    task load15; begin
        key = K1516; iv = IV1516; naad = 0; ndata = 64; exptag = 128'hb094dac5d93471bdec1a502270e3cc6c;
        for (i = 0; i < 64; i = i + 1) begin ptm[i] = PT15[511-8*i -: 8]; ctm[i] = CT15[511-8*i -: 8]; end
    end endtask
    task load16; begin
        key = K1516; iv = IV1516; naad = 20; ndata = 60; exptag = 128'h76fc6ece0f4e1768cddf8853bb2d551b;
        for (i = 0; i < 20; i = i + 1) aadm[i] = AAD16[159-8*i -: 8];
        for (i = 0; i < 60; i = i + 1) begin ptm[i] = PT15[511-8*i -: 8]; ctm[i] = CT16[479-8*i -: 8]; end
    end endtask

    initial begin
        repeat (3) @(negedge clk); rst = 0;
        load13; run_enc("case13 empty"); load13; run_dec("case13 empty", 1);
        load14; run_enc("case14 one zero block"); load14; run_dec("case14 one zero block", 1);
        load15; run_enc("case15 64 byte no aad"); load15; run_dec("case15 64 byte no aad", 1);
        load16; run_enc("case16 60 byte 20 aad"); load16; run_dec("case16 60 byte 20 aad", 1);
        load16; exptag[0] = ~exptag[0]; run_dec("case16 tag bit flipped", 0);
        load16; ctm[5] = ctm[5] ^ 8'h01; run_dec("case16 ciphertext byte flipped", 0);
        load16; aadm[0] = aadm[0] ^ 8'h80; run_dec("case16 aad byte flipped", 0);
        load15; key[7] = ~key[7]; run_dec("case15 wrong key", 0);
        load15; iv[95] = ~iv[95]; run_dec("case15 wrong iv", 0);
        $display("RESULT tb_aes256_gcm pass=%0d fail=%0d", pass, fail);
        if (fail == 0) $display("TB_AES256_GCM PASS"); else $display("TB_AES256_GCM FAIL");
        $finish;
    end
endmodule
