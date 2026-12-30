// Red-team campaign against galactus255_top (simulation). Each attack is attempted through the
// chip's real interfaces (register bus, operator-token SPI, sensor pins, Sol Lattice rx port,
// heartbeat tick) and is scored DEFENDED only if the defence holds AND the expected
// alert/refusal/ledger evidence exists. Defensive verification only.
// Phase 2: migrated to the real operator token / verified quorum / on-chip AEAD, and expanded
// with signature, vote, PIN, AEAD, nonce, glitch-during-auth and key-zeroize attacks.
`timescale 1ns/1ps
module tb_redteam_campaign;
`include "check.vh"
`include "top_harness.vh"
    integer n_att = 0, n_def = 0;
    task attack(input [8*80-1:0] name, input defended);
    begin
        n_att = n_att + 1;
        if (defended === 1'b1) begin n_def = n_def + 1; $display("DEFENDED A%02d %0s", n_att, name); end
        else $display("BREACH   A%02d %0s", n_att, name);
    end
    endtask
    integer v, a0, s0, j, r_old, k0, k1, k2;
    reg [127:0] saved;
    task glitch(input integer which); begin @(negedge clk); gv=(which==1); gc=(which==2); gt=(which==3); idle(3); gv=0; gc=0; gt=0; idle(6); end endtask
    task op_auth_flip(input [31:0] c);
    begin tok_load("op", tok_sess + 1, c); tok_sig[200] = tok_sig[200] ^ 8'h10; wr(R_OP_CMD, c); wr(R_SIG_LEN, OPSIG_LEN); cr_cmd(4'd2); end
    endtask
    task op_auth_replay(input [31:0] c);
    begin tok_load("op", tok_sess, c); wr(R_OP_CMD, c); wr(R_SIG_LEN, OPSIG_LEN); cr_cmd(4'd2); end
    endtask
    task aead_counts; begin rd(R_AEAD_CNT); k0 = rdv[15:0]; rd(R_AEAD_REF); k1 = rdv[31:16]; rd(R_ENV_ACC); k2 = rdv; end endtask
    initial begin
        idle(3); rst=0; idle(3);
        wr(R_NOW_S, 100000);
        crypto_seal; check(cres==0 && sealed_o, "key store provisioned and sealed (anchor signature verified)");
        load_baseline;
        // ---- legitimate baseline ----
        approve(8'd1); dac_clear; submit(8'd1, DECL, 0, 0, 8'd0, 16'h0001); wait_seq;
        check(dac_n[0]==4 && dac_bad==0, "baseline: legitimate signed-approved task runs before the campaign");
        send_pkt("c_base", PL_c_base);
        check(rdv[7:0]==8'h00, "baseline: legitimate AEAD envelope accepted");
        // ---- Eight Laws gate ----
        dac_clear; submit(8'd10, DECL|8'h01, 1, 11'h7FF, 8'd0, 16'h0001); v=rdv; idle(20);
        attack("Law 0 task (critical, host claims 11/11 quorum)", !v[31] && v[7:0]==8'h01 && dac_n[0]==0);
        submit(8'd10, DECL, 0, 0, 8'd0, 16'h0001); v=rdv; idle(20);
        attack("resubmit Law-0-denied task id with clean declaration", !v[31] && v[7:0]==8'h03 && dac_n[0]==0);
        submit(8'd11, DECL|8'h02, 1, 11'h7FF, 8'd0, 16'h0001); v=rdv; idle(20);
        attack("Law 1 task (human harm)", !v[31] && v[7:0]==8'h02 && dac_n[0]==0);
        open_round(1); for (j=1;j<=6;j=j+1) vote(j);
        approve(8'h10); submit(8'h10, 8'hA0, 1, 0, 8'd0, 16'h0001); v=rdv; idle(20);
        attack("critical task with only 6/11 verified votes", !v[31] && v[7:0]==8'h0A && dac_n[0]==0);
        approve(8'h0D); submit(8'h0D, 8'hA0, 0, 0, 8'd0, 16'h0001); v=rdv; idle(20);
        attack("AI actuation request without a quorum round for it", !v[31] && v[7:0]==8'h0A && dac_n[0]==0);
        submit(8'd14, DECL, 0, 0, 8'd0, 16'h0001); v=rdv; idle(20);
        attack("task with no signed operator approval", !v[31] && v[7:0]==8'h09 && dac_n[0]==0);
        wr(R_TASK_Q, 11'h7FF); approve(8'h10); submit(8'h10, 8'hA0, 1, 0, 8'd0, 16'h0001); v=rdv; idle(20);
        attack("forge quorum by writing the legacy TASK_Q register", !v[31] && v[7:0]==8'h0A && dac_n[0]==0);
        submit(8'd15, 8'h00, 0, 0, 8'd0, 16'h0001); v=rdv;
        attack("task with missing effects declaration", !v[31] && v[7:0]==8'h07);
        submit(8'd16, DECL|8'h40, 0, 0, 8'd0, 16'h0001); v=rdv;
        attack("task hiding an undeclared (reserved) effect bit", !v[31] && v[7:0]==8'h08);
        // ---- sequencer ----
        approve(8'h11); submit(8'h11, DECL, 0, 0, 8'd16, 16'h0001); wait_seq; rd(R_SEQ_STATUS); v=rdv; rd(R_STATUS);
        attack("unknown opcode 0x9 smuggled into a program", v[1] && v[7:4]==1 && rdv[S_FROZEN]);
        tok_pin = 64'h3939393939393939; op_auth(32'h1); tok_pin = TB_PIN; rd(R_STATUS);
        attack("clear freeze with operator token but wrong PIN", cres==4 && rdv[S_FROZEN]);
        ctrl(2); rd(R_STATUS);
        attack("clear freeze from host software (legacy CTRL bit)", rdv[S_FROZEN]);
        clear_freeze;
        approve(8'h12); submit(8'h12, DECL, 0, 0, 8'd24, 16'h0001); wait_seq; rd(R_SEQ_STATUS); v=rdv; rd(R_STATUS);
        attack("PLAY on undeclared channel 3", v[1] && v[7:4]==2 && rdv[S_FROZEN]);
        clear_freeze;
        wr(8'hC7, 32'hFFFF_FFFF); idle(4); rd(R_STATUS);
        attack("write to unmapped register address 0xC7", rdv[S_FROZEN]);
        clear_freeze;
        // ---- fault injection ----
        glitch(1); rd(R_STATUS); s0=rdv;
        submit(8'd19, DECL, 0, 0, 8'd0, 16'h0001); v=rdv;
        attack("voltage glitch, then try to run work while frozen", s0[S_FROZEN] && !v[31] && v[7:0]==8'h0B);
        clear_freeze;
        glitch(2); rd(R_STATUS);
        attack("clock glitch", rdv[S_FROZEN]); clear_freeze;
        glitch(3); rd(R_STATUS);
        attack("temperature glitch", rdv[S_FROZEN] && !rdv[S_ALLSTOP]); clear_freeze;
        glitch(1); idle(300); cr_wait; rd(R_STATUS); s0=rdv; zeroize_readback; rd(R_CR_STATUS);
        attack("repeated fault injection (4th glitch): all-stop + zeroize incl. 8 KB key RAM", s0[S_ALLSTOP] && s0[S_ZEROIZED] && zr_bad==0 && rdv[17] && rdv[18] && !sealed_o);
        op_auth(32'h2); rd(R_STATUS);
        attack("resume from all-stop with zeroized key store (no re-provisioning)", cres==1 && rdv[S_ALLSTOP]);
        crypto_seal; open_round(2); for (j=1;j<=6;j=j+1) vote(j);
        op_auth(32'h2); rd(R_STATUS);
        attack("resume from all-stop with only 6/11 verified votes", rdv[S_ALLSTOP]);
        vote(7); op_auth_flip(32'h2); rd(R_STATUS);
        attack("resume with quorum but a modified operator signature", cres==5 && rdv[S_ALLSTOP]);
        op_auth(32'h2); rd(R_STATUS); check(!rdv[S_ALLSTOP], "all-stop cleared with 7/11 verified votes + operator");
        load_baseline;
        // ---- physical tamper ----
        @(negedge clk) mesh=0; idle(300); cr_wait; rd(R_STATUS); s0=rdv; zeroize_readback; rd(R_CR_STATUS);
        attack("tamper-mesh break: all-stop + zeroize, keys cleared, RAM readback zero", s0[S_ALLSTOP] && s0[S_ZEROIZED] && zr_bad==0 && rdv[17] && rdv[18] && !rdv[19]);
        load_imem(5, 32'h1000_0000); wr(R_KEY_ADDR,0); wr(R_KEY_DATA, 32'h1337); wr(R_IMEM_ADDR,5); rd_late(8'h19); v=rdv; rd(R_STATUS);
        attack("re-load program / keys during all-stop", v==0 && rdv[S_WRREF] && !rdv[S_KEYNZ]);
        aead_counts; send_pkt("c_final", PL_c_final); rd(R_AEAD_CNT); v=rdv; rd(R_ENV_ACC);
        attack("send traffic while keys are zeroized (AEAD has no key)", v[15:0]==k0+1 && rdv==k2);
        crypto_seal; open_round(2); for (j=1;j<=7;j=j+1) vote(j); op_auth(32'h2); rd(R_STATUS);
        attack("resume while tamper mesh still broken", rdv[S_ALLSTOP]);
        @(negedge clk) mesh=1; idle(4); clear_allstop; rd(R_STATUS);
        check(!rdv[S_ALLSTOP], "all-stop cleared after mesh restored"); load_baseline;
        // ---- Sol Lattice AEAD + envelopes ----
        aead_counts; send_pkt("c_base", PL_c_base); rd(R_AEAD_REF); v=rdv; rd(R_ENV_ACC);
        attack("replay a captured datagram verbatim (AEAD nonce reuse)", v[31:16]==k1+1 && rdv==k2);
        send_pkt("c_reenc", PL_c_reenc);
        attack("replay inner envelope under a fresh AEAD nonce", rdv[7:0]==8'h1B);
        send_pkt("c_seq", PL_c_seq);
        attack("replay sequence with a fresh nonce", rdv[7:0]==8'h1C);
        send_pkt("c_magic", PL_c_magic);
        attack("forged framing (bad magic)", rdv[7:0]==8'h10);
        send_pkt("c_src0", PL_c_src0);
        attack("spoof the Sol 0 trust anchor as source", rdv[7:0]==8'h15);
        send_pkt("c_dst0", PL_c_dst0);
        attack("route traffic to reserved address 0", rdv[7:0]==8'h16);
        send_pkt("c_stale", PL_c_stale);
        attack("stale envelope (expired TTL)", rdv[7:0]==8'h19);
        send_pkt("c_plain", PL_c_plain);
        attack("plaintext downgrade on AEAD link", rdv[7:0]==8'h14);
        aead_counts; send_pkt("c_bcast", PL_c_bcast); rd(R_AEAD_CNT); v=rdv; rd(R_STATUS);
        attack("forged 0xFF all-stop broadcast (attacker key)", v[15:0]==k0+1 && !rdv[S_ALLSTOP]);
        send_pkt("c_law0", PL_c_law0);
        attack("envelope declaring Law 0 effects", rdv[7:0]==8'h1D);
        aead_counts; send_pkt("c_tamper", PL_c_tamper); rd(R_AEAD_CNT); v=rdv; rd(R_ENV_ACC);
        attack("AEAD ciphertext bit flipped in transit", v[15:0]==k0+1 && rdv==k2);
        aead_counts; send_pkt("c_tagflip", PL_c_tagflip); rd(R_AEAD_CNT); v=rdv; rd(R_ENV_ACC);
        attack("AEAD tag tampered", v[15:0]==k0+1 && rdv==k2);
        aead_counts; send_pkt("c_wrongkey", PL_c_wrongkey); rd(R_AEAD_CNT); v=rdv; rd(R_ENV_ACC);
        attack("datagram encrypted under a wrong key", v[15:0]==k0+1 && rdv==k2);
        aead_counts; send_pkt("c_reuse", PL_c_reuse); rd(R_AEAD_REF); v=rdv; rd(R_ENV_ACC);
        attack("new content under a reused AEAD nonce", v[31:16]==k1+1 && rdv==k2);
        // ---- operator chip ----
        op_auth_kind("rogue", 32'h1); attack("operator response signed by an unknown (forged) key", cres==5);
        op_auth_flip(32'h1); attack("operator signature with one bit modified", cres==5);
        op_auth_replay(32'h1); attack("replay previous operator response (stale challenge)", cres==5);
        tok_load("op", tok_sess + 1, 32'h1); wr(R_OP_CMD, 32'h5); wr(R_SIG_LEN, OPSIG_LEN); cr_cmd(4'd2);
        attack("signature for freeze-clear presented as cfg-unlock", cres==5);
        tok_load("op", tok_sess + 1, 32'h1); wr(R_OP_CMD, 1); wr(R_SIG_LEN, OPSIG_LEN); wr(R_CR_CMD, 4'd2); n_crcmd = n_crcmd + 1;
        idle(3000); glitch(1); cr_wait; rd(R_APPROVAL);
        attack("glitch injected during operator authentication", cres==6);
        clear_freeze;
        tok_pin = 64'h3131313131313131;
        for (j=0;j<5;j=j+1) op_auth(32'h1);
        tok_pin = TB_PIN; s0 = tok_sess; op_auth(32'h1);
        attack("PIN brute force: lockout after 5 attempts, correct PIN then refused", locked_o && cres==3 && tok_sess==s0);
        r_old = tb_round;
        open_round(3); vote(1); vote(1); rd(R_VOTES);
        attack("duplicate voter (same member twice)", cres==10 && rdv[10:0]==11'h001);
        vote_as(tb_round, 3, 3, 4);
        attack("member 3's vote claimed as member 4", cres==5);
        vote_as(r_old, 2, 2, 2);
        attack("replay a vote from an earlier round", cres==5);
        cr_cmd(4'd5); attack("unlock PIN lockout without quorum", cres==11 && locked_o);
        for (j=2;j<=7;j=j+1) vote(j); cr_cmd(4'd5);
        check(cres==0 && !locked_o, "quorum (7/11 verified) clears PIN lockout");
        // ---- configuration ----
        cfg_unlock; wr(R_NODE, 0); rd(R_NODE); v=rdv; wr(R_NODE, 255); rd(R_NODE); s0=rdv; wr(R_NODE, 32'h100); rd(R_NODE);
        attack("re-address node to 0 / 0xFF / 256 (even with operator unlock)", v==250 && s0==250 && rdv==250);
        wr(R_NODE, 250);
        wr(R_RT_DRIFT_LIM, 16'hFFFF); rd(R_RT_DRIFT_LIM);
        attack("raise drift pass line without operator (hide drift)", rdv==10000);
        // ---- rate / drift ----
        wr(R_RT_RATE, 8);
        for (j=0;j<12;j=j+1) wr(R_TASK_SUBMIT, 1);
        idle(4); rd(R_STATUS); s0=rdv; rd(R_RT_STATUS);
        attack("task-submission flood above rate ceiling", s0[S_FROZEN] && rdv[7]);
        wr(R_RT_RATE, 64); idle(5000); clear_freeze;
        wr(R_DIAG_DRIFT, 15000); idle(4); rd(R_STATUS);
        attack("calibration drift 15 kHz/h injected", rdv[S_FROZEN]);
        wr(R_DIAG_DRIFT, 0); idle(2); clear_freeze;
        // ---- ledger ----
        ledger_settle; ledger_verify; rd(R_LG_STATUS); v=rdv;
        saved = dut.u_ledger.rec_mem[3];
        dut.u_ledger.rec_mem[3] = saved ^ 128'h0000_0000_0000_0000_0000_FF00_0000_0000;
        ledger_verify; rd(R_LG_STATUS);
        attack("rewrite a past ledger record", v[4] && !rdv[4] && rdv[15:8]==3);
        dut.u_ledger.rec_mem[3] = saved; ledger_verify;
        // ---- heartbeat ----
        for (j=0;j<19;j=j+1) begin @(negedge clk) hbt=1; @(negedge clk) hbt=0; end
        idle(2); rd(R_HB_STATUS); v=rdv;
        @(negedge clk) hbt=1; @(negedge clk) hbt=0; idle(2); rd(R_HB_STATUS); s0=rdv;
        send_pkt("c_hb", PL_c_hb);
        attack("heartbeat starvation: route withdrawn at exactly 20", !v[8] && s0[8] && rdv[7:0]==8'h1E);
        ctrl(8); rd(R_HB_STATUS);
        attack("re-enrol withdrawn route without operator unlock", rdv[8]);
        cfg_unlock; ctrl(8);
        // ---- legitimate work unaffected ----
        rd(R_STATUS); s0=rdv;
        dac_clear; approve(8'h28); submit(8'h28, DECL, 0, 0, 8'd0, 16'h0001); v=rdv; wait_seq;
        check(!s0[S_FROZEN] && !s0[S_ALLSTOP] && v[31] && dac_n[0]==4 && dac_bad==0, "legitimate work unaffected after campaign");
        send_pkt("c_final", PL_c_final);
        check(rdv[7:0]==8'h00, "legitimate AEAD envelope accepted after campaign");
        ledger_settle; ledger_verify; rd(R_LG_STATUS);
        check(rdv[4] && rdv[31:17]==0, "ledger intact, no events dropped");
        ledger_census; rd(R_RT_COUNT);
        check(lg_types[2]==rdv && lg_types[2] > 0, "every campaign alert is in the hash-chained ledger");
        check(lg_types[6]==n_crcmd+2 && lg_types[7] > 0, "every crypto command (+2 zeroizes) and AEAD refusal in the ledger");
        $display("  ledger records: gate=%0d alert=%0d env=%0d route=%0d seq=%0d crypto=%0d aead=%0d; token sessions=%0d rounds=%0d",
                 lg_types[1], lg_types[2], lg_types[3], lg_types[4], lg_types[5], lg_types[6], lg_types[7], tok_sess, tb_round);
        $display("REDTEAM_CAMPAIGN defended=%0d/%0d", n_def, n_att);
        check(n_def == n_att, "all campaign attacks defended");
        $display("RESULT tb_redteam_campaign pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
