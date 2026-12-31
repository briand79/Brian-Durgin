`timescale 1ns/1ps
module q9_advisory_failclosed #(
    parameter integer DATA_WIDTH   = 32,
    parameter integer TIMEOUT_CLKS = 16
) (
    input  wire                  clk,
    input  wire                  reset_n,
    input  wire                  req_valid,
    input  wire                  adv_valid,
    input  wire [DATA_WIDTH-1:0] adv_data,
    input  wire [7:0]            adv_checksum,
    input  wire                  adv_error,
    output reg                   out_valid,
    output reg  [DATA_WIDTH-1:0] out_data,
    output reg                   proceed,
    output reg                   drop,
    output reg  [1:0]            drop_reason,
    output reg                   busy,
    output reg  [1:0]            state
);
    localparam [1:0] IDLE    = 2'd0;
    localparam [1:0] WAIT    = 2'd1;
    localparam [1:0] DECIDED = 2'd2;

    localparam [1:0] REASON_NONE      = 2'd0;
    localparam [1:0] REASON_ERROR     = 2'd1;
    localparam [1:0] REASON_TIMEOUT   = 2'd2;
    localparam [1:0] REASON_MALFORMED = 2'd3;

    reg [31:0] wait_count;

    wire [7:0] byte3 = adv_data[31:24];
    wire [7:0] byte2 = adv_data[23:16];
    wire [7:0] byte1 = adv_data[15:8];
    wire [7:0] byte0 = adv_data[7:0];
    wire [7:0] expected_checksum = byte3 ^ byte2 ^ byte1 ^ byte0;
    wire       checksum_ok = (adv_checksum == expected_checksum);

    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            state       <= IDLE;
            wait_count  <= 32'd0;
            out_valid   <= 1'b0;
            out_data    <= {DATA_WIDTH{1'b0}};
            proceed     <= 1'b0;
            drop        <= 1'b0;
            drop_reason <= REASON_NONE;
            busy        <= 1'b0;
        end else begin
            case (state)
                IDLE: begin
                    out_valid   <= 1'b0;
                    proceed     <= 1'b0;
                    drop        <= 1'b0;
                    drop_reason <= REASON_NONE;
                    busy        <= 1'b0;
                    wait_count  <= 32'd0;
                    if (req_valid) begin
                        state <= WAIT;
                        busy  <= 1'b1;
                    end
                end
                WAIT: begin
                    busy <= 1'b1;
                    if (adv_valid && adv_error) begin
                        out_valid   <= 1'b0;
                        proceed     <= 1'b1;
                        drop        <= 1'b1;
                        drop_reason <= REASON_ERROR;
                        state       <= DECIDED;
                    end else if (adv_valid && !checksum_ok) begin
                        out_valid   <= 1'b0;
                        proceed     <= 1'b1;
                        drop        <= 1'b1;
                        drop_reason <= REASON_MALFORMED;
                        state       <= DECIDED;
                    end else if (adv_valid) begin
                        out_valid   <= 1'b1;
                        out_data    <= adv_data;
                        proceed     <= 1'b1;
                        drop        <= 1'b0;
                        drop_reason <= REASON_NONE;
                        state       <= DECIDED;
                    end else if (wait_count >= TIMEOUT_CLKS[31:0]) begin
                        out_valid   <= 1'b0;
                        proceed     <= 1'b1;
                        drop        <= 1'b1;
                        drop_reason <= REASON_TIMEOUT;
                        state       <= DECIDED;
                    end else begin
                        wait_count <= wait_count + 32'd1;
                    end
                end
                DECIDED: begin
                    out_valid   <= 1'b0;
                    proceed     <= 1'b0;
                    drop        <= 1'b0;
                    drop_reason <= REASON_NONE;
                    busy        <= 1'b0;
                    wait_count  <= 32'd0;
                    state       <= IDLE;
                end
                default: begin
                    state <= IDLE;
                    busy  <= 1'b0;
                end
            endcase
        end
    end
endmodule
