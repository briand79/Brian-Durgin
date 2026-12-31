// Formal stub for poly1305_core: every output is free (anyseq).
// Sound over-approximation for the AEAD claims, which are stated over the
// tag value the core presents on tag/tag_valid, whatever it is: the claims
// only require that a write or a successful done follows a tag comparison
// the top module itself performed against tag_in.
`default_nettype none
module poly1305_core (
    input  wire         clk,
    input  wire         rst,
    input  wire         init,
    input  wire [255:0] key,
    input  wire         absorb,
    input  wire [127:0] blk,
    input  wire [4:0]   blk_len,
    input  wire         finish,
    output wire         ready,
    output wire         tag_valid,
    output wire [127:0] tag
);
    assign ready = $anyseq;
    assign tag_valid = $anyseq;
    assign tag = $anyseq;
endmodule
`default_nettype wire
