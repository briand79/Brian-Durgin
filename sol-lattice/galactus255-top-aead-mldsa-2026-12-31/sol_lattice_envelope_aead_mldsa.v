// Galactus-255 / Quantum Nine Prime — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
// sol_lattice_envelope_aead_mldsa: AEAD ^ ML-DSA-87 envelope wrapper (2026-12-31).
//
// Variant of the WS1 integration wrapper (sol_lattice_envelope_mldsa, package
// galactus255-envelope-mldsa-integration-2026-12-31, which is NOT modified by
// this package). The WS1 wrapper drives the envelope's auth_ok from the
// ML-DSA-87 verify core alone. This variant implements the board-top ruling
// of 2026-12-31: at the board top's envelope input a datagram must pass BOTH
// authentications, so the envelope's auth_ok is
//
//     auth_ok = aead_auth AND (held ML-DSA-87 verdict)
//
// where aead_auth is the AEAD front end's output auth (sol_lattice_aead_rx
// out_auth: 1 only for a datagram the front end authenticated and decrypted;
// the front end emits nothing at all for a tag failure or a replayed nonce,
// so such datagrams never reach this wrapper). Neither authentication alone
// admits a datagram: an AEAD-authenticated datagram with no (or an invalid)
// ML-DSA verdict is refused V_AUTH, and a verified datagram the AEAD front
// end did not authenticate is refused V_AUTH as well (a plaintext datagram
// is refused V_PLAIN first, by the envelope's own check order).
//
// The ML-DSA side keeps the WS1 one-shot semantics exactly: the host loads
// public key, signature, message and context into the verify core over the
// core's own byte-load interface (exposed here as v_load_*), sets
// v_msg_len / v_ctx_len and pulses v_start. When the core pulses v_done,
// the verdict is captured into a one-shot hold register (auth_ready /
// auth_from_core). The first rx_last on this wrapper's (post-AEAD) byte
// stream consumes the held verdict, so one verification authorises exactly
// one envelope; a new load or verification drops any held verdict. Because
// the AEAD front end emits nothing for a datagram it refuses, an
// AEAD-refused datagram does NOT consume the held verdict.
//
// Test override: auth_override_en / auth_override_val exist ONLY so the
// envelope's existing testbenches and directed envelope checks can run
// through this wrapper without a ~348k-cycle ML-DSA verification per
// packet. When auth_override_en is 1, the held-verdict term above is
// replaced by auth_override_val; the AEAD term still applies, so a
// regression bench drives aead_auth = 1 for authenticated traffic. On the
// real path auth_override_en is tied 0. The override is not connected to
// the verify core and cannot make the core report a signature valid.
//
// The envelope instantiated here is the self-contained-CI copy
// (galactus255-selfcontained-ci-2026-12-30/rtl/sol_lattice_envelope.v), the
// copy wired into galactus255_top.v of record whose bench this package
// updates; the WS1 wrapper wraps the gateway package's copy. The port list
// is identical, so this variant drops onto either copy unchanged.
//
// The signed message for an envelope is application-defined (the envelope
// wire format carries no signature field); as in WS1, this wrapper
// deliberately does not invent a binding between datagram bytes and the
// verified message. The host presents the message bytes to the verify core
// over v_load_* (sel 2) exactly as for the standalone core.
//
// Paper/simulation RTL only: nothing here has been flashed or run on
// silicon.
`timescale 1ns/1ps
`default_nettype none
module sol_lattice_envelope_aead_mldsa #(
    parameter NONCE_SLOTS_LOG2 = 4
) (
    input  wire        clk,
    input  wire        rst,
    // envelope byte stream (post-AEAD stream at the board top)
    input  wire        rx_valid,
    input  wire [7:0]  rx_data,
    input  wire        rx_last,
    // AEAD front-end authentication for this datagram (sampled with rx_last)
    input  wire        aead_auth,
    // envelope configuration / status inputs
    input  wire [7:0]  my_addr,
    input  wire [31:0] now_s,
    input  wire        require_aead,
    input  wire        all_stop,
    input  wire        hb_tick,
    input  wire        hb_proof,
    input  wire [7:0]  hb_peer,
    input  wire        reenroll,
    // ML-DSA-87 verify core host interface (load, then start)
    input  wire        v_load_clear,
    input  wire        v_load_valid,
    input  wire [1:0]  v_load_sel,
    input  wire [7:0]  v_load_byte,
    input  wire [8:0]  v_msg_len,
    input  wire [7:0]  v_ctx_len,
    input  wire        v_start,
    // test override (see header; tie auth_override_en = 0 on the real path)
    input  wire        auth_override_en,
    input  wire        auth_override_val,
    // envelope outputs
    output wire        verdict_valid,
    output wire [7:0]  verdict_code,
    output wire [7:0]  verdict_src,
    output wire [7:0]  verdict_dst,
    output wire [31:0] verdict_seq,
    output wire [7:0]  verdict_effects,
    output wire        deliver,
    output wire        allstop_req,
    output wire [31:0] accept_count,
    output wire [31:0] refuse_count,
    output wire [7:0]  hb_missed,
    output wire        route_withdrawn,
    output wire        withdraw_event,
    // verify core status
    output wire        v_busy,
    output wire        v_done,
    output wire        v_valid,
    output reg         auth_ready,     // a core verdict is held for the next envelope
    output reg         auth_from_core  // the held verdict itself (core's valid)
);
    // ---- one-shot verdict hold (WS1 semantics, unchanged) ----------------------
    // v_done is a one-cycle pulse; v_valid holds the verdict from that pulse
    // until the next v_start. Capture both into the hold register on v_done.
    always @(posedge clk) begin
        if (rst) begin
            auth_ready     <= 1'b0;
            auth_from_core <= 1'b0;
        end else begin
            if (v_done) begin
                auth_from_core <= v_valid;
                auth_ready     <= 1'b1;
            end
            // a new load/verification supersedes any held verdict
            if (v_load_clear || v_start)
                auth_ready <= 1'b0;
            // the envelope samples auth with the last byte: consume the hold
            if (rx_valid && rx_last)
                auth_ready <= 1'b0;
        end
    end

    // ---- the ruling: BOTH authentications required ------------------------------
    wire mldsa_term  = auth_override_en ? auth_override_val
                                        : (auth_ready & auth_from_core);
    wire env_auth_ok = aead_auth & mldsa_term;

    // ---- ML-DSA-87 verify core (C1) -------------------------------------------
    mldsa87_verify_top u_verify (
        .clk(clk), .rst(rst),
        .load_clear(v_load_clear), .load_valid(v_load_valid),
        .load_sel(v_load_sel), .load_byte(v_load_byte),
        .msg_len(v_msg_len), .ctx_len(v_ctx_len), .start(v_start),
        .busy(v_busy), .done(v_done), .valid(v_valid)
    );

    // ---- envelope, auth now the AND of AEAD and the verify core ----------------
    sol_lattice_envelope #(.NONCE_SLOTS_LOG2(NONCE_SLOTS_LOG2)) u_env (
        .clk(clk), .rst(rst),
        .rx_valid(rx_valid), .rx_data(rx_data), .rx_last(rx_last),
        .auth_ok(env_auth_ok),
        .my_addr(my_addr), .now_s(now_s), .require_aead(require_aead),
        .all_stop(all_stop),
        .verdict_valid(verdict_valid), .verdict_code(verdict_code),
        .verdict_src(verdict_src), .verdict_dst(verdict_dst),
        .verdict_seq(verdict_seq), .verdict_effects(verdict_effects),
        .deliver(deliver), .allstop_req(allstop_req),
        .accept_count(accept_count), .refuse_count(refuse_count),
        .hb_tick(hb_tick), .hb_proof(hb_proof), .hb_peer(hb_peer),
        .reenroll(reenroll), .hb_missed(hb_missed),
        .route_withdrawn(route_withdrawn), .withdraw_event(withdraw_event)
    );
endmodule
`default_nettype wire
