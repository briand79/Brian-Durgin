// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// sha256_core: iterative FIPS 180-4 SHA-256 compression, one round per clock.
// init = first block (loads IV), next = continuation block (chains H).
// 66 cycles per block: 1 load + 64 rounds + 1 final add.
`default_nettype none
module sha256_core (
    input  wire         clk,
    input  wire         rst,
    input  wire         init,
    input  wire         next,
    input  wire [511:0] block,
    output wire         ready,
    output reg  [255:0] digest,
    output reg          digest_valid
);
    function [31:0] k_of(input [5:0] t);
    begin
        case (t)
      6'd0: k_of = 32'h428a2f98;
      6'd1: k_of = 32'h71374491;
      6'd2: k_of = 32'hb5c0fbcf;
      6'd3: k_of = 32'he9b5dba5;
      6'd4: k_of = 32'h3956c25b;
      6'd5: k_of = 32'h59f111f1;
      6'd6: k_of = 32'h923f82a4;
      6'd7: k_of = 32'hab1c5ed5;
      6'd8: k_of = 32'hd807aa98;
      6'd9: k_of = 32'h12835b01;
      6'd10: k_of = 32'h243185be;
      6'd11: k_of = 32'h550c7dc3;
      6'd12: k_of = 32'h72be5d74;
      6'd13: k_of = 32'h80deb1fe;
      6'd14: k_of = 32'h9bdc06a7;
      6'd15: k_of = 32'hc19bf174;
      6'd16: k_of = 32'he49b69c1;
      6'd17: k_of = 32'hefbe4786;
      6'd18: k_of = 32'h0fc19dc6;
      6'd19: k_of = 32'h240ca1cc;
      6'd20: k_of = 32'h2de92c6f;
      6'd21: k_of = 32'h4a7484aa;
      6'd22: k_of = 32'h5cb0a9dc;
      6'd23: k_of = 32'h76f988da;
      6'd24: k_of = 32'h983e5152;
      6'd25: k_of = 32'ha831c66d;
      6'd26: k_of = 32'hb00327c8;
      6'd27: k_of = 32'hbf597fc7;
      6'd28: k_of = 32'hc6e00bf3;
      6'd29: k_of = 32'hd5a79147;
      6'd30: k_of = 32'h06ca6351;
      6'd31: k_of = 32'h14292967;
      6'd32: k_of = 32'h27b70a85;
      6'd33: k_of = 32'h2e1b2138;
      6'd34: k_of = 32'h4d2c6dfc;
      6'd35: k_of = 32'h53380d13;
      6'd36: k_of = 32'h650a7354;
      6'd37: k_of = 32'h766a0abb;
      6'd38: k_of = 32'h81c2c92e;
      6'd39: k_of = 32'h92722c85;
      6'd40: k_of = 32'ha2bfe8a1;
      6'd41: k_of = 32'ha81a664b;
      6'd42: k_of = 32'hc24b8b70;
      6'd43: k_of = 32'hc76c51a3;
      6'd44: k_of = 32'hd192e819;
      6'd45: k_of = 32'hd6990624;
      6'd46: k_of = 32'hf40e3585;
      6'd47: k_of = 32'h106aa070;
      6'd48: k_of = 32'h19a4c116;
      6'd49: k_of = 32'h1e376c08;
      6'd50: k_of = 32'h2748774c;
      6'd51: k_of = 32'h34b0bcb5;
      6'd52: k_of = 32'h391c0cb3;
      6'd53: k_of = 32'h4ed8aa4a;
      6'd54: k_of = 32'h5b9cca4f;
      6'd55: k_of = 32'h682e6ff3;
      6'd56: k_of = 32'h748f82ee;
      6'd57: k_of = 32'h78a5636f;
      6'd58: k_of = 32'h84c87814;
      6'd59: k_of = 32'h8cc70208;
      6'd60: k_of = 32'h90befffa;
      6'd61: k_of = 32'ha4506ceb;
      6'd62: k_of = 32'hbef9a3f7;
      6'd63: k_of = 32'hc67178f2;
            default: k_of = 32'h0;
        endcase
    end
    endfunction
    function [31:0] rotr(input [31:0] x, input [4:0] n);
        rotr = (x >> n) | (x << (6'd32 - {1'b0,n}));
    endfunction

    reg [31:0] H0,H1,H2,H3,H4,H5,H6,H7;
    reg [31:0] a,b,c,d,e,f,g,h;
    reg [31:0] w [0:15];
    reg [5:0]  t;
    reg [1:0]  st;              // 0 idle, 1 rounds, 2 final add
    localparam S_IDLE=2'd0, S_RND=2'd1, S_FIN=2'd2;
    assign ready = (st == S_IDLE);

    wire [31:0] S1  = rotr(e,6)  ^ rotr(e,11) ^ rotr(e,25);
    wire [31:0] ch  = (e & f) ^ (~e & g);
    wire [31:0] T1  = h + S1 + ch + k_of(t) + w[0];
    wire [31:0] S0  = rotr(a,2)  ^ rotr(a,13) ^ rotr(a,22);
    wire [31:0] mj  = (a & b) ^ (a & c) ^ (b & c);
    wire [31:0] T2  = S0 + mj;
    wire [31:0] s0w = rotr(w[1],7)  ^ rotr(w[1],18)  ^ (w[1]  >> 3);
    wire [31:0] s1w = rotr(w[14],17)^ rotr(w[14],19) ^ (w[14] >> 10);
    wire [31:0] wn  = s1w + w[9] + s0w + w[0];

    integer i;
    always @(posedge clk) begin
        digest_valid <= 1'b0;
        if (rst) begin
            st <= S_IDLE; t <= 6'd0;
            H0<=0;H1<=0;H2<=0;H3<=0;H4<=0;H5<=0;H6<=0;H7<=0;
            digest <= 256'd0;
        end else begin
            case (st)
            S_IDLE: if (init || next) begin
                for (i=0;i<16;i=i+1) w[i] <= block[511-32*i -: 32];
                if (init) begin
                    H0<=32'h6a09e667; H1<=32'hbb67ae85; H2<=32'h3c6ef372; H3<=32'ha54ff53a;
                    H4<=32'h510e527f; H5<=32'h9b05688c; H6<=32'h1f83d9ab; H7<=32'h5be0cd19;
                    a<=32'h6a09e667; b<=32'hbb67ae85; c<=32'h3c6ef372; d<=32'ha54ff53a;
                    e<=32'h510e527f; f<=32'h9b05688c; g<=32'h1f83d9ab; h<=32'h5be0cd19;
                end else begin
                    a<=H0; b<=H1; c<=H2; d<=H3; e<=H4; f<=H5; g<=H6; h<=H7;
                end
                t <= 6'd0; st <= S_RND;
            end
            S_RND: begin
                h <= g; g <= f; f <= e; e <= d + T1;
                d <= c; c <= b; b <= a; a <= T1 + T2;
                for (i=0;i<15;i=i+1) w[i] <= w[i+1];
                w[15] <= wn;
                t <= t + 6'd1;
                if (t == 6'd63) st <= S_FIN;
            end
            S_FIN: begin
                H0<=H0+a; H1<=H1+b; H2<=H2+c; H3<=H3+d;
                H4<=H4+e; H5<=H5+f; H6<=H6+g; H7<=H7+h;
                digest <= {H0+a,H1+b,H2+c,H3+d,H4+e,H5+f,H6+g,H7+h};
                digest_valid <= 1'b1;
                st <= S_IDLE;
            end
            default: st <= S_IDLE;
            endcase
        end
    end
endmodule
`default_nettype wire
