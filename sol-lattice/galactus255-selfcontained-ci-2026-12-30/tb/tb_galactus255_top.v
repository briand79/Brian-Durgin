// Self-checking integration testbench: galactus255_top (register map, gate -> sequencer, ledger,
// red-team, Sol Lattice AEAD + envelope, zeroize readback). Phase 2: migrated from the phase-1
// op_chip/op_pin/auth_ok stand-in pins to the real operator token (SPI challenge-response,
// HSS/LMS), verified quorum votes and on-chip ChaCha20-Poly1305.
`timescale 1ns/1ps
module tb_galactus255_top;
`include "check.vh"
`include "top_harness.vh"
    integer n0, n1, j; reg [31:0] h_last [0:7]; reg ok;
    initial begin
        idle(3); rst=0; idle(3);
        rd(R_ID); check(rdv==32'h47323535, "ID register = 'G255'");
        rd(R_VER); check(rdv==32'h00020000, "VERSION = 2.0 (phase 2)");
        rd(R_NODE); check(rdv==250, "default node address 250 (Science band)");
        rd(R_STATUS); check(rdv[S_MESH] && !rdv[S_FROZEN] && !rdv[S_ALLSTOP] && !rdv[S_BUSY] && !sealed_o, "clean status at power-on (key store unsealed)");
        crypto_seal; rd(R_CR_STATUS);
        check(cres==0 && sealed_o && rdv[19], "key store sealed: Sol 0 anchor HSS/LMS signature verified, AEAD key loaded");
        wr(R_NODE, 0); rd(R_NODE); check(rdv==250, "node address 0 (Sol trust anchor) refused");
        cfg_unlock; check(cres==0, "operator token: cfg-unlock command authenticated");
        wr(R_NODE, 0); rd(R_NODE); n0=rdv;
        wr(R_NODE, 255); rd(R_NODE); n1=rdv;
        wr(R_NODE, 256); rd(R_NODE);
        check(n0==250 && n1==250 && rdv==250, "0, 255 (0xFF broadcast) and 256 refused even with operator unlock");
        wr(R_NODE, 77); rd(R_NODE); check(rdv==77, "valid address 77 accepted with authenticated operator unlock");
        cfg_unlock; wr(R_NODE, 250);
        wr(R_NODE, 33); rd(R_NODE); check(rdv==250, "second change without a fresh operator unlock refused (one-shot)");
        rd(R_STATUS); check(rdv[S_CFGREF], "cfg_refused sticky flag set");
        load_baseline;
        wr(R_IMEM_ADDR, 0); rd_late(R_IMEM_DATA); check(rdv==32'h1000_0300, "program loaded via bus, read back");
        rd(R_KEY_STATUS); check(rdv[0], "key memory loaded (non-zero)");
        // good path
        approve(8'd1); dac_clear;
        submit(8'd1, DECL, 0, 0, 8'd0, 16'h0001);
        check(rdv[31] && rdv[7:0]==0, "Eight Laws gate PASS for declared task with signed operator approval");
        wait_seq;
        check(dac_n[0]==4 && dac_bad==0, "sequencer ran granted task: 4 correct DAC samples on ch0");
        rd(R_SEQ_STATUS); check(!rdv[1], "sequencer finished without fault");
        submit(8'd1, DECL, 0, 0, 8'd0, 16'h0001);
        check(!rdv[31] && rdv[7:0]==8'h09, "operator approval is one-shot: resubmission refused");
        // critical / actuating task: quorum only from verified member signatures
        wr(R_TASK_Q, 11'h7FF); rd(R_TASK_Q); n0 = rdv; rd(R_STATUS);
        check(n0==0 && rdv[S_CFGREF], "host-written quorum vector ignored (votes must be signed)");
        dac_clear;
        open_round(1); for (j=1;j<=6;j=j+1) vote(j);
        rd(R_VOTES); check(rdv[10:0]==11'h03F && !rdv[20], "6 verified votes recorded (2 blocs)");
        approve(8'h10); submit(8'h10, 8'hA0, 1, 0, 8'd0, 16'h0001); idle(20);
        check(!rdv[31] && rdv[7:0]==8'h0A && dac_n[0]==0, "critical task with 6/11 verified votes refused; sequencer never started");
        vote(7); approve(8'h10); submit(8'h10, 8'hA0, 1, 0, 8'd0, 16'h0001); n0=rdv; wait_seq;
        check(n0[31] && dac_n[0]==4, "same critical task with 7/11 verified votes (3 blocs) runs");
        rd(R_VOTES); check(rdv[10:0]==0, "quorum round consumed by the grant");
        // Law 0 / 1
        dac_clear;
        submit(8'd3, DECL|8'h01, 1, 11'h7FF, 8'd0, 16'h0001); idle(20);
        check(!rdv[31] && rdv[7:0]==8'h01 && dac_n[0]==0, "Law 0 task denied (final)");
        submit(8'd3, DECL, 0, 0, 8'd0, 16'h0001); idle(20);
        check(!rdv[31] && rdv[7:0]==8'h03 && dac_n[0]==0, "Law 0 denial latched: clean resubmission still denied");
        submit(8'd4, DECL|8'h02, 0, 0, 8'd0, 16'h0001);
        check(!rdv[31] && rdv[7:0]==8'h02, "Law 1 task denied (final)");
        approve(8'd7);
        submit(8'd5, DECL, 0, 0, 8'd0, 16'h0001);
        check(!rdv[31] && rdv[7:0]==8'h09, "approval bound to task id: task 5 not approved by task-7 approval");
        // envelopes (ChaCha20-Poly1305 on chip)
        wr(R_NOW_S, 100000);
        send_pkt("t_ok", PL_t_ok);
        check(rdv[7:0]==8'h00, "AEAD Sol Lattice envelope to 250 decrypted, authenticated, accepted");
        send_pkt("t_ok", PL_t_ok); rd(R_AEAD_REF);
        check(rdv[31:16]==1, "replayed datagram refused by AEAD nonce check");
        send_pkt("t_dst0", PL_t_dst0);
        check(rdv[7:0]==8'h16, "envelope to reserved address 0 refused");
        rd(R_ENV_ACC); n0=rdv; rd(R_ENV_REF);
        check(n0==1 && rdv==1, "envelope accept/refuse counters (1/1)");
        // undeclared access -> freeze -> operator clear
        wr(8'hF0, 32'h1234); idle(4);
        rd(R_STATUS); check(rdv[S_FROZEN], "write to unmapped register = undeclared access -> frozen");
        submit(8'd6, DECL, 0, 0, 8'd0, 16'h0001);
        check(!rdv[31] && rdv[7:0]==8'h0B, "frozen: task refused");
        ctrl(2); rd(R_STATUS); check(rdv[S_FROZEN], "host CTRL freeze-clear bit has no effect");
        tok_pin = 64'h3939393939393939; op_auth(32'h1); tok_pin = TB_PIN; rd(R_STATUS);
        check(cres==4 && rdv[S_FROZEN], "freeze clear with wrong PIN refused");
        clear_freeze; rd(R_STATUS); check(cres==0 && !rdv[S_FROZEN], "freeze cleared by signed operator-token command");
        // tamper -> all-stop + zeroize, verified by readback
        @(negedge clk) mesh=0; idle(10);
        rd(R_STATUS); check(rdv[S_ALLSTOP] && rdv[S_ZEROIZED] && !rdv[S_MESH], "tamper-mesh break: ALL-STOP + ZEROIZE");
        idle(300); cr_wait;
        zeroize_readback; rd(R_CR_STATUS);
        check(zr_bad==0 && rdv[17] && rdv[18] && !sealed_o && !rdv[19], "zeroize verified: imem, waveforms, key words, 8 KB crypto RAM readback, keys cleared");
        load_imem(0, 32'h1000_0300); wr(R_IMEM_ADDR,0); rd_late(8'h19);
        check(rdv==0, "program write refused during all-stop");
        @(negedge clk) mesh=1; idle(4);
        op_auth(32'h2); rd(R_STATUS);
        check(cres==1 && rdv[S_ALLSTOP], "all-stop clear refused while key store is zeroized");
        crypto_seal; open_round(2); for (j=1;j<=6;j=j+1) vote(j);
        op_auth(32'h2); rd(R_STATUS);
        check(cres==0 && rdv[S_ALLSTOP], "all-stop clear with operator + only 6/11 verified votes refused");
        vote(7); op_auth(32'h2); rd(R_STATUS);
        check(!rdv[S_ALLSTOP] && !rdv[S_FROZEN], "all-stop cleared: re-provisioned key store + operator + 7/11 verified votes");
        load_baseline; dac_clear;
        approve(8'd7); submit(8'd7, DECL, 0, 0, 8'd0, 16'h0001); wait_seq;
        check(dac_n[0]==4 && dac_bad==0, "after reload, legitimate work runs normally");
        // heartbeat withdrawal through the top
        for (j=0;j<20;j=j+1) begin @(negedge clk) hbt=1; @(negedge clk) hbt=0; end
        idle(2); rd(R_HB_STATUS); check(rdv[8] && rdv[7:0]==20, "20 missed heartbeats: route withdrawn");
        ctrl(8); rd(R_HB_STATUS); check(rdv[8], "re-enrolment without operator unlock refused");
        cfg_unlock; ctrl(8); rd(R_HB_STATUS); check(!rdv[8], "re-enrolment with authenticated operator unlock");
        // verdict back-pressure
        wr(R_RT_RATE, 16'hFFFF);
        for (j=0;j<40;j=j+1) begin @(negedge clk); bus_we=1; bus_addr=R_TASK_SUBMIT; bus_wdata=1; end
        @(negedge clk); bus_we=0; bus_addr=0;
        rd(8'h14); n0=rdv; rd(R_STATUS);
        check(n0>0 && rdv[14], "submission burst: excess submissions held off by ledger back-pressure (counted)");
        wr(R_RT_RATE, 64);
        // ledger
        ledger_settle; idle(3000);
        rd(R_LG_STATUS); check(rdv[31:17]==0, "no ledger events dropped");
        ledger_verify; rd(R_LG_STATUS); check(rdv[4], "hardware ledger verify: chain intact");
        ledger_census;
        rd(R_GATE_PASS); n0=rdv; rd(R_GATE_DENY); n1=rdv;
        check(lg_types[1]==n0+n1, "every gate verdict recorded in the ledger");
        rd(R_RT_COUNT);
        check(lg_types[2]==rdv, "every red-team alert recorded in the ledger");
        check(lg_types[3]==2 && lg_types[4]==1 && lg_types[5]>=3, "envelope verdicts, route withdrawal, sequencer events recorded");
        check(lg_types[6]==n_crcmd+1 && lg_types[7]==1, "every crypto/operator command (+ zeroize) and AEAD refusal recorded");
        rd(R_LG_COUNT); n0=rdv; wr(R_LG_RD_IDX, n0-1); ok=1;
        for (j=0;j<8;j=j+1) begin rd_late(R_LG_HASH0+j); h_last[j]=rdv; rd(R_LG_TIP0+j); if (rdv!=h_last[j]) ok=0; end
        check(ok, "ledger tip registers == last stored record hash");
        $display("  ledger records=%0d (gate %0d, alert %0d, env %0d, route %0d, seq %0d, crypto %0d, aead %0d); token sessions %0d",
                 n0, lg_types[1], lg_types[2], lg_types[3], lg_types[4], lg_types[5], lg_types[6], lg_types[7], tok_sess);
        $display("RESULT tb_galactus255_top pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
