module sync_fifo #(parameter W = 56, parameter DL2 = 3) (
    input  wire         clk, input wire rst,
    input  wire         push, input wire [W-1:0] din,
    input  wire         pop,  output wire [W-1:0] dout,
    output wire         empty, output wire full,
    output wire  [15:0]  drops,
    output wire [DL2:0] level
);
    assign dout = $anyseq;
    assign empty = $anyseq;
    assign full = $anyseq;
    assign drops = $anyseq;
    assign level = $anyseq;
endmodule
