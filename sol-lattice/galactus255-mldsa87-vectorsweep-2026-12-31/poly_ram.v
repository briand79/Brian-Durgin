// poly_ram: shared coefficient RAM, 8192 x 23 bits, synchronous read.
// Design by Brian Joseph Durgin. Code by Muse.
`timescale 1ns/1ps
module poly_ram (
    input  wire        clk,
    input  wire [12:0] addr,
    input  wire        wen,
    input  wire [22:0] wdata,
    output reg  [22:0] rdata
);
    reg [22:0] mem [0:8191];
    always @(posedge clk) begin
        if (wen)
            mem[addr] <= wdata;
        rdata <= mem[addr];
    end
endmodule
