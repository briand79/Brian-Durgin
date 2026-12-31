// Self-checking testbench: sol_lattice_envelope (G255 framing, addresses, TTL, replay, T-11 heartbeat).
`timescale 1ns/1ps
module tb_sol_lattice_envelope;
`include "check.vh"
`include "env_pkt.vh"
    reg clk=0, rst=1; always #5 clk=~clk;
    reg rxv=0, rxl=0, auth=0, req_aead=1, allstop=0, hbt=0, hbp=0, reen=0;
    reg [7:0] rxd=0, myaddr=8'd250, peer=8'd1; reg [31:0] now=32'd100000;
    wire vv, deliver, astop, withdrawn, wev; wire [7:0] code, vsrc, vdst, veff, missed; wire [31:0] vseq, nacc, nref;
    sol_lattice_envelope dut(.clk(clk),.rst(rst),.rx_valid(rxv),.rx_data(rxd),.rx_last(rxl),.auth_ok(auth),
        .my_addr(myaddr),.now_s(now),.require_aead(req_aead),.all_stop(allstop),.verdict_valid(vv),
        .verdict_code(code),.verdict_src(vsrc),.verdict_dst(vdst),.verdict_seq(vseq),.verdict_effects(veff),
        .deliver(deliver),.allstop_req(astop),.accept_count(nacc),.refuse_count(nref),.hb_tick(hbt),
        .hb_proof(hbp),.hb_peer(peer),.reenroll(reen),.hb_missed(missed),.route_withdrawn(withdrawn),
        .withdraw_event(wev));
    reg [7:0] last_code; reg last_deliver, last_astop; integer nwev = 0;
    always @(posedge clk) begin #1; if (vv) begin last_code = code; last_deliver = deliver; last_astop = astop; end
        if (wev) nwev = nwev + 1; end
    task send(input a);
        integer j;
    begin
        last_code = 8'hEE; last_deliver = 0; last_astop = 0;
        for (j=0;j<pkt_len;j=j+1) begin
            @(negedge clk); rxv=1; rxd=pkt[j]; rxl=(j==pkt_len-1); auth=a;
        end
        @(negedge clk); rxv=0; rxl=0; auth=0;
        repeat(3) @(negedge clk);
    end
    endtask
    localparam MG = 32'h47323535, AEAD = 8'h01, HB = 8'h02, DECL = 8'h80;
    // good envelope helper
    task good(input [7:0] src, input [7:0] dst, input [31:0] seq, input [31:0] nonce);
    begin build_pkt(MG,1,AEAD,0,src,dst,seq,nonce,16'd30,now,DECL,8,0); send(1); end
    endtask
    integer i, acc0, ref0;
    initial begin
        repeat(3) @(negedge clk); rst=0; repeat(2) @(negedge clk);
        good(8'd20, 8'd250, 1, 32'hA0000001);
        check(last_code==8'h00 && last_deliver, "good G255 envelope to node 250: ACCEPT + deliver");
        good(8'd20, 8'd250, 1, 32'hA0000001);
        check(last_code==8'h1B && !last_deliver, "exact replay: refused on first re-presentation (nonce)");
        good(8'd20, 8'd250, 1, 32'hA0000002);
        check(last_code==8'h1C, "same sequence, fresh nonce: refused (sequence replay)");
        good(8'd20, 8'd250, 0, 32'hA0000003);
        check(last_code==8'h1C, "lower sequence: refused");
        good(8'd20, 8'd250, 2, 32'hA0000004);
        check(last_code==8'h00, "strictly increasing sequence 2: ACCEPT");
        good(8'd21, 8'd250, 1, 32'hA0000005);
        check(last_code==8'h00, "per-source sequence state (src 21 seq 1 accepted)");
        build_pkt(32'h47323536,1,AEAD,0,20,250,3,32'hB1,30,now,DECL,8,0); send(1);
        check(last_code==8'h10, "bad magic (G256): refused");
        build_pkt(MG,2,AEAD,0,20,250,3,32'hB2,30,now,DECL,8,0); send(1);
        check(last_code==8'h11, "unsupported version 2: refused");
        build_pkt(MG,1,AEAD|8'h40,0,20,250,3,32'hB3,30,now,DECL,8,0); send(1);
        check(last_code==8'h12, "reserved flag bit set: refused");
        build_pkt(MG,1,AEAD,16'h0001,20,250,3,32'hB4,30,now,DECL,8,0); send(1);
        check(last_code==8'h12, "reserved header field non-zero: refused");
        build_pkt(MG,1,AEAD,0,20,250,3,32'hB5,30,now,DECL,8,4); send(1);
        check(last_code==8'h13, "payload_len field mismatch: refused");
        build_pkt(MG,1,AEAD,0,20,250,3,32'hB6,30,now,DECL,0,0); pkt_len=20; send(1);
        check(last_code==8'h13, "runt datagram (20 B): refused");
        build_pkt(MG,1,AEAD,0,20,250,3,32'hB7,30,now,DECL,1460,0); pkt_len=1489; send(1);
        check(last_code==8'h13, "oversize datagram (1489 B > 1472): refused");
        build_pkt(MG,1,AEAD,0,20,250,3,32'hB8,30,now,DECL,1443,0); send(1);
        check(last_code==8'h00 && pkt_len==1472, "max-size 1472 B datagram: ACCEPT");
        build_pkt(MG,1,8'h00,0,20,250,4,32'hB9,30,now,DECL,8,0); send(1);
        check(last_code==8'h14, "plaintext on AEAD link: refused");
        build_pkt(MG,1,AEAD,0,8'd0,250,4,32'hBA,30,now,DECL,8,0); send(1);
        check(last_code==8'h15, "src 0 (Sol trust anchor, never routable): refused");
        build_pkt(MG,1,AEAD,0,8'hFF,250,4,32'hBB,30,now,DECL,8,0); send(1);
        check(last_code==8'h00 && last_deliver && !last_astop, "src 0xFF (node 255 Science, A101) to node 250: ACCEPT + deliver, no all-stop");
        build_pkt(MG,1,AEAD,0,20,8'd0,4,32'hBC,30,now,DECL,8,0); send(1);
        check(last_code==8'h16, "dst 0 (Sol trust anchor): refused");
        ref0 = nref;
        build_pkt(MG,1,AEAD,0,20,8'd17,4,32'hBD,30,now,DECL,8,0); send(1);
        check(last_code==8'h02 && !last_deliver && nref==ref0, "dst 17 (another node): not delivered here, not counted as refusal");
        build_pkt(MG,1,AEAD,0,20,250,4,32'hBE,30,now,DECL,8,0); send(0);
        check(last_code==8'h17, "signature/AEAD authentication failure: refused");
        build_pkt(MG,1,AEAD,0,20,250,4,32'hBF,16'd0,now,DECL,8,0); send(1);
        check(last_code==8'h18, "TTL 0 s: refused");
        build_pkt(MG,1,AEAD,0,20,250,4,32'hC0,16'd301,now,DECL,8,0); send(1);
        check(last_code==8'h18, "TTL 301 s (> 300): refused");
        build_pkt(MG,1,AEAD,0,20,250,4,32'hC1,16'd30,now-100,DECL,8,0); send(1);
        check(last_code==8'h19, "expired envelope (issued now-100, TTL 30): refused");
        build_pkt(MG,1,AEAD,0,20,250,4,32'hC2,16'd30,now+10,DECL,8,0); send(1);
        check(last_code==8'h1A, "future-dated envelope (> 5 s skew): refused");
        build_pkt(MG,1,AEAD,0,20,250,4,32'hC3,16'd300,now+5,DECL,8,0); send(1);
        check(last_code==8'h00, "TTL 300 s, +5 s skew boundary: ACCEPT");
        build_pkt(MG,1,AEAD,0,20,250,5,32'hC4,30,now,DECL|8'h01,8,0); send(1);
        check(last_code==8'h1D, "declared effects Law 0: refused by envelope gate");
        build_pkt(MG,1,AEAD,0,20,250,5,32'hC5,30,now,8'h00,8,0); send(1);
        check(last_code==8'h20, "missing Eight Laws declaration: refused");
        build_pkt(MG,1,AEAD,0,30,8'hFF,1,32'hC6,30,now,DECL,0,0); send(0);
        check(last_code==8'h02 && !last_astop && !last_deliver, "unauthenticated dst 0xFF (node 255 Science, A101) at node 250: not for us, no all-stop");
        build_pkt(MG,1,AEAD,0,30,8'hFF,1,32'hC7,30,now,DECL,0,0); send(1);
        check(last_code==8'h02 && !last_astop && !last_deliver, "authenticated dst 0xFF (node 255 Science, A101) at node 250: not for us, no all-stop");
        build_pkt(MG,1,AEAD|8'h04,0,30,250,1,32'hD6,30,now,DECL,0,0); send(0);
        check(last_code==8'h17 && !last_astop, "unauthenticated flag bit 2 ALL_STOP: refused (no spurious stop)");
        build_pkt(MG,1,AEAD|8'h04,0,30,250,1,32'hD7,30,now,DECL,0,0); send(1);
        check(last_code==8'h01 && last_astop && !last_deliver, "authenticated flag bit 2 ALL_STOP: ALL-STOP request raised");
        allstop=1;
        good(8'd20, 8'd250, 6, 32'hC8);
        check(last_code==8'h1F, "while all-stop active: deliveries refused");
        allstop=0;
        // heartbeat T-11
        for (i=0;i<19;i=i+1) begin @(negedge clk) hbt=1; @(negedge clk) hbt=0; end
        check(missed==19 && !withdrawn, "19 consecutive missed heartbeats: route still up");
        @(negedge clk) hbt=1; @(negedge clk) hbt=0; @(negedge clk);
        check(missed==20 && withdrawn && nwev==1, "20th consecutive miss: route WITHDRAWN (T-11)");
        good(8'd20, 8'd250, 7, 32'hC9);
        check(last_code==8'h1E, "route withdrawn: data envelopes refused");
        @(negedge clk) reen=1; @(negedge clk) reen=0;
        check(!withdrawn && missed==0, "operator re-enrolment restores the route");
        for (i=0;i<30;i=i+1) begin
            build_pkt(MG,1,AEAD|HB,0,8'd1,250,100+i,32'hD000+i,30,now,DECL,0,0); send(1);
            @(negedge clk) hbt=1; @(negedge clk) hbt=0;
        end
        check(missed==0 && !withdrawn, "30 periods with signed heartbeats from gateway peer 1: no misses");
        for (i=0;i<20;i=i+1) begin
            build_pkt(MG,1,AEAD|HB,0,8'd99,250,200+i,32'hE000+i,30,now,DECL,0,0); send(1);
            @(negedge clk) hbt=1; @(negedge clk) hbt=0;
        end
        check(withdrawn && nwev==2, "heartbeats from a non-peer node do not count: withdrawn at 20");
        for (i=0;i<5;i=i+1) begin @(negedge clk) hbp=1; @(negedge clk) hbp=0; @(negedge clk) hbt=1; @(negedge clk) hbt=0; end
        check(withdrawn, "withdrawal is sticky until operator re-enrolment");
        $display("  accepted=%0d refused=%0d", nacc, nref);
        $display("RESULT tb_sol_lattice_envelope pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
