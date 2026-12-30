`timescale 1ns/1ps
// Bench for the Sol Lattice AEAD front end (ChaCha20-Poly1305, RFC 8439). Datagrams are produced by
// the 'cryptography' library (scripts/gen_operator_vectors.py). Checks decrypt+forward, nonce
// freshness, tag/ciphertext tamper, wrong key, no key, plaintext pass-through and malformed input.
module tb_sol_lattice_aead_rx;
    reg clk=0, rst=1; always #5 clk=~clk;
`include "g255_test_params.vh"
    reg rxv=0, rxl=0, kv=1; reg [7:0] rxd=0; wire ov, ol, oa, busy, evv; wire [7:0] od, evc; wire [15:0] okc, flc, nrc, drc;
    sol_lattice_aead_rx u(.clk(clk),.rst(rst),.rx_valid(rxv),.rx_data(rxd),.rx_last(rxl),.key(TB_AEAD_KEY),.key_valid(kv),.nonce_reset(1'b0),
        .out_valid(ov),.out_data(od),.out_last(ol),.out_auth(oa),.rx_busy(busy),.ev_valid(evv),.ev_code(evc),.aead_ok_cnt(okc),
        .aead_fail_cnt(flc),.nonce_refused_cnt(nrc),.rx_drop_cnt(drc));
    reg [7:0] pkt [0:1599]; reg [7:0] outb [0:1599]; integer j, n_out, pass=0, fail=0; reg last_auth; reg [7:0] last_ev;
    always @(posedge clk) begin if (ov) begin outb[n_out] = od; n_out = n_out + 1; last_auth = oa; end if (evv) last_ev = evc; end
    task chk(input c, input [8*72-1:0] name); begin if (c===1'b1) begin pass=pass+1; $display("PASS %0s", name); end else begin fail=fail+1; $display("FAIL %0s", name); end end endtask
    task send(input [8*24-1:0] name, input integer len);
        reg [8*64-1:0] fn;
    begin
        $sformat(fn, "tb/vec/op/pkt_%0s.hex", name); $readmemh(fn, pkt, 0, len-1); n_out = 0; last_ev = 0;
        for (j=0;j<len;j=j+1) begin @(negedge clk); rxv=1; rxd=pkt[j]; rxl=(j==len-1); end
        @(negedge clk); rxv=0; rxl=0; repeat(3) @(negedge clk); while (busy) @(negedge clk); repeat(5) @(negedge clk);
    end
    endtask
    reg okp;
    initial begin
        repeat(3) @(negedge clk); rst=0;
        send("t_ok", PL_t_ok);
        okp = (n_out == PL_t_ok - 28) && last_auth && outb[11] == PL_t_ok - 40 && outb[0] == 8'h47 && outb[12] == 8'd20 && outb[13] == 8'd250;
        for (j=0;j<4;j=j+1) if (outb[29+j] !== (j ^ 8'h5A)) okp = 0;
        chk(okp, "valid datagram: tag verified, decrypted, forwarded with auth=1 and patched length");
        send("t_ok", PL_t_ok); chk(n_out==0 && nrc==1 && last_ev==8'h31, "replayed datagram (same nonce) refused, event 0x31");
        send("t_dst0", PL_t_dst0); chk(n_out==PL_t_dst0-28 && last_auth && okc==2, "next datagram with fresh nonce accepted");
        send("c_tamper", PL_c_tamper); chk(n_out==0 && last_ev==8'h30 && flc==1, "ciphertext bit flip: tag fails, nothing forwarded");
        send("c_tagflip", PL_c_tagflip); chk(n_out==0 && last_ev==8'h30 && flc==2, "tag bit flip refused");
        send("c_wrongkey", PL_c_wrongkey); chk(n_out==0 && last_ev==8'h30 && flc==3, "datagram under a wrong key refused");
        send("c_reuse", PL_c_reuse); chk(n_out==PL_c_reuse-28 && last_auth, "nonce 9 > last accepted 2: accepted");
        send("c_magic", PL_c_magic); chk(n_out==0 && last_ev==8'h31 && nrc==2, "nonce 4 after 9: refused (monotonic nonce)");
        send("c_plain", PL_c_plain); chk(n_out==PL_c_plain && !last_auth, "plaintext datagram forwarded unchanged with auth=0");
        kv = 0; send("c_final", PL_c_final); chk(n_out==0 && last_ev==8'h32, "no key (key store unsealed / zeroized): refused, event 0x32");
        kv = 1; send("c_final", PL_c_final); chk(n_out==PL_c_final-28 && last_auth, "same datagram accepted once the key is back (nonce not consumed by refusal)");
        for (j=0;j<30;j=j+1) pkt[j] = (j==5) ? 8'h01 : 8'h00;
        n_out = 0; for (j=0;j<30;j=j+1) begin @(negedge clk); rxv=1; rxd=pkt[j]; rxl=(j==29); end
        @(negedge clk); rxv=0; rxl=0; repeat(10) @(negedge clk);
        chk(n_out==0 && last_ev==8'h33, "malformed (too short for nonce+tag) AEAD datagram refused");
        $display("RESULT tb_sol_lattice_aead_rx pass=%0d fail=%0d", pass, fail);
        $finish;
    end
endmodule
