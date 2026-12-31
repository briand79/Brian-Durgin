// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// uart_bus_bridge: 8N1 UART to galactus255_top register bus (replaces the phase-1 73-pin parallel bus).
// Host protocol (bytes):  'W' addr d31..24 d23..16 d15..8 d7..0  -> reply 'K'
//                         'R' addr                              -> reply d31..24 .. d7..0
// Unknown command bytes are ignored. No authentication here by design: the bus can only
// request operations; approvals require operator-token / quorum signatures.
`default_nettype none
module uart_bus_bridge #(parameter integer CLKS_PER_BIT = 417,     // 48 MHz / 115200
                        parameter integer FRAME_TIMEOUT_BITS = 32) (
    input  wire        clk,
    input  wire        rst,
    input  wire        uart_rx,
    output reg         uart_tx,
    output reg         bus_we,
    output reg  [7:0]  bus_addr,
    output reg  [31:0] bus_wdata,
    input  wire [31:0] bus_rdata,
    output reg         rx_activity,
    output wire        uart_rx_sync
);
    // ---- receiver ----
    wire rxd;
    cdc_sync_2ff #(.INIT(1'b1)) u_rx_sync (.clk(clk), .rst(1'b0), .din(uart_rx), .dout(rxd));
    assign uart_rx_sync = rxd;
    reg [15:0] rcnt; reg [3:0] rbit; reg [7:0] rsh; reg rbusy, rdone; reg [7:0] rbyte;
    always @(posedge clk) begin
        rdone <= 1'b0;
        if (rst) begin rcnt <= 0; rbit <= 0; rsh <= 0; rbusy <= 0; rbyte <= 0; end
        else if (!rbusy) begin
            if (!rxd) begin rbusy <= 1'b1; rcnt <= CLKS_PER_BIT / 2; rbit <= 4'd0; end
        end else if (rcnt != 0) rcnt <= rcnt - 16'd1;
        else begin
            rcnt <= CLKS_PER_BIT - 1;
            if (rbit == 4'd0) begin if (rxd) rbusy <= 1'b0; rbit <= 4'd1; end          // false start
            else if (rbit <= 4'd8) begin rsh <= {rxd, rsh[7:1]}; rbit <= rbit + 4'd1; end
            else begin rbusy <= 1'b0; if (rxd) begin rbyte <= rsh; rdone <= 1'b1; end end   // stop bit
        end
    end
    // ---- transmitter ----
    reg [15:0] tcnt; reg [3:0] tbit; reg [9:0] tsh; reg tbusy; reg tstart; reg [7:0] tbyte;
    always @(posedge clk) begin
        if (rst) begin uart_tx <= 1'b1; tcnt <= 0; tbit <= 0; tsh <= 10'h3FF; tbusy <= 0; end
        else if (!tbusy) begin
            if (tstart) begin tsh <= {1'b1, tbyte, 1'b0}; tbusy <= 1'b1; tbit <= 4'd0; tcnt <= 0; end
        end else if (tcnt != 0) tcnt <= tcnt - 16'd1;
        else begin
            uart_tx <= tsh[0]; tsh <= {1'b1, tsh[9:1]}; tcnt <= CLKS_PER_BIT - 1;
            if (tbit == 4'd10) begin tbusy <= 1'b0; uart_tx <= 1'b1; end
            tbit <= tbit + 4'd1;
        end
    end
    // ---- command FSM ----
    localparam C_IDLE=3'd0, C_ADDR=3'd1, C_DATA=3'd2, C_EXEC=3'd3, C_TX=3'd4, C_TXW=3'd5, C_W1=3'd6, C_W2=3'd7;
    reg [2:0] cs; reg isw; reg [2:0] n; reg [31:0] rdat;
    // hardened v2: inter-byte frame timeout. While the parser waits for the next byte of a
    // frame (C_ADDR / C_DATA) and no byte completes, count core clocks; after
    // FRAME_TIMEOUT_BITS bit periods the partial frame is dropped and the parser returns to
    // C_IDLE, so a truncated write or a lone 'R' can no longer wedge the bridge until reset.
    localparam integer TIMEOUT_CYCLES = CLKS_PER_BIT * FRAME_TIMEOUT_BITS;
    localparam integer TO_W = 32;
    reg [TO_W-1:0] gap_cnt;
    wire waiting_byte = (cs == C_ADDR) || (cs == C_DATA);
    always @(posedge clk) begin
        bus_we <= 1'b0; tstart <= 1'b0; rx_activity <= rdone;
        if (rst) begin cs <= C_IDLE; isw <= 0; n <= 0; rdat <= 0; bus_addr <= 0; bus_wdata <= 0; tbyte <= 0; gap_cnt <= 0; end
        else if (waiting_byte && !rdone && gap_cnt == TIMEOUT_CYCLES - 1) begin
            cs <= C_IDLE; n <= 3'd0; gap_cnt <= 0;
        end
        else begin
        if (waiting_byte && !rdone) gap_cnt <= gap_cnt + 1'b1; else gap_cnt <= 0;
        case (cs)
            C_IDLE: if (rdone) begin
                if (rbyte == 8'h57) begin isw <= 1'b1; cs <= C_ADDR; end
                else if (rbyte == 8'h52) begin isw <= 1'b0; cs <= C_ADDR; end
            end
            C_ADDR: if (rdone) begin bus_addr <= rbyte; n <= 3'd0; cs <= isw ? C_DATA : C_W1; end
            C_W1: cs <= C_W2;                       // read data path is registered on the board
            C_W2: cs <= C_EXEC;
            C_DATA: if (rdone) begin bus_wdata <= {bus_wdata[23:0], rbyte}; n <= n + 3'd1; if (n == 3'd3) cs <= C_EXEC; end
            C_EXEC: begin
                if (isw) begin bus_we <= 1'b1; tbyte <= 8'h4B; n <= 3'd3; end
                else begin rdat <= bus_rdata; tbyte <= bus_rdata[31:24]; n <= 3'd0; end
                cs <= C_TX;
            end
            C_TX: if (!tbusy && !tstart) begin tstart <= 1'b1; cs <= C_TXW; end
            C_TXW: if (tbusy) begin
                if (n == 3'd3) cs <= C_IDLE;
                else begin n <= n + 3'd1; tbyte <= rdat[23 - 8*n -: 8]; cs <= C_TX; end
            end
            default: cs <= C_IDLE;
        endcase
        end
    end
endmodule
`default_nettype wire
