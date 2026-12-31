module sol_lattice_envelope #(
    parameter NONCE_SLOTS_LOG2 = 4
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        rx_valid,
    input  wire [7:0]  rx_data,
    input  wire        rx_last,
    input  wire        auth_ok,          // sampled with the last byte
    input  wire [7:0]  my_addr,
    input  wire [31:0] now_s,
    input  wire        require_aead,
    input  wire        all_stop,
    output wire         verdict_valid,
    output wire  [7:0]  verdict_code,
    output wire  [7:0]  verdict_src,
    output wire  [7:0]  verdict_dst,
    output wire  [31:0] verdict_seq,
    output wire  [7:0]  verdict_effects,
    output wire         deliver,          // accepted for this node
    output wire         allstop_req,      // accepted authenticated 0xFF broadcast all-stop
    output wire  [31:0] accept_count,
    output wire  [31:0] refuse_count,
    // heartbeat watch
    input  wire        hb_tick,          // one per heartbeat period
    input  wire        hb_proof,         // externally verified heartbeat proof
    input  wire [7:0]  hb_peer,          // node whose HEARTBEAT envelopes count as proofs
    input  wire        reenroll,         // operator chip + PIN re-enrolment
    output wire  [7:0]  hb_missed,
    output wire         route_withdrawn,
    output wire         withdraw_event
);
    assign verdict_valid = $anyseq;
    assign verdict_code = $anyseq;
    assign verdict_src = $anyseq;
    assign verdict_dst = $anyseq;
    assign verdict_seq = $anyseq;
    assign verdict_effects = $anyseq;
    assign deliver = $anyseq;
    assign allstop_req = $anyseq;
    assign accept_count = $anyseq;
    assign refuse_count = $anyseq;
    assign hb_missed = $anyseq;
    assign route_withdrawn = $anyseq;
    assign withdraw_event = $anyseq;
endmodule
