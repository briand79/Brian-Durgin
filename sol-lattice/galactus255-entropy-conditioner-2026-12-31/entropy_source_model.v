// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// entropy_source_model: SIMULATION MODEL ONLY. This module is not an entropy
// source and creates no real entropy. It stands in for the board entropy
// source that a real build would connect to the conditioner, in exactly the
// place where galactus255_board.v today feeds galactus_crypto.entropy_in
// from a free-running 128-bit LFSR placeholder and galactus_crypto.v calls
// entropy_in a board placeholder.
// The model reuses that same placeholder polynomial (taps 127, 125, 100, 98)
// and the same default seed as galactus255_board.v, shifted out one bit at a
// time, MSB first, so simulations are deterministic and reproducible. A
// seeded LFSR is fully predictable: never use this module, its seed, or its
// output as entropy in any real system. Real entropy is silicon (a physical
// noise source characterised per SP 800-90B) and is build mode, not coding.
`default_nettype none
module entropy_source_model #(
    parameter [127:0] SEED = 128'h9E3779B97F4A7C15F39CC0605CEDC834
) (
    input  wire clk,
    input  wire rst,
    input  wire enable,        // advance and present a bit while high
    output wire raw_bit,       // model bit for this cycle (state MSB)
    output wire raw_valid      // high while enable is high
);
    reg [127:0] lfsr;
    wire fb = lfsr[127] ^ lfsr[125] ^ lfsr[100] ^ lfsr[98];
    assign raw_bit = lfsr[127];
    assign raw_valid = enable;
    always @(posedge clk) begin
        if (rst) lfsr <= SEED;
        else if (enable) lfsr <= {lfsr[126:0], fb};
    end
endmodule
`default_nettype wire
