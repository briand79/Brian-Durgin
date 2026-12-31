// Galactus-255 / Quantum Nine Prime — Brian Joseph Durgin (design, Eight Laws, architecture).
// Code by Muse. Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
// sol_lattice_envelope_mldsa: WS1 integration wrapper (2026-12-31).
//
// Wires the C1 on-chip ML-DSA-87 verify core (mldsa87_verify_top, package
// galactus255-mldsa87-verify-2026-12-31) into sol_lattice_envelope in place of
// the envelope's external auth_ok input, which the envelope's own header
// describes as a simulation stand-in driven by an upstream engine. On the real
// path in this wrapper there is no external auth input: the envelope's auth_ok
// port is driven by the verify core's verdict.
//
// How the verdict reaches the envelope: the host loads the public key,
// signature, message and context into the verify core through the core's own
// byte-load interface (exposed here as v_load_*), sets v_msg_len / v_ctx_len
// and pulses v_start. When the core pulses v_done, this wrapper captures
// v_valid into a one-shot authorisation register (auth_hold / auth_ready).
// The envelope samples its auth input with the last byte of a datagram, so
// the host streams the envelope after the verification completes; the first
// rx_last consumes the held verdict (auth_ready clears), so one verification
// authorises exactly one envelope and a stale verdict can never authorise a
// later datagram. Starting a new verification or pulsing v_load_clear also
// drops any held verdict. If no verdict is held when a datagram ends, the
// envelope sees auth = 0 and refuses it with V_AUTH, exactly as it did when
// the external input was held low.
//
// Test override: auth_override_en / auth_override_val exist ONLY so the
// envelope's existing testbenches and directed envelope checks can be run
// through this integrated wrapper without a ~348k-cycle ML-DSA verification
// per packet. When auth_override_en is 1, the envelope's auth input is
// auth_override_val and the verify core path is bypassed. On the real path
// auth_override_en is tied 0. The override is not connected to the verify
// core and cannot make the core report a signature valid.
//
// The signed message for an envelope is application-defined (the envelope
// wire format carries no signature field); this wrapper deliberately does
// not invent a binding between datagram bytes and the verified message.
// The host presents the message bytes to the verify core over v_load_*
// (sel 2) exactly as it does for the standalone core.
//
// Paper/simulation RTL only: nothing here has been synthesised, placed,
// routed, flashed or run on silicon.
`timescale 1ns/1ps
`default_nettype none
module sol_lattice_envelope_mldsa #(
    parameter NONCE_SLOTS_LOG2 = 4
) (
    input  wire        clk,
    input  wire        rst,
    // envelope byte stream
    input  wire        rx_valid,
    input  wire [7:0]  rx_data,
    input  wire        rx_last,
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
    // ---- one-shot verdict hold -------------------------------------------------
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

    wire env_auth_ok = auth_override_en ? auth_override_val
                                        : (auth_ready & auth_from_core);

    // ---- ML-DSA-87 verify core (C1) -------------------------------------------
    mldsa87_verify_top u_verify (
        .clk(clk), .rst(rst),
        .load_clear(v_load_clear), .load_valid(v_load_valid),
        .load_sel(v_load_sel), .load_byte(v_load_byte),
        .msg_len(v_msg_len), .ctx_len(v_ctx_len), .start(v_start),
        .busy(v_busy), .done(v_done), .valid(v_valid)
    );

    // ---- envelope, auth now driven by the verify core --------------------------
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
