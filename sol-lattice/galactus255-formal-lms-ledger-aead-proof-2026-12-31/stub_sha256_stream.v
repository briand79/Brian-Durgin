// Formal stub for sha256_stream: every output is free (anyseq).
// Sound over-approximation for the lms_verify claims, which are stated over
// the FSM decisions and the done/ok/err outputs, for arbitrary hash results.
`default_nettype none
module sha256_stream (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire         in_valid,
    input  wire [7:0]   in_byte,
    input  wire         in_last,
    input  wire         finish_empty,
    output wire         in_ready,
    output wire         done,
    output wire [255:0] digest
);
    assign in_ready = $anyseq;
    assign done = $anyseq;
    assign digest = $anyseq;
endmodule
`default_nettype wire
