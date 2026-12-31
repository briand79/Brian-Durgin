// ntt_engine: in-place 256-point NTT / inverse NTT over Z_8380417 in poly_ram.
// Design by Brian Joseph Durgin. Code by Muse.
// Mirrors the FIPS 204 NTT butterfly ordering: forward uses
// zeta = 1753^bitrev8(k) for k = 1..255 with lengths 128, 64, ..., 1;
// inverse walks k = 255..0 with negated zetas, lengths 1, 2, ..., 128, and
// scales every coefficient by 8347681. The engine is checked end to end
// against naive negacyclic polynomial multiplication (see tb_ntt).
`timescale 1ns/1ps
module ntt_engine (
    input  wire        clk,
    input  wire        rst,
    input  wire        start,
    input  wire        inverse,
    input  wire [12:0] base,
    output reg         busy,
    output reg         done,
    output reg  [12:0] ram_addr,
    output reg         ram_wen,
    output reg  [22:0] ram_wdata,
    input  wire [22:0] ram_rdata
);
    localparam Q = 23'd8380417;
    localparam S_IDLE = 4'd0;
    localparam S_BFA  = 4'd1;
    localparam S_BFB  = 4'd2;
    localparam S_BFC  = 4'd3;
    localparam S_BFD  = 4'd4;
    localparam S_BFE  = 4'd5;
    localparam S_BFF  = 4'd6;
    localparam S_SCA  = 4'd7;
    localparam S_SCB  = 4'd8;
    localparam S_SCC  = 4'd9;
    localparam S_SCD  = 4'd10;

    reg [3:0] state;
    reg inv;
    reg [8:0] len;
    reg [8:0] startpos;
    reg [8:0] j;
    reg [8:0] k;
    reg group_start;
    reg [22:0] zeta_use;
    reg [22:0] aj;
    reg [22:0] ajl;
    reg [8:0] idx;

    wire [7:0] rom_addr;
    wire [22:0] rom_data;
    assign rom_addr = inv ? (k[7:0] - 8'd1) : (k[7:0] + 8'd1);
    ntt_zeta_rom rom (.addr(rom_addr), .data(rom_data));

    wire [45:0] prod = zeta_use * ajl;
    wire [22:0] prod_mod = prod % Q;
    wire [22:0] fwd_hi = (aj >= prod_mod) ? (aj - prod_mod) : (aj + Q - prod_mod);
    wire [23:0] fwd_lo_sum = aj + prod_mod;
    wire [22:0] fwd_lo = (fwd_lo_sum >= Q) ? (fwd_lo_sum - Q) : fwd_lo_sum[22:0];

    wire [22:0] diff = (aj >= ajl) ? (aj - ajl) : (aj + Q - ajl);
    wire [45:0] prod_i = zeta_use * diff;
    wire [22:0] prod_i_mod = prod_i % Q;
    wire [23:0] inv_hi_sum = aj + ajl;
    wire [22:0] inv_hi = (inv_hi_sum >= Q) ? (inv_hi_sum - Q) : inv_hi_sum[22:0];

    wire [45:0] prod_s = ram_rdata * 23'd8347681;
    wire [22:0] prod_s_mod = prod_s % Q;

    always @(posedge clk) begin
        if (rst) begin
            state <= S_IDLE;
            busy <= 1'b0;
            done <= 1'b0;
            ram_wen <= 1'b0;
        end else begin
            done <= 1'b0;
            ram_wen <= 1'b0;
            case (state)
                S_IDLE: begin
                    busy <= 1'b0;
                    if (start) begin
                        busy <= 1'b1;
                        inv <= inverse;
                        len <= inverse ? 9'd1 : 9'd128;
                        startpos <= 9'd0;
                        j <= 9'd0;
                        k <= inverse ? 9'd256 : 9'd0;
                        group_start <= 1'b1;
                        state <= S_BFA;
                    end
                end
                S_BFA: begin
                    if (group_start) begin
                        zeta_use <= inv ? ((rom_data == 23'd0) ? 23'd0 : (Q - rom_data)) : rom_data;
                        k <= inv ? (k - 9'd1) : (k + 9'd1);
                        group_start <= 1'b0;
                    end
                    ram_addr <= base + {4'd0, j};
                    state <= S_BFB;
                end
                S_BFB: begin
                    ram_addr <= base + {4'd0, j} + {4'd0, len};
                    state <= S_BFC;
                end
                S_BFC: begin
                    aj <= ram_rdata;
                    state <= S_BFD;
                end
                S_BFD: begin
                    ajl <= ram_rdata;
                    state <= S_BFE;
                end
                S_BFE: begin
                    ram_addr <= base + {4'd0, j};
                    ram_wen <= 1'b1;
                    ram_wdata <= inv ? inv_hi : fwd_lo;
                    state <= S_BFF;
                end
                S_BFF: begin
                    ram_addr <= base + {4'd0, j} + {4'd0, len};
                    ram_wen <= 1'b1;
                    ram_wdata <= inv ? prod_i_mod : fwd_hi;
                    if (j + 9'd1 < startpos + len) begin
                        j <= j + 9'd1;
                        state <= S_BFA;
                    end else if (startpos + (len << 1) < 9'd256) begin
                        startpos <= startpos + (len << 1);
                        j <= startpos + (len << 1);
                        group_start <= 1'b1;
                        state <= S_BFA;
                    end else if (inv) begin
                        if (len == 9'd128) begin
                            idx <= 9'd0;
                            state <= S_SCA;
                        end else begin
                            len <= len << 1;
                            startpos <= 9'd0;
                            j <= 9'd0;
                            group_start <= 1'b1;
                            state <= S_BFA;
                        end
                    end else begin
                        if (len == 9'd1) begin
                            busy <= 1'b0;
                            done <= 1'b1;
                            state <= S_IDLE;
                        end else begin
                            len <= len >> 1;
                            startpos <= 9'd0;
                            j <= 9'd0;
                            group_start <= 1'b1;
                            state <= S_BFA;
                        end
                    end
                end
                S_SCA: begin
                    ram_addr <= base + {4'd0, idx};
                    state <= S_SCB;
                end
                S_SCB: begin
                    state <= S_SCC;
                end
                S_SCC: begin
                    ram_addr <= base + {4'd0, idx};
                    ram_wen <= 1'b1;
                    ram_wdata <= prod_s_mod;
                    state <= S_SCD;
                end
                S_SCD: begin
                    if (idx == 9'd255) begin
                        busy <= 1'b0;
                        done <= 1'b1;
                        state <= S_IDLE;
                    end else begin
                        idx <= idx + 9'd1;
                        state <= S_SCA;
                    end
                end
                default: state <= S_IDLE;
            endcase
        end
    end
endmodule
