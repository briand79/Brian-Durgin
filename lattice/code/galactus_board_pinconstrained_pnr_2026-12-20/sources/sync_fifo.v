// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// sync_fifo: small synchronous FIFO (event queues in front of the ledger).
`default_nettype none
module sync_fifo #(parameter W = 56, parameter DL2 = 3) (
    input  wire         clk, input wire rst,
    input  wire         push, input wire [W-1:0] din,
    input  wire         pop,  output wire [W-1:0] dout,
    output wire         empty, output wire full,
    output reg  [15:0]  drops,
    output wire [DL2:0] level
);
    reg [W-1:0] mem [0:(1<<DL2)-1];
    reg [DL2:0] wp, rp;
    assign empty = (wp == rp);
    assign full  = (wp[DL2] != rp[DL2]) && (wp[DL2-1:0] == rp[DL2-1:0]);
    assign dout  = mem[rp[DL2-1:0]];
    assign level = wp - rp;
    always @(posedge clk) begin
        if (rst) begin wp <= 0; rp <= 0; drops <= 16'd0; end
        else begin
            if (push) begin
                if (!full || pop) begin mem[wp[DL2-1:0]] <= din; wp <= wp + 1'b1; end
                else if (drops != 16'hFFFF) drops <= drops + 16'd1;
            end
            if (pop && !empty) rp <= rp + 1'b1;
        end
    end
endmodule
`default_nettype wire
