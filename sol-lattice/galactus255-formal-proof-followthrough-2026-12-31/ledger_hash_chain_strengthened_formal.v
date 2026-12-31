// WS2 follow-through STRENGTHENED COPY of ledger_hash_chain_formal.v (C6 package of record).
// Identical to the filed harness except one auxiliary assertion added in the FORMAL
// section (marked inline). The five filed claims are unchanged, verbatim.
// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// ledger_hash_chain: append-only hardware ledger, SHA-256 hash-chained.
//   record  = {index[31:0], timestamp[47:0], type[7:0], code[7:0], data[31:0]}  (128 bits)
//   hash_i  = SHA256( hash_{i-1} || record_i )   with hash_{-1} = 256'b0 (genesis)
// One 512-bit block per record (384-bit message + FIPS 180-4 padding).
// There is no write/erase port: only append. verify_start walks the chain,
// recomputes every hash, checks index fields, prev links and the tip register.
`default_nettype none
module ledger_hash_chain #(
    parameter DEPTH_LOG2 = 8
) (
    input  wire                  clk,
    input  wire                  rst,
    input  wire                  ev_valid,
    output wire                  ev_ready,
    input  wire [7:0]            ev_type,
    input  wire [7:0]            ev_code,
    input  wire [31:0]           ev_data,
    input  wire [47:0]           ev_ts,
    output reg  [DEPTH_LOG2:0]   count,
    output wire                  full,
    output reg                   overflow,
    output reg  [15:0]           drops,
    output reg  [255:0]          tip_hash,
    input  wire [DEPTH_LOG2-1:0] rd_idx,
    output reg  [127:0]          rd_record,
    output reg  [255:0]          rd_hash,
    input  wire                  verify_start,
    output wire                  verify_busy,
    output reg                   verify_done,
    output reg                   verify_ok,
    output reg  [DEPTH_LOG2-1:0] verify_bad_idx
);
    localparam DEPTH = 1 << DEPTH_LOG2;
    reg [127:0] rec_mem  [0:DEPTH-1];
    reg [255:0] hash_mem [0:DEPTH-1];

    localparam L_IDLE=3'd0, L_HASH=3'd1, V_READ=3'd2, V_WAIT=3'd3, V_HASH=3'd4, V_CMP=3'd5;
    reg [2:0] st;
    reg [127:0] rec_q;
    reg [255:0] prev_q;
    reg [DEPTH_LOG2:0] vi;
    reg sha_init;
    reg [511:0] sha_blk;
    wire sha_ready, sha_dv; wire [255:0] sha_dig;
    sha256_core u_sha(.clk(clk),.rst(rst),.init(sha_init),.next(1'b0),.block(sha_blk),
                      .ready(sha_ready),.digest(sha_dig),.digest_valid(sha_dv));

    assign full        = (count == DEPTH[DEPTH_LOG2:0]);
    reg verify_req;                      // verify request queued while an append is hashing
    wire verify_walk = (st == V_READ) || (st == V_WAIT) || (st == V_HASH) || (st == V_CMP);
    assign ev_ready    = (st == L_IDLE) && !verify_start && !verify_req;
    assign verify_busy = verify_walk || verify_req;

    function [511:0] pad384(input [255:0] prev, input [127:0] rec);
        pad384 = {prev, rec, 1'b1, 63'd0, 64'd384};
    endfunction

    // single synchronous read port (BRAM friendly), shared by host readback and verify walk
    wire [DEPTH_LOG2-1:0] raddr = verify_walk ? vi[DEPTH_LOG2-1:0] : rd_idx;
    always @(posedge clk) begin
        rd_record <= rec_mem[raddr];
        rd_hash   <= hash_mem[raddr];
    end
    // append-only write port
    reg wr_en;
    always @(posedge clk) begin
        if (wr_en) begin
            rec_mem[count[DEPTH_LOG2-1:0]]  <= rec_q;
            hash_mem[count[DEPTH_LOG2-1:0]] <= sha_dig;
        end
    end
    always @(*) wr_en = (st == L_HASH) && sha_dv;

    always @(posedge clk) begin
        sha_init <= 1'b0;
        if (rst) begin
            st <= L_IDLE; count <= 0; overflow <= 1'b0; drops <= 16'd0;
            tip_hash <= 256'd0; verify_done <= 1'b0; verify_ok <= 1'b0;
            verify_bad_idx <= 0; vi <= 0; verify_req <= 1'b0; rec_q <= 128'd0; prev_q <= 256'd0; sha_blk <= 512'd0;
        end else begin
            if (verify_start) begin verify_req <= 1'b1; verify_done <= 1'b0; verify_ok <= 1'b0; end
            case (st)
            L_IDLE: begin
                if (verify_start || verify_req) begin
                    st <= V_READ; vi <= 0; prev_q <= 256'd0; verify_req <= 1'b0;
                    verify_done <= 1'b0; verify_ok <= 1'b0;
                end else if (ev_valid) begin
                    if (full) begin
                        overflow <= 1'b1;                      // fail-closed: top refuses new work
                        if (drops != 16'hFFFF) drops <= drops + 16'd1;
                    end else begin
                        rec_q    <= {{{(32-DEPTH_LOG2-1){1'b0}}, count}, ev_ts, ev_type, ev_code, ev_data};
                        sha_blk  <= pad384(tip_hash, {{{(32-DEPTH_LOG2-1){1'b0}}, count}, ev_ts, ev_type, ev_code, ev_data});
                        sha_init <= 1'b1;
                        st <= L_HASH;
                    end
                end
            end
            L_HASH: if (sha_dv) begin
                tip_hash <= sha_dig;
                count    <= count + 1'b1;
                st       <= L_IDLE;
            end
            V_READ: begin
                if (vi == count) begin               // walked whole chain: last link must equal tip register
                    verify_ok   <= (prev_q == tip_hash);
                    verify_bad_idx <= vi[DEPTH_LOG2-1:0];
                    verify_done <= 1'b1;
                    st <= L_IDLE;
                end else st <= V_WAIT;               // raddr = vi this cycle
            end
            V_WAIT: st <= V_HASH;                    // rd_* valid now
            V_HASH: begin
                if (rd_record[127:96] != {{(32-DEPTH_LOG2-1){1'b0}}, vi}) begin
                    verify_ok <= 1'b0; verify_bad_idx <= vi[DEPTH_LOG2-1:0]; verify_done <= 1'b1; st <= L_IDLE;
                end else begin
                    sha_blk <= pad384(prev_q, rd_record); sha_init <= 1'b1; st <= V_CMP;
                end
            end
            V_CMP: if (sha_dv) begin
                if (sha_dig != rd_hash) begin
                    verify_ok <= 1'b0; verify_bad_idx <= vi[DEPTH_LOG2-1:0]; verify_done <= 1'b1; st <= L_IDLE;
                end else begin
                    prev_q <= sha_dig; vi <= vi + 1'b1; st <= V_READ;
                end
            end
            default: st <= L_IDLE;
            endcase
        end
    end
`ifdef FORMAL
    initial begin
        st = 3'd0; count = 0; overflow = 1'b0; drops = 16'd0;
        tip_hash = 256'd0; verify_done = 1'b0; verify_ok = 1'b0;
        verify_bad_idx = 0; vi = 0; verify_req = 1'b0;
        rec_q = 128'd0; prev_q = 256'd0; sha_blk = 512'd0; sha_init = 1'b0;
        rd_record = 128'd0; rd_hash = 256'd0;
    end
    reg f_first;
    reg f_past_valid;
    reg f_reset_done;
    reg [255:0] h_tip;
    reg [DEPTH_LOG2:0] h_count;
    reg [2:0] h_st;
    reg h_rst;
    reg h_sha_dv;
    reg [255:0] h_sha_dig;
    reg [511:0] h_sha_blk;
    reg [127:0] h_rec_q;
    initial begin
        f_first = 1'b1;
        f_past_valid = 1'b0;
        f_reset_done = 1'b0;
        h_tip = 256'd0;
        h_count = {(DEPTH_LOG2+1){1'b0}};
        h_st = 3'd0;
        h_rst = 1'b0;
        h_sha_dv = 1'b0;
        h_sha_dig = 256'd0;
        h_sha_blk = 512'd0;
        h_rec_q = 128'd0;
    end
    always @(*) begin
        if (f_first) assume (rst);
    end
    always @(posedge clk) begin
        f_first <= 1'b0;
        f_past_valid <= 1'b1;
        if (rst) f_reset_done <= 1'b1;
        h_tip <= tip_hash;
        h_count <= count;
        h_st <= st;
        h_rst <= rst;
        h_sha_dv <= sha_dv;
        h_sha_dig <= sha_dig;
        h_sha_blk <= sha_blk;
        h_rec_q <= rec_q;
        if (f_past_valid && h_rst) begin
            assert (tip_hash == 256'd0);
            assert (count == {(DEPTH_LOG2+1){1'b0}});
        end
        if (f_past_valid && !h_rst) begin
            // WS2 follow-through auxiliary invariant (scaffolding, not a claim):
            // while an append is hashing, the block register still holds
            // pad384(tip_hash, rec_q) loaded at append entry. The filed claims
            // are not k-inductive without it: the stub digest_valid is anyseq
            // and can stall in L_HASH for any finite window, so the step
            // counterexample parks in L_HASH with an unrelated sha_blk.
            assert (st != L_HASH || sha_blk == pad384(tip_hash, rec_q));
            if (h_st == L_HASH && h_sha_dv) begin
                assert (tip_hash == h_sha_dig);
                assert (count == h_count + 1'b1);
                assert (h_sha_blk == pad384(h_tip, h_rec_q));
            end else begin
                assert (tip_hash == h_tip);
                assert (count == h_count);
            end
        end
        cover (f_reset_done && st == L_HASH && sha_dv);
        cover (f_reset_done && count == 2);
    end
`endif
endmodule
`default_nettype wire
