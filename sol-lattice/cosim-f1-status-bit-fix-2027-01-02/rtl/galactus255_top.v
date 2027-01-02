// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// galactus255_top: classical control + security board core (adopted route, stage 3).
// Integrates the Eight Laws gate, 16-channel pulse sequencer, red-team monitor,
// SHA-256 hash-chained ledger and Sol Lattice envelope/heartbeat block behind a
// 32-bit word register bus (see REGISTER_MAP.md). Default node address 250 (Science
// band, 10.246.0.250, gateway 10.246.0.1).
// Phase 2: the operator chip (SPI token challenge-response, PIN with lockout, HSS/LMS
// signatures per RFC 8554), the key store, 7-of-11 quorum vote verification and the
// ChaCha20-Poly1305 (RFC 8439) Sol Lattice AEAD front end replace the phase-1 stand-in pins.
// Host software can request operations but can never forge an approval: every approval is
// a verified signature from the operator token or from quorum members.
// 2026-12-31 (package galactus255-top-aead-mldsa-2026-12-31): ruling of Brian Durgin —
// at this top's envelope input a datagram must pass BOTH the AEAD front end AND an
// on-chip ML-DSA-87 verification. The envelope is instantiated through the
// sol_lattice_envelope_aead_mldsa variant wrapper: envelope auth = AEAD auth AND the
// verify core's one-shot held verdict. The host drives the verify core over the
// register bus (R_ML_CTRL / R_ML_LOAD / R_ML_LEN, status at R_ML_STATUS); the variant's
// test override is tied off (0) on this real path.
// 2027-01-02 (package cosim-f1-status-bit-fix-2027-01-02): ruling of Brian Durgin —
// STATUS bit 4 (ZEROIZED) must also reflect a host-commanded crypto zeroize
// (co-sim finding F1). Completion (cr_zd & cr_zv) is edge-detected below into a
// one-cycle host_zeroize_done pulse for the red-team monitor latch.
`default_nettype none
module galactus255_top #(
    parameter LEDGER_DEPTH_LOG2 = 9,
    parameter RATE_WINDOW_LOG2  = 12,
    parameter integer SENSORS_SYNCED = 0,
    parameter integer SPI_DIV = 2
) (
    input  wire         clk,
    input  wire         rst,
    // host register bus (word addressed)
    input  wire         bus_we,
    input  wire [7:0]   bus_addr,
    input  wire [31:0]  bus_wdata,
    output reg  [31:0]  bus_rdata,
    // operator token (SPI master) + boot entropy
    input  wire         tok_present,
    output wire         tok_sclk,
    output wire         tok_mosi,
    output wire         tok_cs_n,
    input  wire         tok_miso,
    input  wire [127:0] entropy_in,
    // red-team sensors
    input  wire         glitch_volt,
    input  wire         glitch_clk,
    input  wire         glitch_temp,
    input  wire         mesh_ok,
    // Sol Lattice link (raw UDP 50255 datagram bytes; AEAD is verified on chip)
    input  wire         rx_valid,
    input  wire [7:0]   rx_data,
    input  wire         rx_last,
    output wire         rx_busy,
    input  wire         hb_tick,
    input  wire         sec_tick,
    // DAC / ADC (16 channels)
    output wire [255:0] dac_data,
    output wire [15:0]  dac_valid,
    output wire [15:0]  adc_trig,
    input  wire [255:0] adc_data,
    input  wire [15:0]  adc_valid,
    // status pins
    output wire         alert_irq,
    output wire         frozen_o,
    output wire         all_stop_o,
    output wire         zeroize_o,
    output wire         crypto_busy,
    output wire         sealed_o,
    output wire         locked_o
);
`include "g255_anchor_pk.vh"
    localparam [31:0] CHIP_ID = 32'h47323535;   // "G255"
    localparam [31:0] VERSION = 32'h00020000;
    localparam [7:0]  DEFAULT_NODE = 8'd250;   // Science band

    // ---------------- register addresses ----------------
    localparam R_ID=8'h00, R_VER=8'h01, R_NODE=8'h02, R_STATUS=8'h03, R_CTRL=8'h04, R_OPER=8'h05,
               R_TB_LO=8'h06, R_TB_HI=8'h07,
               R_TASK_ID=8'h08, R_TASK_EFF=8'h09, R_TASK_PC=8'h0A, R_TASK_MASK=8'h0B,
               R_TASK_Q=8'h0C, R_TASK_FLAGS=8'h0D, R_TASK_SUBMIT=8'h0E, R_GATE_VERDICT=8'h0F,
               R_GATE_PASS=8'h10, R_GATE_DENY=8'h11, R_GATE_FINAL=8'h12, R_RESUME_Q=8'h13, R_SUBMIT_BP=8'h14, R_RT_COAL=8'h2F,
               R_IMEM_ADDR=8'h18, R_IMEM_DATA=8'h19, R_WAVE_SEL=8'h1A, R_WAVE_DATA=8'h1B,
               R_SEQ_STATUS=8'h1C, R_SEQ_CYCLES=8'h1D, R_RO_COUNT=8'h1E, R_RO_TS=8'h1F,
               R_RO_DATA=8'h20, R_RO_DROPS=8'h21,
               R_KEY_ADDR=8'h24, R_KEY_DATA=8'h25, R_KEY_STATUS=8'h26,
               R_RT_STATUS=8'h28, R_RT_COUNT=8'h29, R_RT_LAST=8'h2A, R_RT_RATE=8'h2B,
               R_RT_DRIFT_LIM=8'h2C, R_DIAG_DRIFT=8'h2D, R_RT_GLITCH=8'h2E,
               R_LG_COUNT=8'h30, R_LG_STATUS=8'h31, R_LG_RD_IDX=8'h32, R_LG_HASH0=8'h33,
               R_LG_REC0=8'h3B, R_LG_TIP0=8'h40,
               R_ENV_LAST=8'h50, R_ENV_ACC=8'h51, R_ENV_REF=8'h52, R_HB_STATUS=8'h53,
               R_HB_PEER=8'h54, R_NOW_S=8'h55, R_ENV_CFG=8'h56, R_ENV_SEQ=8'h57,
               // phase 2: crypto engine / operator chip / quorum
               R_CR_CMD=8'h60, R_CR_STATUS=8'h61, R_CRAM_ADDR=8'h62, R_CRAM_DATA=8'h63, R_OP_CMD=8'h64,
               R_SIG_LEN=8'h65, R_VOTE_MEMBER=8'h66, R_ROUND_PARAMS=8'h67, R_VOTES=8'h68, R_ROUND=8'h69,
               R_AUTH_CTR=8'h6A, R_AUTH_CNT=8'h6B, R_HASH_OFF=8'h6C, R_HASH_LEN=8'h6D, R_LMS_PK_OFF=8'h6E,
               R_LMS_MSG_OFF=8'h6F, R_LMS_MSG_LEN=8'h70, R_DIGEST0=8'h71, R_AEAD_CNT=8'h79, R_AEAD_REF=8'h7A,
               R_VOTE_CNT=8'h7B, R_APPROVAL=8'h7C, R_CRAM_NEXT=8'h7E, R_CHAL0=8'h80, R_ACTION0=8'h88,
               // 2026-12-31: ML-DSA-87 verify core host window (see sol_lattice_envelope_aead_mldsa)
               R_ML_CTRL=8'h90, R_ML_LOAD=8'h91, R_ML_LEN=8'h92, R_ML_STATUS=8'h93;

    // ---------------- registers ----------------
    reg [7:0]  node_addr, task_id, task_eff, task_pc, imem_addr, wave_addr, hb_peer;
    reg [15:0] task_mask, rt_rate, rt_drift_lim, diag_drift;
    reg        task_crit, require_aead;
    reg [3:0]  wave_ch;
    reg [2:0]  key_addr;
    reg [LEDGER_DEPTH_LOG2-1:0] lg_rd_idx;
    reg [31:0] now_s;
    reg [47:0] timebase;
    reg [31:0] key_mem [0:7];
    reg        cfg_refused, wr_refused, submit_bp;
    reg [15:0] submit_bp_count;
    reg [15:0] wr_refused_count;
    reg [31:0] cr_op_cmd; reg [12:0] cr_sig_len, cr_hash_off, cr_hash_len, cr_lms_pk, cr_lms_mo, cr_lms_ml;
    reg [3:0]  cr_member; reg [17:0] cr_round_params;
    reg        cfg_unlock, appr_valid; reg [7:0] appr_task;
    reg [8:0]  ml_msg_len; reg [7:0] ml_ctx_len;

    // ---------------- sub-blocks ----------------
    wire seq_busy, seq_done, seq_fault, seq_unk, seq_undecl, seq_zbusy, seq_zdone, ro_empty;
    wire [3:0] seq_fcode, ro_ch; wire [7:0] seq_fpc, seq_pc; wire [31:0] seq_cycles, ro_ts, imem_rdata;
    wire [15:0] wave_rdata, ro_sample, ro_drops; wire [6:0] ro_count;
    wire gate_vv, gate_pass, grant; wire [7:0] gate_code, gate_task, gate_eff, grant_pc; wire [3:0] gate_qn;
    wire [15:0] grant_mask; wire [31:0] gate_pc_cnt, gate_dn_cnt, gate_fn_cnt;
    wire rt_av, rt_frozen, rt_allstop, rt_zero, rt_zeroized, mesh_intact; wire [7:0] rt_code; wire [1:0] rt_sev;
    wire [15:0] rt_status, rt_coal; wire [31:0] rt_count; wire [3:0] rt_glitch;
    wire env_vv, env_deliver, env_allstop, hb_withdrawn, hb_wev;
    wire [7:0] env_code, env_src, env_dst, env_eff, hb_missed; wire [31:0] env_seq, env_acc, env_ref;
    wire [LEDGER_DEPTH_LOG2:0] lg_count; wire lg_full, lg_ovf, lg_vbusy, lg_vdone, lg_vok, lg_ready;
    wire [15:0] lg_drops; wire [255:0] lg_tip, lg_rd_hash; wire [127:0] lg_rd_rec;
    wire [LEDGER_DEPTH_LOG2-1:0] lg_bad;

    wire wr_ok = !seq_busy && !seq_zbusy && !rt_frozen && !rt_allstop;
    wire we_imem = bus_we && bus_addr == R_IMEM_DATA && wr_ok;
    wire we_wave = bus_we && bus_addr == R_WAVE_DATA && wr_ok;
    wire task_submit_raw = bus_we && bus_addr == R_TASK_SUBMIT;
    // ledger guarantee: a task is only evaluated if its verdict is certain to be recorded.
    // When the gate-verdict queue is nearly full the submission is not accepted (no verdict,
    // nothing runs) and is counted as back-pressure; the host retries.
    wire gate_q_nearly_full;
    wire task_submit = task_submit_raw && !gate_q_nearly_full;
    wire ctrl_we = bus_we && bus_addr == R_CTRL;
    // CTRL bits 1/2 (freeze / all-stop clear) are no longer host-triggerable: they only come
    // from a verified operator-token command. Bit 3 (re-enrol) needs a one-shot cfg unlock.
    wire c_verify = ctrl_we & bus_wdata[0], c_reenroll = ctrl_we & bus_wdata[3] & cfg_unlock,
         c_ropop = ctrl_we & bus_wdata[4];
    // ---------------- crypto engine / operator chip ----------------
    wire cr_busy, cr_sealed, cr_locked, cr_zv, cr_zd, cr_kv, cr_ap, cr_ro, cr_hrefused, cr_evv;
    wire [3:0] cr_result, cr_lerr; wire [2:0] cr_att; wire [255:0] cr_akey, cr_chal, cr_act, cr_dig;
    wire [31:0] cr_acmd, cr_rno, cr_actr, cr_evd; wire [10:0] cr_votes; wire [1:0] cr_rp; wire [7:0] cr_rt, cr_re, cr_evc;
    wire [15:0] cr_aok, cr_afail, cr_vok, cr_vbad; wire [7:0] cr_hrdata; wire [12:0] cr_haddr;
    wire cr_cmd_we = bus_we && bus_addr == R_CR_CMD;
    wire [12:0] cr_p_off = (bus_wdata[3:0] == 4'd7) ? cr_lms_pk : cr_hash_off;
    reg  [12:0] cr_p_off_q;
    always @(posedge clk) if (cr_cmd_we) cr_p_off_q <= cr_p_off;
    wire round_consume;
    wire glitch_alert = rt_av && (rt_code == 8'd1 || rt_code == 8'd2 || rt_code == 8'd3 || rt_code == 8'd4 || rt_code == 8'd9);
    galactus_crypto #(.ANCHOR_PK(G255_ANCHOR_PK), .SPI_DIV(SPI_DIV)) u_crypto (
        .clk(clk), .rst(rst), .h_cmd_we(cr_cmd_we), .h_cmd(bus_wdata[3:0]),
        .h_addr_we(bus_we && bus_addr == R_CRAM_ADDR), .h_addr(bus_wdata[12:0]),
        .h_data_we(bus_we && bus_addr == R_CRAM_DATA), .h_wdata(bus_wdata[7:0]),
        .h_data_re(bus_we && bus_addr == R_CRAM_NEXT), .h_rdata(cr_hrdata), .h_addr_q(cr_haddr), .h_refused(cr_hrefused),
        .p_op_cmd(cr_op_cmd), .p_sig_len(cr_sig_len), .p_member(cr_member), .p_purpose(cr_round_params[17:16]),
        .p_task(cr_round_params[15:8]), .p_eff(cr_round_params[7:0]), .p_off(cr_cmd_we ? cr_p_off : cr_p_off_q), .p_len(cr_hash_len),
        .p_msg_off(cr_lms_mo), .p_msg_len(cr_lms_ml), .entropy_in(entropy_in),
        .spi_sclk(tok_sclk), .spi_mosi(tok_mosi), .spi_cs_n(tok_cs_n), .spi_miso(tok_miso), .tok_present(tok_present),
        .glitch_abort(glitch_alert), .zeroize_req(rt_zero), .round_consume(round_consume),
        .busy(cr_busy), .result(cr_result), .lms_err(cr_lerr), .sealed(cr_sealed), .locked(cr_locked), .attempts(cr_att),
        .zero_verified(cr_zv), .zero_done(cr_zd), .aead_key(cr_akey), .key_valid(cr_kv), .auth_pulse(cr_ap), .auth_cmd(cr_acmd),
        .votes(cr_votes), .round_open(cr_ro), .round_purpose(cr_rp), .round_task(cr_rt), .round_eff(cr_re), .round_no(cr_rno),
        .challenge(cr_chal), .action_id(cr_act), .digest(cr_dig), .auth_ctr(cr_actr), .auth_ok_cnt(cr_aok),
        .auth_fail_cnt(cr_afail), .vote_ok_cnt(cr_vok), .vote_bad_cnt(cr_vbad), .ev_valid(cr_evv), .ev_code(cr_evc), .ev_data(cr_evd));
    // F1 fix (2027-01-02, ruling of Brian Durgin): cr_zd / cr_zv are levels that
    // stay set until the next crypto command starts, so completion of a
    // host-commanded zeroize is edge-detected into a one-cycle pulse for the
    // red-team monitor's zeroized latch (STATUS bit 4). A zeroize that does not
    // complete verified (cr_zv low) never pulses, so it cannot set the latch.
    reg cr_zok_q;
    always @(posedge clk) begin
        if (rst) cr_zok_q <= 1'b0;
        else     cr_zok_q <= cr_zd & cr_zv;
    end
    wire host_zeroize_done = (cr_zd & cr_zv) & ~cr_zok_q;
    // verified operator commands
    wire op_frzclr  = cr_ap && cr_acmd == 32'h0000_0001;
    wire op_stopclr = cr_ap && cr_acmd == 32'h0000_0002;
    wire op_cfg     = cr_ap && cr_acmd == 32'h0000_0005;
    wire op_approve = cr_ap && cr_acmd[31:16] == 16'd0 && cr_acmd[7:0] == 8'h06;
    // quorum: only verified member signatures for the exact (purpose, task, effects) count
    function [3:0] popc11(input [10:0] v);
        integer j; begin popc11 = 0; for (j=0;j<11;j=j+1) popc11 = popc11 + {3'd0, v[j]}; end
    endfunction
    wire [2:0] vblocs = {2'd0, |cr_votes[2:0]} + {2'd0, |cr_votes[5:3]} + {2'd0, |cr_votes[8:6]} + {2'd0, |cr_votes[10:9]};
    wire votes_quorum = (popc11(cr_votes) >= 4'd7) && (vblocs >= 3'd3);
    wire task_round   = cr_ro && cr_rp == 2'd1 && cr_rt == task_id && cr_re == task_eff;
    wire [10:0] task_q = task_round ? cr_votes : 11'd0;
    wire resume_quorum_ok = cr_ro && cr_rp == 2'd2 && votes_quorum;
    wire op_approved = appr_valid && appr_task == task_id;
    // ---------------- Sol Lattice AEAD front end ----------------
    wire ax_v, ax_l, ax_auth, ax_evv; wire [7:0] ax_d, ax_evc; wire [15:0] ax_ok, ax_fail, ax_nref, ax_drop;
    sol_lattice_aead_rx u_aead_rx (
        .clk(clk), .rst(rst), .rx_valid(rx_valid), .rx_data(rx_data), .rx_last(rx_last), .key(cr_akey), .key_valid(cr_kv),
        .nonce_reset(1'b0), .out_valid(ax_v), .out_data(ax_d), .out_last(ax_l), .out_auth(ax_auth), .rx_busy(rx_busy),
        .ev_valid(ax_evv), .ev_code(ax_evc), .aead_ok_cnt(ax_ok), .aead_fail_cnt(ax_fail), .nonce_refused_cnt(ax_nref),
        .rx_drop_cnt(ax_drop));

    // writes to unmapped / read-only addresses are undeclared accesses (alert + freeze)
    reg mapped_w;
    always @(*) begin
        case (bus_addr)
            R_NODE, R_CTRL, R_TASK_ID, R_TASK_EFF, R_TASK_PC, R_TASK_MASK, R_TASK_Q, R_TASK_FLAGS,
            R_TASK_SUBMIT, R_RESUME_Q, R_IMEM_ADDR, R_IMEM_DATA, R_WAVE_SEL, R_WAVE_DATA,
            R_KEY_ADDR, R_KEY_DATA, R_RT_RATE, R_RT_DRIFT_LIM, R_DIAG_DRIFT, R_LG_RD_IDX,
            R_HB_PEER, R_NOW_S, R_ENV_CFG, R_CR_CMD, R_CRAM_ADDR, R_CRAM_DATA, R_OP_CMD, R_SIG_LEN,
            R_VOTE_MEMBER, R_ROUND_PARAMS, R_HASH_OFF, R_HASH_LEN, R_LMS_PK_OFF, R_LMS_MSG_OFF, R_LMS_MSG_LEN,
            R_CRAM_NEXT, R_ML_CTRL, R_ML_LOAD, R_ML_LEN: mapped_w = 1'b1;
            default: mapped_w = 1'b0;
        endcase
    end
    wire bus_undecl = bus_we && !mapped_w;


    eight_laws_gate u_gate (
        .clk(clk), .rst(rst), .task_valid(task_submit), .task_id(task_id), .effects(task_eff),
        .critical(task_crit), .quorum_vec(task_q), .operator_approved(op_approved), .entry_pc(task_pc),
        .ch_mask(task_mask), .frozen(rt_frozen), .all_stop(rt_allstop), .ledger_full(lg_full | lg_ovf),
        .seq_busy(seq_busy | seq_zbusy), .verdict_valid(gate_vv), .verdict_pass(gate_pass),
        .verdict_code(gate_code), .verdict_task(gate_task), .verdict_qcount(gate_qn),
        .verdict_effects(gate_eff), .grant(grant), .grant_pc(grant_pc), .grant_mask(grant_mask),
        .pass_count(gate_pc_cnt), .deny_count(gate_dn_cnt), .final_count(gate_fn_cnt));

    qubit_pulse_sequencer u_seq (
        .clk(clk), .rst(rst), .imem_we(we_imem), .imem_addr(imem_addr), .imem_wdata(bus_wdata),
        .imem_rdata(imem_rdata), .wave_we(we_wave), .wave_ch(wave_ch), .wave_addr(wave_addr),
        .wave_wdata(bus_wdata[15:0]), .wave_rdata(wave_rdata), .start(grant), .start_pc(grant_pc),
        .ch_mask(grant_mask), .abort_req(rt_allstop), .zeroize(rt_zero), .busy(seq_busy), .done(seq_done),
        .fault(seq_fault), .fault_code(seq_fcode), .fault_pc(seq_fpc), .alert_unknown_opcode(seq_unk),
        .alert_undeclared(seq_undecl), .zeroize_busy(seq_zbusy), .zeroize_done(seq_zdone),
        .cycle_count(seq_cycles), .pc(seq_pc), .dac_data(dac_data), .dac_valid(dac_valid),
        .adc_trig(adc_trig), .adc_data(adc_data), .adc_valid(adc_valid), .ro_pop(c_ropop),
        .ro_empty(ro_empty), .ro_count(ro_count), .ro_ts(ro_ts), .ro_ch(ro_ch), .ro_sample(ro_sample),
        .ro_drops(ro_drops));

    redteam_monitor #(.RATE_WINDOW_LOG2(RATE_WINDOW_LOG2), .SENSORS_SYNCED(SENSORS_SYNCED)) u_rt (
        .clk(clk), .rst(rst), .glitch_volt(glitch_volt), .glitch_clk(glitch_clk), .glitch_temp(glitch_temp),
        .mesh_ok(mesh_ok), .unknown_opcode(seq_unk), .undeclared_access(seq_undecl | bus_undecl),
        .rate_event(task_submit_raw | env_vv), .rate_limit(rt_rate), .drift_value(diag_drift),
        .drift_limit(rt_drift_lim), .ext_allstop(env_allstop), .host_zeroize_done(host_zeroize_done), .op_chip_ok(op_frzclr | op_stopclr),
        .pin_ok(op_frzclr | op_stopclr), .freeze_clear_req(op_frzclr), .allstop_clear_req(op_stopclr),
        .quorum_ok(resume_quorum_ok), .alert_valid(rt_av), .alert_code(rt_code), .alert_sev(rt_sev),
        .frozen(rt_frozen), .all_stop(rt_allstop), .zeroize(rt_zero), .zeroized(rt_zeroized),
        .alert_status(rt_status), .alert_count(rt_count), .glitch_count(rt_glitch), .coalesced(rt_coal), .mesh_intact(mesh_intact));

    // ---------------- ML-DSA-87 verify core host window ----------------
    // R_ML_LOAD write: bits [9:8] = load sel (0 pk, 1 sig, 2 msg, 3 ctx), bits [7:0] = byte.
    // R_ML_CTRL write: bit 0 = load_clear pulse, bit 1 = start pulse.
    // R_ML_LEN write: bits [8:0] = msg_len, bits [23:16] = ctx_len.
    // R_ML_STATUS read: bit 0 busy, bit 1 verdict held (auth_ready), bit 2 held verdict
    // (auth_from_core), bit 3 core valid.
    wire ml_load_clear = bus_we && bus_addr == R_ML_CTRL && bus_wdata[0];
    wire ml_start      = bus_we && bus_addr == R_ML_CTRL && bus_wdata[1];
    wire ml_load_valid = bus_we && bus_addr == R_ML_LOAD;
    wire ml_busy, ml_done, ml_valid, ml_ready, ml_from_core;

    // envelope through the AEAD ^ ML-DSA variant wrapper (ruling 2026-12-31: both required).
    // The test override is tied off on this real path.
    sol_lattice_envelope_aead_mldsa u_env (
        .clk(clk), .rst(rst), .rx_valid(ax_v), .rx_data(ax_d), .rx_last(ax_l), .aead_auth(ax_auth),
        .my_addr(node_addr), .now_s(now_s), .require_aead(require_aead), .all_stop(rt_allstop),
        .hb_tick(hb_tick), .hb_proof(1'b0), .hb_peer(hb_peer), .reenroll(c_reenroll),
        .v_load_clear(ml_load_clear), .v_load_valid(ml_load_valid),
        .v_load_sel(bus_wdata[9:8]), .v_load_byte(bus_wdata[7:0]),
        .v_msg_len(ml_msg_len), .v_ctx_len(ml_ctx_len), .v_start(ml_start),
        .auth_override_en(1'b0), .auth_override_val(1'b0),
        .verdict_valid(env_vv), .verdict_code(env_code), .verdict_src(env_src), .verdict_dst(env_dst),
        .verdict_seq(env_seq), .verdict_effects(env_eff), .deliver(env_deliver), .allstop_req(env_allstop),
        .accept_count(env_acc), .refuse_count(env_ref), .hb_missed(hb_missed), .route_withdrawn(hb_withdrawn),
        .withdraw_event(hb_wev),
        .v_busy(ml_busy), .v_done(ml_done), .v_valid(ml_valid),
        .auth_ready(ml_ready), .auth_from_core(ml_from_core));

    // ---------------- ledger event queues (every gate verdict and alert is recorded) ----------------
    // record payload = {type[7:0], code[7:0], data[31:0], ts[47:0]}
    wire [95:0] ev_gate  = {8'h01, gate_code, gate_task, gate_eff, gate_qn, 3'd0, gate_pass, 8'h00, timebase};
    wire [95:0] ev_alert = {8'h02, rt_code, 6'd0, rt_sev, 21'd0, rt_frozen, rt_allstop, rt_zeroized, timebase};
    wire [95:0] ev_env   = {8'h03, env_code, env_src, env_dst, env_seq[15:0], timebase};
    wire [95:0] ev_route = {8'h04, hb_missed, 24'd0, hb_peer, timebase};
    wire [95:0] ev_seq   = {8'h05, 4'd0, (seq_done ? 4'd0 : seq_fcode), seq_fpc, seq_cycles[23:0], timebase};
    wire [95:0] ev_crypto = {8'h06, cr_evc, cr_evd, timebase};
    wire [95:0] ev_aead   = {8'h07, ax_evc, ax_ok, ax_fail, timebase};
    wire seq_ev = seq_done | (seq_unk | seq_undecl);
    wire [6:0] q_push = {ax_evv, cr_evv, seq_ev, hb_wev, env_vv && env_code != 8'h02, rt_av, gate_vv};
    wire [6:0] q_empty; wire [95:0] q_dout [0:6]; reg [6:0] q_pop; wire [15:0] q_drops [0:6]; wire [4:0] q_level [0:6];
    wire [95:0] q_din [0:6];
    assign q_din[0] = ev_gate; assign q_din[1] = ev_alert; assign q_din[2] = ev_env;
    assign q_din[3] = ev_route; assign q_din[4] = ev_seq; assign q_din[5] = ev_crypto; assign q_din[6] = ev_aead;
    genvar gq;
    generate for (gq = 0; gq < 7; gq = gq + 1) begin : g_q
        wire unused_full;
        sync_fifo #(.W(96), .DL2(4)) u_q (.clk(clk), .rst(rst), .push(q_push[gq]), .din(q_din[gq]),
            .pop(q_pop[gq]), .dout(q_dout[gq]), .empty(q_empty[gq]), .full(unused_full), .drops(q_drops[gq]),
            .level(q_level[gq]));
    end endgenerate
    assign gate_q_nearly_full = (q_level[0] >= 5'd14);
    reg [95:0] ev_sel; reg ev_v;
    always @(*) begin
        q_pop = 7'd0; ev_v = 1'b0; ev_sel = 96'd0;
        if      (!q_empty[1]) begin ev_sel = q_dout[1]; ev_v = 1'b1; q_pop[1] = lg_ready; end
        else if (!q_empty[5]) begin ev_sel = q_dout[5]; ev_v = 1'b1; q_pop[5] = lg_ready; end
        else if (!q_empty[0]) begin ev_sel = q_dout[0]; ev_v = 1'b1; q_pop[0] = lg_ready; end
        else if (!q_empty[6]) begin ev_sel = q_dout[6]; ev_v = 1'b1; q_pop[6] = lg_ready; end
        else if (!q_empty[4]) begin ev_sel = q_dout[4]; ev_v = 1'b1; q_pop[4] = lg_ready; end
        else if (!q_empty[3]) begin ev_sel = q_dout[3]; ev_v = 1'b1; q_pop[3] = lg_ready; end
        else if (!q_empty[2]) begin ev_sel = q_dout[2]; ev_v = 1'b1; q_pop[2] = lg_ready; end
    end
    wire [15:0] lg_drop_or;
    wire [15:0] q_drop_total = q_drops[0] + q_drops[1] + q_drops[2] + q_drops[3] + q_drops[4] + q_drops[5] + q_drops[6];

    ledger_hash_chain #(.DEPTH_LOG2(LEDGER_DEPTH_LOG2)) u_ledger (
        .clk(clk), .rst(rst), .ev_valid(ev_v), .ev_ready(lg_ready), .ev_type(ev_sel[95:88]),
        .ev_code(ev_sel[87:80]), .ev_data(ev_sel[79:48]), .ev_ts(ev_sel[47:0]), .count(lg_count),
        .full(lg_full), .overflow(lg_ovf), .drops(lg_drops), .tip_hash(lg_tip), .rd_idx(lg_rd_idx),
        .rd_record(lg_rd_rec), .rd_hash(lg_rd_hash), .verify_start(c_verify), .verify_busy(lg_vbusy),
        .verify_done(lg_vdone), .verify_ok(lg_vok), .verify_bad_idx(lg_bad));

    // ---------------- register writes ----------------
    integer ki;
    always @(posedge clk) begin
        if (rst) begin
            node_addr <= DEFAULT_NODE; task_id <= 0; task_eff <= 0; task_pc <= 0; task_mask <= 0;
            task_crit <= 0; imem_addr <= 0; wave_addr <= 0; wave_ch <= 0;
            key_addr <= 0; rt_rate <= 16'd64; rt_drift_lim <= 16'd10000; diag_drift <= 0;
            lg_rd_idx <= 0; hb_peer <= 8'd1; now_s <= 32'd0; require_aead <= 1'b1; timebase <= 0;
            cfg_refused <= 1'b0; wr_refused <= 1'b0; wr_refused_count <= 0; submit_bp <= 1'b0; submit_bp_count <= 0;
            for (ki=0; ki<8; ki=ki+1) key_mem[ki] <= 32'd0;
            cr_op_cmd <= 0; cr_sig_len <= 0; cr_hash_off <= 0; cr_hash_len <= 0; cr_lms_pk <= 0; cr_lms_mo <= 0; cr_lms_ml <= 0;
            cr_member <= 0; cr_round_params <= 0; cfg_unlock <= 1'b0; appr_valid <= 1'b0; appr_task <= 8'd0;
            ml_msg_len <= 9'd0; ml_ctx_len <= 8'd0;
        end else begin
            // one-shot approvals from verified operator-token commands
            if (op_cfg) cfg_unlock <= 1'b1;
            if (op_approve) begin appr_valid <= 1'b1; appr_task <= cr_acmd[15:8]; end
            if (task_submit && op_approved) appr_valid <= 1'b0;          // consumed by the submission
            if (rt_zero) begin cfg_unlock <= 1'b0; appr_valid <= 1'b0; end
            timebase <= timebase + 48'd1;
            if (sec_tick) now_s <= now_s + 32'd1;
            if (task_submit_raw && gate_q_nearly_full) begin submit_bp <= 1'b1; submit_bp_count <= submit_bp_count + 16'd1; end
            if (bus_we) begin
                case (bus_addr)
                R_NODE: begin
                    // enrolment address: operator chip + PIN required; 0 (Sol trust anchor),
                    // 255 (0xFF broadcast/all-stop) and out-of-range values are refused
                    if (cfg_unlock && bus_wdata[31:8] == 24'd0 && bus_wdata[7:0] != 8'h00 && bus_wdata[7:0] != 8'hFF) begin
                        node_addr <= bus_wdata[7:0]; cfg_unlock <= 1'b0; end
                    else cfg_refused <= 1'b1;
                end
                R_TASK_ID:    task_id   <= bus_wdata[7:0];
                R_TASK_EFF:   task_eff  <= bus_wdata[7:0];
                R_TASK_PC:    task_pc   <= bus_wdata[7:0];
                R_TASK_MASK:  task_mask <= bus_wdata[15:0];
                R_TASK_Q:     cfg_refused <= 1'b1;     // phase 2: quorum only from verified votes
                R_TASK_FLAGS: task_crit <= bus_wdata[0];
                R_RESUME_Q:   cfg_refused <= 1'b1;
                R_IMEM_ADDR:  imem_addr <= bus_wdata[7:0];
                R_IMEM_DATA:  if (wr_ok) imem_addr <= imem_addr + 8'd1;
                R_WAVE_SEL:   begin wave_ch <= bus_wdata[11:8]; wave_addr <= bus_wdata[7:0]; end
                R_WAVE_DATA:  if (wr_ok) wave_addr <= wave_addr + 8'd1;
                R_KEY_ADDR:   key_addr <= bus_wdata[2:0];
                R_KEY_DATA:   if (wr_ok) begin key_mem[key_addr] <= bus_wdata; key_addr <= key_addr + 3'd1; end
                R_RT_RATE:    rt_rate <= bus_wdata[15:0];
                R_RT_DRIFT_LIM: if (cfg_unlock) begin rt_drift_lim <= bus_wdata[15:0]; cfg_unlock <= 1'b0; end else cfg_refused <= 1'b1;
                R_DIAG_DRIFT: diag_drift <= bus_wdata[15:0];
                R_LG_RD_IDX:  lg_rd_idx <= bus_wdata[LEDGER_DEPTH_LOG2-1:0];
                R_HB_PEER:    if (bus_wdata[7:0] != 8'h00 && bus_wdata[7:0] != 8'hFF) hb_peer <= bus_wdata[7:0]; else cfg_refused <= 1'b1;
                R_NOW_S:      now_s <= bus_wdata;
                R_ENV_CFG:    if (cfg_unlock) begin require_aead <= bus_wdata[0]; cfg_unlock <= 1'b0; end else cfg_refused <= 1'b1;
                R_CTRL:       begin if (bus_wdata[1] | bus_wdata[2]) cfg_refused <= 1'b1;
                                    if (bus_wdata[3]) begin if (cfg_unlock) cfg_unlock <= 1'b0; else cfg_refused <= 1'b1; end end
                R_OP_CMD:     cr_op_cmd <= bus_wdata;
                R_SIG_LEN:    cr_sig_len <= bus_wdata[12:0];
                R_VOTE_MEMBER: cr_member <= bus_wdata[3:0];
                R_ROUND_PARAMS: cr_round_params <= bus_wdata[17:0];
                R_HASH_OFF:   cr_hash_off <= bus_wdata[12:0];
                R_HASH_LEN:   cr_hash_len <= bus_wdata[12:0];
                R_LMS_PK_OFF: cr_lms_pk <= bus_wdata[12:0];
                R_LMS_MSG_OFF: cr_lms_mo <= bus_wdata[12:0];
                R_LMS_MSG_LEN: cr_lms_ml <= bus_wdata[12:0];
                R_ML_LEN:     begin ml_msg_len <= bus_wdata[8:0]; ml_ctx_len <= bus_wdata[23:16]; end
                default: ;
                endcase
                if ((bus_addr == R_IMEM_DATA || bus_addr == R_WAVE_DATA || bus_addr == R_KEY_DATA) && !wr_ok) begin
                    wr_refused <= 1'b1; wr_refused_count <= wr_refused_count + 16'd1;
                end
            end
            if (rt_zero) for (ki=0; ki<8; ki=ki+1) key_mem[ki] <= 32'd0;   // zeroize key memory
        end
    end

    wire key_nonzero = |{key_mem[0],key_mem[1],key_mem[2],key_mem[3],key_mem[4],key_mem[5],key_mem[6],key_mem[7]};
    wire [31:0] status = {13'd0, locked_o, sealed_o, rx_busy, crypto_busy, submit_bp, seq_zbusy, mesh_intact, key_nonzero, wr_refused, cfg_refused,
                          lg_vdone, lg_vok, lg_full | lg_ovf, hb_withdrawn, rt_zeroized, rt_allstop,
                          rt_frozen, seq_fault, seq_busy};

    // ---------------- register reads (combinational) ----------------
    always @(*) begin
        bus_rdata = 32'd0;
        case (bus_addr)
        R_ID: bus_rdata = CHIP_ID;
        R_VER: bus_rdata = VERSION;
        R_NODE: bus_rdata = {24'd0, node_addr};
        R_STATUS: bus_rdata = status;
        R_OPER: bus_rdata = {20'd0, appr_task, appr_valid, cfg_unlock, cr_sealed, tok_present};
        R_TB_LO: bus_rdata = timebase[31:0];
        R_TB_HI: bus_rdata = {16'd0, timebase[47:32]};
        R_TASK_ID: bus_rdata = {24'd0, task_id};
        R_TASK_EFF: bus_rdata = {24'd0, task_eff};
        R_TASK_PC: bus_rdata = {24'd0, task_pc};
        R_TASK_MASK: bus_rdata = {16'd0, task_mask};
        R_TASK_Q: bus_rdata = {21'd0, task_q};   // verified votes that apply to the current task
        R_TASK_FLAGS: bus_rdata = {31'd0, task_crit};
        R_GATE_VERDICT: bus_rdata = {gate_pass, 3'd0, gate_qn, gate_eff, gate_task, gate_code};
        R_GATE_PASS: bus_rdata = gate_pc_cnt;
        R_GATE_DENY: bus_rdata = gate_dn_cnt;
        R_GATE_FINAL: bus_rdata = gate_fn_cnt;
        R_RESUME_Q: bus_rdata = {20'd0, resume_quorum_ok, cr_rp == 2'd2 ? cr_votes : 11'd0};
        R_CR_CMD: bus_rdata = {28'd0, 4'd0};
        // [0] busy [7:4] result [11:8] lms_err [12] sealed [15:13] attempts [16] locked [17] zero_verified
        // [18] zero_done [19] key_valid [20] round_open [22:21] round_purpose [23] host access refused
        R_CR_STATUS: bus_rdata = {8'd0, cr_hrefused, cr_rp, cr_ro, cr_kv, cr_zd, cr_zv, cr_locked, cr_att, cr_sealed,
                                  cr_lerr, cr_result, 3'd0, cr_busy};
        R_CRAM_ADDR: bus_rdata = {19'd0, cr_haddr};
        R_CRAM_DATA: bus_rdata = {24'd0, cr_hrdata};
        R_OP_CMD: bus_rdata = cr_op_cmd;
        R_SIG_LEN: bus_rdata = {19'd0, cr_sig_len};
        R_VOTE_MEMBER: bus_rdata = {28'd0, cr_member};
        R_ROUND_PARAMS: bus_rdata = {14'd0, cr_round_params};
        R_VOTES: bus_rdata = {11'd0, votes_quorum, popc11(cr_votes), 5'd0, cr_votes};
        R_ROUND: bus_rdata = cr_rno;
        R_AUTH_CTR: bus_rdata = cr_actr;
        R_AUTH_CNT: bus_rdata = {cr_aok, cr_afail};
        R_HASH_OFF: bus_rdata = {19'd0, cr_hash_off};
        R_HASH_LEN: bus_rdata = {19'd0, cr_hash_len};
        R_LMS_PK_OFF: bus_rdata = {19'd0, cr_lms_pk};
        R_LMS_MSG_OFF: bus_rdata = {19'd0, cr_lms_mo};
        R_LMS_MSG_LEN: bus_rdata = {19'd0, cr_lms_ml};
        R_AEAD_CNT: bus_rdata = {ax_ok, ax_fail};
        R_AEAD_REF: bus_rdata = {ax_nref, ax_drop};
        R_VOTE_CNT: bus_rdata = {cr_vok, cr_vbad};
        R_APPROVAL: bus_rdata = {22'd0, appr_valid, cfg_unlock, appr_task};
        R_SUBMIT_BP: bus_rdata = {16'd0, submit_bp_count};
        R_RT_COAL: bus_rdata = {16'd0, rt_coal};
        R_IMEM_ADDR: bus_rdata = {24'd0, imem_addr};
        R_IMEM_DATA: bus_rdata = imem_rdata;
        R_WAVE_SEL: bus_rdata = {20'd0, wave_ch, wave_addr};
        R_WAVE_DATA: bus_rdata = {16'd0, wave_rdata};
        R_SEQ_STATUS: bus_rdata = {8'd0, seq_pc, seq_fpc, seq_fcode, 1'b0, seq_zbusy, seq_fault, seq_busy};
        R_SEQ_CYCLES: bus_rdata = seq_cycles;
        R_RO_COUNT: bus_rdata = {25'd0, ro_count};
        R_RO_TS: bus_rdata = ro_ts;
        R_RO_DATA: bus_rdata = {12'd0, ro_ch, ro_sample};
        R_RO_DROPS: bus_rdata = {16'd0, ro_drops};
        R_KEY_ADDR: bus_rdata = {29'd0, key_addr};
        R_KEY_STATUS: bus_rdata = {31'd0, key_nonzero};
        R_RT_STATUS: bus_rdata = {16'd0, rt_status};
        R_RT_COUNT: bus_rdata = rt_count;
        R_RT_LAST: bus_rdata = {22'd0, rt_sev, rt_code};
        R_RT_RATE: bus_rdata = {16'd0, rt_rate};
        R_RT_DRIFT_LIM: bus_rdata = {16'd0, rt_drift_lim};
        R_DIAG_DRIFT: bus_rdata = {16'd0, diag_drift};
        R_RT_GLITCH: bus_rdata = {28'd0, rt_glitch};
        R_LG_COUNT: bus_rdata = {{(31-LEDGER_DEPTH_LOG2){1'b0}}, lg_count};
        R_LG_STATUS: bus_rdata = {lg_drop_or[14:0], {(9-LEDGER_DEPTH_LOG2){1'b0}}, lg_bad,
                                  3'd0, lg_vok, lg_vdone, lg_vbusy, lg_ovf, lg_full};
        R_LG_RD_IDX: bus_rdata = {{(32-LEDGER_DEPTH_LOG2){1'b0}}, lg_rd_idx};
        R_ENV_LAST: bus_rdata = {env_eff, env_dst, env_src, env_code};
        R_ENV_ACC: bus_rdata = env_acc;
        R_ENV_REF: bus_rdata = env_ref;
        R_HB_STATUS: bus_rdata = {23'd0, hb_withdrawn, hb_missed};
        R_HB_PEER: bus_rdata = {24'd0, hb_peer};
        R_NOW_S: bus_rdata = now_s;
        R_ENV_CFG: bus_rdata = {31'd0, require_aead};
        R_ENV_SEQ: bus_rdata = env_seq;
        R_ML_STATUS: bus_rdata = {28'd0, ml_valid, ml_from_core, ml_ready, ml_busy};
        default: begin
            if (bus_addr >= R_LG_HASH0 && bus_addr < R_LG_HASH0 + 8'd8)
                bus_rdata = lg_rd_hash[255 - 32*(bus_addr - R_LG_HASH0) -: 32];
            else if (bus_addr >= R_LG_REC0 && bus_addr < R_LG_REC0 + 8'd4)
                bus_rdata = lg_rd_rec[127 - 32*(bus_addr - R_LG_REC0) -: 32];
            else if (bus_addr >= R_LG_TIP0 && bus_addr < R_LG_TIP0 + 8'd8)
                bus_rdata = lg_tip[255 - 32*(bus_addr - R_LG_TIP0) -: 32];
            else if (bus_addr >= R_DIGEST0 && bus_addr < R_DIGEST0 + 8'd8)
                bus_rdata = cr_dig[255 - 32*(bus_addr - R_DIGEST0) -: 32];
            else if (bus_addr >= R_CHAL0 && bus_addr < R_CHAL0 + 8'd8)
                bus_rdata = cr_chal[255 - 32*(bus_addr - R_CHAL0) -: 32];
            else if (bus_addr >= R_ACTION0 && bus_addr < R_ACTION0 + 8'd8)
                bus_rdata = cr_act[255 - 32*(bus_addr - R_ACTION0) -: 32];
        end
        endcase
    end

    assign alert_irq  = rt_av;
    assign frozen_o   = rt_frozen;
    assign all_stop_o = rt_allstop;
    assign zeroize_o  = rt_zero;
    assign crypto_busy = cr_busy;
    assign lg_drop_or = lg_drops | q_drop_total;   // saturating view: any non-zero = drops occurred
    assign sealed_o   = cr_sealed;
    assign locked_o   = cr_locked;
    // the quorum round is consumed when the work it authorised is granted or the all-stop it
    // authorised is cleared
    assign round_consume = (grant && task_round) || (op_stopclr && resume_quorum_ok);
endmodule
`default_nettype wire
