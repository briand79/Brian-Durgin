// Formal stub for chacha20_core: every output is free (anyseq).
// Sound over-approximation for the AEAD claims: the decrypt path is gated by
// the Poly1305 tag comparison in the top module, whatever keystream arrives.
`default_nettype none
module chacha20_core (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [255:0] key,
    input  wire [31:0]  counter,
    input  wire [95:0]  nonce,
    output wire         done,
    output wire [511:0] block_out,
    output wire         busy
);
    assign done = $anyseq;
    assign block_out = $anyseq;
    assign busy = $anyseq;
endmodule
`default_nettype wire
