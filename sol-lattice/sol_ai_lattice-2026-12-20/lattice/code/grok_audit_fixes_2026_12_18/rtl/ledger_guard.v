`timescale 1ns/1ps
module ledger_guard #(parameter integer CAPACITY=1024, parameter integer RATE=4) (
    input wire clk, input wire rst_n, input wire req, input wire sig_ok,
    input wire critical, output wire accept, output wire ledger_full
);
    reg [31:0] used;
    reg [31:0] tokens;
    assign ledger_full = used >= CAPACITY;
    assign accept = req && sig_ok && !ledger_full && tokens>0;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin used<=0; tokens<=RATE; end
        else begin
            if (tokens<RATE) tokens<=tokens+1;
            if (accept) begin used<=used+1; tokens<=tokens-1; end
        end
    end
endmodule
