`timescale 1ns/1ps

module token_spi_slave (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        tok_sclk_async,
    input  wire        tok_mosi_async,
    input  wire        tok_cs_n_async,
    output reg         tok_miso,

    output reg         cmd_valid,
    output reg  [7:0]  cmd,
    output reg  [8:0]  cmd_act,
    output reg  [3:0]  cmd_law,
    output reg         cmd_critical,
    output reg         cmd_read_only,
    output reg         cmd_loopback_req,
    output reg         frame_error,

    input  wire [31:0] status_word
);
    wire sclk_s, mosi_s, cs_n_s;
    sync2 #(.WIDTH(1), .INIT(1'b0)) sync_sclk
        (.clk(clk), .rst_n(rst_n), .d_async(tok_sclk_async), .q_sync(sclk_s));
    sync2 #(.WIDTH(1), .INIT(1'b0)) sync_mosi
        (.clk(clk), .rst_n(rst_n), .d_async(tok_mosi_async), .q_sync(mosi_s));
    sync2 #(.WIDTH(1), .INIT(1'b1)) sync_cs
        (.clk(clk), .rst_n(rst_n), .d_async(tok_cs_n_async), .q_sync(cs_n_s));

    reg sclk_d, cs_n_d;
    wire sclk_rise =  sclk_s & ~sclk_d;
    wire sclk_fall = ~sclk_s &  sclk_d;
    wire cs_fall   = ~cs_n_s &  cs_n_d;
    wire cs_rise   =  cs_n_s & ~cs_n_d;

    reg [31:0] rx_shift;
    reg [31:0] tx_shift;
    reg [5:0]  bit_cnt;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            sclk_d <= 1'b0; cs_n_d <= 1'b1;
            rx_shift <= 32'd0; tx_shift <= 32'd0; bit_cnt <= 6'd0;
            tok_miso <= 1'b0;
            cmd_valid <= 1'b0; frame_error <= 1'b0;
            cmd <= 8'd0; cmd_act <= 9'd0; cmd_law <= 4'd0;
            cmd_critical <= 1'b0; cmd_read_only <= 1'b0;
            cmd_loopback_req <= 1'b0;
        end else begin
            sclk_d <= sclk_s;
            cs_n_d <= cs_n_s;
            cmd_valid   <= 1'b0;
            frame_error <= 1'b0;

            if (cs_fall) begin
                bit_cnt  <= 6'd0;
                rx_shift <= 32'd0;
                tx_shift <= status_word;
                tok_miso <= status_word[31];
            end else if (cs_rise) begin
                tok_miso <= 1'b0;
                if (bit_cnt == 6'd32) begin
                    cmd_valid        <= 1'b1;
                    cmd              <= rx_shift[31:24];
                    cmd_act          <= rx_shift[23:15];
                    cmd_law          <= rx_shift[14:11];
                    cmd_critical     <= rx_shift[10];
                    cmd_read_only    <= rx_shift[9];
                    cmd_loopback_req <= rx_shift[8];
                end else if (bit_cnt != 6'd0) begin
                    frame_error <= 1'b1;
                end
                bit_cnt <= 6'd0;
            end else if (!cs_n_s) begin
                if (sclk_rise && bit_cnt < 6'd32) begin
                    rx_shift <= {rx_shift[30:0], mosi_s};
                    bit_cnt  <= bit_cnt + 6'd1;
                end
                if (sclk_fall && bit_cnt != 6'd0 && bit_cnt < 6'd32) begin
                    tx_shift <= {tx_shift[30:0], 1'b0};
                    tok_miso <= tx_shift[30];
                end
            end
        end
    end
endmodule
