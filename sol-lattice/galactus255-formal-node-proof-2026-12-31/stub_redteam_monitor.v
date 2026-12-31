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
    input  wire        op_chip_ok,        // operator security chip present (pin)
    input  wire        pin_ok,            // operator PIN valid (pin)
    input  wire        freeze_clear_req,
    input  wire        allstop_clear_req,
    input  wire        quorum_ok,
    output wire         alert_valid,
    output wire  [7:0]  alert_code,
    output wire  [1:0]  alert_sev,
    output wire         frozen,
    output wire         all_stop,
    output wire         zeroize,           // one-cycle pulse
    output wire         zeroized,          // sticky until all-stop is cleared
    output wire  [15:0] alert_status,      // sticky bit per alert code
    output wire  [31:0] alert_count,
    output wire  [3:0]  glitch_count,
    output wire  [15:0] coalesced,         // repeat alerts merged while already frozen
    output wire        mesh_intact
);
    assign alert_valid = $anyseq;
    assign alert_code = $anyseq;
    assign alert_sev = $anyseq;
    assign frozen = $anyseq;
    assign all_stop = $anyseq;
    assign zeroize = $anyseq;
    assign zeroized = $anyseq;
    assign alert_status = $anyseq;
    assign alert_count = $anyseq;
    assign glitch_count = $anyseq;
    assign coalesced = $anyseq;
    assign mesh_intact = $anyseq;
endmodule
