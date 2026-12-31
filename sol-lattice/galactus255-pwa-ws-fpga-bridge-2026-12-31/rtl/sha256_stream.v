// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// sha256_stream: byte-stream SHA-256 front end with FIPS 180-4 padding, around sha256_core.
// start clears state; bytes are accepted when in_valid && in_ready; in_last marks the final
// byte. For an empty message assert finish_empty instead of sending bytes.
`default_nettype none
module sha256_stream (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire         in_valid,
    input  wire [7:0]   in_byte,
    input  wire         in_last,
    input  wire         finish_empty,
    output wire         in_ready,
    output reg          done,
    output reg  [255:0] digest
);
    localparam S_ABS=3'd0, S_CMP=3'd1, S_PAD0=3'd2, S_PADZ=3'd3, S_PADL=3'd4, S_IDLE=3'd5;
    reg [2:0]   st, ret;
    reg [511:0] blk;
    reg [6:0]   cnt;
    reg [63:0]  nbits;
    reg         first;
    reg [2:0]   li;
    reg         core_init, core_next;
    reg [511:0] core_blk;
    wire core_ready, core_dv; wire [255:0] core_dig;
    sha256_core u_core(.clk(clk),.rst(rst),.init(core_init),.next(core_next),.block(core_blk),
                       .ready(core_ready),.digest(core_dig),.digest_valid(core_dv));
    assign in_ready = (st == S_ABS);
    // put one byte into the block buffer; launch compression on the 64th
    task put(input [7:0] b, input [2:0] nxt);
    begin
        blk <= {blk[503:0], b};
        if (cnt == 7'd63) begin
            core_blk <= {blk[503:0], b};
            core_init <= first; core_next <= ~first; first <= 1'b0;
            cnt <= 7'd0; ret <= nxt; st <= S_CMP;
        end else begin
            cnt <= cnt + 7'd1; st <= nxt;
        end
    end
    endtask
    always @(posedge clk) begin
        done <= 1'b0; core_init <= 1'b0; core_next <= 1'b0;
        if (rst) begin
            st <= S_IDLE; ret <= S_IDLE; blk <= 0; cnt <= 0; nbits <= 0; first <= 1'b1; li <= 0;
            core_blk <= 0; digest <= 0;
        end else if (start) begin
            st <= S_ABS; cnt <= 0; nbits <= 0; first <= 1'b1; li <= 0;
        end else case (st)
            S_ABS: begin
                if (finish_empty) st <= S_PAD0;
                else if (in_valid) begin
                    nbits <= nbits + 64'd8;
                    put(in_byte, in_last ? S_PAD0 : S_ABS);
                end
            end
            S_CMP: if (core_dv) begin
                st <= ret;
                if (ret == S_IDLE) begin digest <= core_dig; done <= 1'b1; end
            end
            S_PAD0: put(8'h80, S_PADZ);
            S_PADZ: begin
                if (cnt == 7'd56) begin li <= 3'd0; st <= S_PADL; end
                else put(8'h00, S_PADZ);
            end
            S_PADL: begin
                put(nbits[63 - 8*li -: 8], (li == 3'd7) ? S_IDLE : S_PADL);
                li <= li + 3'd1;
            end
            default: ;
        endcase
    end
endmodule
`default_nettype wire
