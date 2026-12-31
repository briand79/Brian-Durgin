// Formal stub for sha256_core: every output is free (anyseq).
// Sound over-approximation for the ledger claims, which are stated over the
// values the core presents on digest/digest_valid, whatever they are.
`default_nettype none
module sha256_core (
    input  wire         clk,
    input  wire         rst,
    input  wire         init,
    input  wire         next,
    input  wire [511:0] block,
    output wire         ready,
    output wire [255:0] digest,
    output wire         digest_valid
);
    assign ready = $anyseq;
    assign digest = $anyseq;
    assign digest_valid = $anyseq;
endmodule
`default_nettype wire
