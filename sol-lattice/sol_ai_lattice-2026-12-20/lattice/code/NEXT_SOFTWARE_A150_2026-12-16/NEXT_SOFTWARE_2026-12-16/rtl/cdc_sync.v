`timescale 1ns/1ps

module sync2 #(
    parameter integer WIDTH = 1,
    parameter [WIDTH-1:0] INIT = {WIDTH{1'b0}}
) (
    input  wire             clk,
    input  wire             rst_n,
    input  wire [WIDTH-1:0] d_async,
    output wire [WIDTH-1:0] q_sync
);
    reg [WIDTH-1:0] meta;
    reg [WIDTH-1:0] sync;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            meta <= INIT;
            sync <= INIT;
        end else begin
            meta <= d_async;
            sync <= meta;
        end
    end
    assign q_sync = sync;
endmodule

module sync_pulse (
    input  wire src_clk,
    input  wire src_rst_n,
    input  wire src_pulse,
    input  wire dst_clk,
    input  wire dst_rst_n,
    output wire dst_pulse
);
    reg toggle;
    always @(posedge src_clk or negedge src_rst_n) begin
        if (!src_rst_n)
            toggle <= 1'b0;
        else if (src_pulse)
            toggle <= ~toggle;
    end
    reg [2:0] dst_pipe;
    always @(posedge dst_clk or negedge dst_rst_n) begin
        if (!dst_rst_n)
            dst_pipe <= 3'b000;
        else
            dst_pipe <= {dst_pipe[1:0], toggle};
    end
    assign dst_pulse = dst_pipe[2] ^ dst_pipe[1];
endmodule

module reset_sync (
    input  wire clk,
    input  wire rst_n_async,
    output wire rst_n_sync
);
    reg [1:0] pipe;
    always @(posedge clk or negedge rst_n_async) begin
        if (!rst_n_async)
            pipe <= 2'b00;
        else
            pipe <= {pipe[0], 1'b1};
    end
    assign rst_n_sync = pipe[1];
endmodule

