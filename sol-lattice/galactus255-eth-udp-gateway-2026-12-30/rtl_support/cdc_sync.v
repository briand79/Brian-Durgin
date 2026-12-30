`timescale 1ns/1ps
`default_nettype none
module cdc_sync_2ff #(
    parameter INIT = 1'b0
) (
    input  wire clk,
    input  wire rst,
    input  wire din,
    output wire dout
);
    (* ASYNC_REG = "TRUE", syn_keep = 1 *) reg [1:0] chain = {2{INIT[0]}};
    always @(posedge clk) begin
        if (rst) chain <= {2{INIT[0]}};
        else chain <= {chain[0], din};
    end
    assign dout = chain[1];
endmodule

module cdc_sync_3ff #(
    parameter INIT = 1'b0
) (
    input  wire clk,
    input  wire rst,
    input  wire din,
    output wire dout
);
    (* ASYNC_REG = "TRUE", syn_keep = 1 *) reg [2:0] chain = {3{INIT[0]}};
    always @(posedge clk) begin
        if (rst) chain <= {3{INIT[0]}};
        else chain <= {chain[1:0], din};
    end
    assign dout = chain[2];
endmodule

module cdc_strobe_capture #(
    parameter integer WIDTH = 8,
    parameter integer STAGES = 2
) (
    input  wire             clk,
    input  wire             rst,
    input  wire [WIDTH-1:0] data_in,
    input  wire             strobe_in,
    output reg  [WIDTH-1:0] data_out,
    output reg              valid_out
);
    wire strobe_sync;
    reg  strobe_prev = 1'b0;
    generate
        if (STAGES == 3) begin : g_sync3
            cdc_sync_3ff #(.INIT(1'b0)) u_sync (.clk(clk), .rst(1'b0), .din(strobe_in), .dout(strobe_sync));
        end else begin : g_sync2
            cdc_sync_2ff #(.INIT(1'b0)) u_sync (.clk(clk), .rst(1'b0), .din(strobe_in), .dout(strobe_sync));
        end
    endgenerate
    initial begin
        data_out = {WIDTH{1'b0}};
        valid_out = 1'b0;
    end
    always @(posedge clk) begin
        strobe_prev <= strobe_sync;
        if (rst) begin
            data_out <= {WIDTH{1'b0}};
            valid_out <= 1'b0;
        end else begin
            valid_out <= 1'b0;
            if (strobe_sync && !strobe_prev) begin
                data_out <= data_in;
                valid_out <= 1'b1;
            end
        end
    end
endmodule

module cdc_reset_sync (
    input  wire clk,
    input  wire rst_n,
    input  wire pll_lock,
    output wire rst
);
    wire release_n = rst_n & pll_lock;
    (* ASYNC_REG = "TRUE", syn_keep = 1 *) reg [3:0] chain = 4'hF;
    always @(posedge clk or negedge release_n) begin
        if (!release_n) chain <= 4'hF;
        else chain <= {chain[2:0], 1'b0};
    end
    assign rst = chain[3];
endmodule
`default_nettype wire
