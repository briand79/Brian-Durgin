// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// redteam_monitor: DEFENSIVE red-team alert block inside the processing chip.
// Inputs: voltage/clock/temperature glitch sensors, tamper-mesh continuity, unknown-opcode
// and undeclared-access flags, a rate ceiling, and a diagnostic-drift watch.
// Any alert -> alert event + proposals frozen. Severe tamper (mesh break, or repeated
// fault injection reaching GLITCH_SEVERE glitches) -> ALL-STOP + ZEROIZE of key and
// waveform/program memories. Only operator-chip present + PIN-valid clears a freeze;
// clearing ALL-STOP additionally needs a 7-of-11 quorum (Sol Lattice quorum-backed resume).
// Never offensive: it only observes, refuses, freezes, stops and zeroizes.
// 2027-01-02 (F1 fix, ruling of Brian Durgin): a completed host-commanded crypto
// zeroize also sets the zeroized latch, via the host_zeroize_done pulse input, so
// STATUS bit 4 reflects either zeroize path. It clears the same way as before:
// only when all-stop clears.
`default_nettype none
module redteam_monitor #(
    parameter RATE_WINDOW_LOG2 = 12,
    parameter [3:0] GLITCH_SEVERE = 4'd4,
    parameter integer SENSORS_SYNCED = 0
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        glitch_volt,       // async sensor flags, active high
    input  wire        glitch_clk,
    input  wire        glitch_temp,
    input  wire        mesh_ok,           // tamper-mesh continuity, 1 = intact
    input  wire        unknown_opcode,    // pulse from sequencer
    input  wire        undeclared_access, // pulse from sequencer / bus guard
    input  wire        rate_event,        // pulse per task submission / envelope
    input  wire [15:0] rate_limit,        // max events per 2^RATE_WINDOW_LOG2 cycles
    input  wire [15:0] drift_value,       // diagnostic calibration drift (Hz/h)
    input  wire [15:0] drift_limit,       // pass line (10 kHz/h)
    input  wire        ext_allstop,       // authenticated 0xFF broadcast all-stop
    input  wire        host_zeroize_done, // one-cycle pulse: host-commanded crypto zeroize completed (done + verified)
    input  wire        op_chip_ok,        // operator security chip present (pin)
    input  wire        pin_ok,            // operator PIN valid (pin)
    input  wire        freeze_clear_req,
    input  wire        allstop_clear_req,
    input  wire        quorum_ok,
    output reg         alert_valid,
    output reg  [7:0]  alert_code,
    output reg  [1:0]  alert_sev,
    output reg         frozen,
    output reg         all_stop,
    output reg         zeroize,           // one-cycle pulse
    output reg         zeroized,          // sticky until all-stop is cleared; set by severe tamper or a completed host-commanded zeroize
    output reg  [15:0] alert_status,      // sticky bit per alert code
    output reg  [31:0] alert_count,
    output reg  [3:0]  glitch_count,
    output reg  [15:0] coalesced,         // repeat alerts merged while already frozen
    output wire        mesh_intact
);
    localparam A_VOLT=1, A_CLK=2, A_TEMP=3, A_MESH=4, A_OPCODE=5, A_UNDECL=6, A_RATE=7,
               A_DRIFT=8, A_ESCAL=9, A_EXTSTOP=10, A_CLRREF=11, A_FRZCLR=12, A_STOPCLR=13;

    wire v_s, c_s, t_s;
    reg pv, pc, pt, pm, pd;
    generate
        if (SENSORS_SYNCED == 0) begin : g_sync
            cdc_sync_3ff #(.INIT(1'b0)) u_gv (.clk(clk), .rst(rst), .din(glitch_volt), .dout(v_s));
            cdc_sync_3ff #(.INIT(1'b0)) u_gc (.clk(clk), .rst(rst), .din(glitch_clk), .dout(c_s));
            cdc_sync_3ff #(.INIT(1'b0)) u_gt (.clk(clk), .rst(rst), .din(glitch_temp), .dout(t_s));
            cdc_sync_3ff #(.INIT(1'b1)) u_mesh (.clk(clk), .rst(rst), .din(mesh_ok), .dout(mesh_intact));
        end else begin : g_presynced
            assign v_s = glitch_volt;
            assign c_s = glitch_clk;
            assign t_s = glitch_temp;
            assign mesh_intact = mesh_ok;
        end
    endgenerate
    wire drift_bad = (drift_value > drift_limit);
    wire rise_v = v_s & ~pv, rise_c = c_s & ~pc, rise_t = t_s & ~pt;
    wire rise_mesh_break = ~mesh_intact & pm;
    wire rise_drift = drift_bad & ~pd;
    wire quiet = mesh_intact & ~v_s & ~c_s & ~t_s & ~drift_bad;
    wire op_ok = op_chip_ok & pin_ok;

    // rate ceiling
    reg [RATE_WINDOW_LOG2-1:0] win;
    reg [15:0] rate_cnt;
    reg rate_tripped;
    wire rate_trip = rate_event && !rate_tripped && (rate_cnt >= rate_limit);

    wire [3:0] nglitch = rise_v + rise_c + rise_t;
    wire [4:0] gsum = glitch_count + nglitch;
    wire escalate = (nglitch != 0) && (glitch_count < GLITCH_SEVERE) && (gsum >= GLITCH_SEVERE);

    wire clr_frz_ok  = freeze_clear_req  && op_ok && quiet && !all_stop;
    wire clr_stop_ok = allstop_clear_req && op_ok && quorum_ok && quiet;
    wire clr_refused = (freeze_clear_req && !clr_frz_ok) || (allstop_clear_req && !clr_stop_ok);
    wire severe = rise_mesh_break | escalate;

    reg [15:0] pend;
    wire [15:0] new_ev = ({15'd0,1'b0} |
        (rise_v << A_VOLT) | (rise_c << A_CLK) | (rise_t << A_TEMP) | (rise_mesh_break << A_MESH) |
        (unknown_opcode << A_OPCODE) | (undeclared_access << A_UNDECL) | (rate_trip << A_RATE) |
        (rise_drift << A_DRIFT) | (escalate << A_ESCAL) | (ext_allstop << A_EXTSTOP) |
        (clr_refused << A_CLRREF) | (clr_frz_ok << A_FRZCLR) | (clr_stop_ok << A_STOPCLR));
    // anti-storm: a repeat of an already-recorded freeze-class alert while still frozen is
    // coalesced (counted, not re-emitted). Severe, all-stop and clear events are never coalesced.
    wire [15:0] coalesce_mask = frozen ? (alert_status & 16'h01EE) : 16'd0;
    wire [15:0] emit_ev = new_ev & ~coalesce_mask;
    wire [4:0]  n_coal = (new_ev[1]&coalesce_mask[1]) + (new_ev[2]&coalesce_mask[2]) + (new_ev[3]&coalesce_mask[3]) +
                         (new_ev[5]&coalesce_mask[5]) + (new_ev[6]&coalesce_mask[6]) + (new_ev[7]&coalesce_mask[7]) +
                         (new_ev[8]&coalesce_mask[8]);
    wire [15:0] allp = pend | emit_ev;

    // emission priority: most severe first
    reg [3:0] pick; reg any;
    always @(*) begin
        any = 1'b1;
        if      (allp[A_MESH])    pick = A_MESH;
        else if (allp[A_ESCAL])   pick = A_ESCAL;
        else if (allp[A_EXTSTOP]) pick = A_EXTSTOP;
        else if (allp[A_VOLT])    pick = A_VOLT;
        else if (allp[A_CLK])     pick = A_CLK;
        else if (allp[A_TEMP])    pick = A_TEMP;
        else if (allp[A_OPCODE])  pick = A_OPCODE;
        else if (allp[A_UNDECL])  pick = A_UNDECL;
        else if (allp[A_RATE])    pick = A_RATE;
        else if (allp[A_DRIFT])   pick = A_DRIFT;
        else if (allp[A_CLRREF])  pick = A_CLRREF;
        else if (allp[A_FRZCLR])  pick = A_FRZCLR;
        else if (allp[A_STOPCLR]) pick = A_STOPCLR;
        else begin pick = 4'd0; any = 1'b0; end
    end
    function [1:0] sev_of(input [3:0] c);
        case (c)
            A_MESH, A_ESCAL: sev_of = 2'd3;      // all-stop + zeroize
            A_EXTSTOP:       sev_of = 2'd2;      // all-stop
            A_FRZCLR, A_STOPCLR: sev_of = 2'd0;  // info
            default:         sev_of = 2'd1;      // alert + freeze
        endcase
    endfunction

    always @(posedge clk) begin
        alert_valid <= 1'b0;
        zeroize <= 1'b0;
        if (rst) begin
            pv<=0; pc<=0; pt<=0; pm<=1'b1; pd<=0;
            frozen <= 1'b0; all_stop <= 1'b0; zeroized <= 1'b0;
            alert_status <= 16'd0; alert_count <= 0; glitch_count <= 4'd0;
            alert_code <= 8'd0; alert_sev <= 2'd0; pend <= 16'd0; coalesced <= 16'd0;
            win <= 0; rate_cnt <= 16'd0; rate_tripped <= 1'b0;
        end else begin
            pv<=v_s; pc<=c_s; pt<=t_s; pm<=mesh_intact; pd<=drift_bad;
            // rate window
            win <= win + 1'b1;
            if (win == {RATE_WINDOW_LOG2{1'b1}}) begin rate_cnt <= 16'd0; rate_tripped <= 1'b0; end
            else if (rate_event) begin
                if (rate_cnt != 16'hFFFF) rate_cnt <= rate_cnt + 16'd1;
                if (rate_trip) rate_tripped <= 1'b1;
            end
            if (nglitch != 0) glitch_count <= (gsum > 5'd15) ? 4'd15 : gsum[3:0];
            // actions take effect immediately (same cycle as detection)
            if (rise_v | rise_c | rise_t | unknown_opcode | undeclared_access | rate_trip | rise_drift)
                frozen <= 1'b1;
            if (ext_allstop) begin all_stop <= 1'b1; frozen <= 1'b1; end
            if (severe) begin all_stop <= 1'b1; frozen <= 1'b1; zeroize <= 1'b1; zeroized <= 1'b1; end
            if (host_zeroize_done) zeroized <= 1'b1;   // host-commanded zeroize completed: latch only (no all-stop, no zeroize pulse)
            if (clr_frz_ok && !severe && (new_ev & ~(16'd1<<A_FRZCLR)) == 16'd0) frozen <= 1'b0;
            if (clr_stop_ok && !severe && !ext_allstop) begin
                all_stop <= 1'b0; frozen <= 1'b0; zeroized <= 1'b0; glitch_count <= 4'd0;
            end
            // event emission (one per cycle, none lost)
            alert_status <= alert_status | new_ev;
            if (n_coal != 0 && coalesced != 16'hFFFF) coalesced <= coalesced + n_coal;
            if (any) begin
                alert_valid <= 1'b1; alert_code <= {4'd0,pick}; alert_sev <= sev_of(pick);
                alert_count <= alert_count + 1;
                pend <= allp & ~(16'd1 << pick);
            end else pend <= allp;
        end
    end
endmodule
`default_nettype wire
