// Envelope proof attack copy of sol_lattice_envelope_strengthened_formal.v
// (formal-proof follow-through package, PR #140). Byte-identical to that
// strengthened harness below this header: the design RTL, the four filed
// claims and the one auxiliary bridge assertion are unchanged, verbatim.
// This package changes the proof FLOW, not the model: SBY smtbmc/PDR
// engines instead of the filed memory_map + sat -tempinduct flow.
// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// sol_lattice_envelope: Sol Lattice packet-envelope parser/validator + heartbeat watch.
// Wire format (big-endian), header identical to SOL_LATTICE_MASTER G255 framing "!4sBBHI":
//   [0..3] magic "G255"  [4] version=1  [5] flags (b0 AEAD, b1 HEARTBEAT, rest must be 0)
//   [6..7] reserved=0    [8..11] payload_len = total_len - 12
// Hardware envelope body (fixed 17 bytes, then application payload):
//   [12] src  [13] dst  [14..17] seq  [18..21] nonce  [22..23] ttl_s  [24..27] issued_s
//   [28] declared effects (Eight Laws bitmask)  [29..] payload
// Datagram 29..1472 bytes (1500-byte MTU). AEAD decryption and ML-DSA-87 signature
// verification are performed by the upstream crypto engine / operator chip, which drives
// auth_ok at the last byte (simulation stand-in; ML-DSA-87 is the signing of record).
// Check order follows Sol Lattice: all-stop, framing, addresses (dst not Sol, source state),
// signature, TTL, nonce, sequence, Eight Laws, route. Replay state is only updated on accept.
// Heartbeat (ruling T-11): route withdrawn at 20 consecutive missed heartbeat proofs.
`default_nettype none
module sol_lattice_envelope #(
    parameter NONCE_SLOTS_LOG2 = 4
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        rx_valid,
    input  wire [7:0]  rx_data,
    input  wire        rx_last,
    input  wire        auth_ok,          // sampled with the last byte
    input  wire [7:0]  my_addr,
    input  wire [31:0] now_s,
    input  wire        require_aead,
    input  wire        all_stop,
    output reg         verdict_valid,
    output reg  [7:0]  verdict_code,
    output reg  [7:0]  verdict_src,
    output reg  [7:0]  verdict_dst,
    output reg  [31:0] verdict_seq,
    output reg  [7:0]  verdict_effects,
    output reg         deliver,          // accepted for this node
    output reg         allstop_req,      // accepted authenticated 0xFF broadcast all-stop
    output reg  [31:0] accept_count,
    output reg  [31:0] refuse_count,
    // heartbeat watch
    input  wire        hb_tick,          // one per heartbeat period
    input  wire        hb_proof,         // externally verified heartbeat proof
    input  wire [7:0]  hb_peer,          // node whose HEARTBEAT envelopes count as proofs
    input  wire        reenroll,         // operator chip + PIN re-enrolment
    output reg  [7:0]  hb_missed,
    output reg         route_withdrawn,
    output reg         withdraw_event
);
    localparam MAGIC = 32'h47323535;    // "G255"
    localparam MAX_DGRAM = 11'd1472, MIN_DGRAM = 11'd29;
    localparam MIN_TTL = 16'd1, MAX_TTL = 16'd300, MAX_SKEW = 32'd5;
    localparam HB_LIMIT = 8'd20;
    localparam BCAST = 8'hFF, ANCHOR = 8'h00;
    // verdict codes
    localparam V_ACCEPT=8'h00, V_BCAST=8'h01, V_NOTUS=8'h02,
               V_MAGIC=8'h10, V_VER=8'h11, V_RSVD=8'h12, V_LEN=8'h13, V_PLAIN=8'h14,
               V_SRC=8'h15, V_DSTANCHOR=8'h16, V_AUTH=8'h17, V_TTLRANGE=8'h18,
               V_EXPIRED=8'h19, V_FUTURE=8'h1A, V_RNONCE=8'h1B, V_RSEQ=8'h1C,
               V_LAW=8'h1D, V_ROUTE=8'h1E, V_ALLSTOP=8'h1F, V_NODECL=8'h20;

    reg [10:0] idx;          // byte index within current datagram
    reg        oversize;
    reg [31:0] magic, plen, seq, nonce, issued;
    reg [7:0]  ver, flags, src, dst, eff;
    reg [15:0] rsvd, ttl;
    reg        eval, auth_q;
    reg [10:0] total;

    // per-source last sequence (BRAM) + valid bitmap (FFs, resettable)
    reg [31:0] seq_mem [0:255];
    reg [255:0] seq_valid;
    reg [31:0] seq_rd;
    reg        seq_we;
    reg [7:0]  seq_waddr;
    reg [31:0] seq_wdata;
    always @(posedge clk) begin
        if (seq_we) seq_mem[seq_waddr] <= seq_wdata;
        seq_rd <= seq_mem[src];
    end
    wire [31:0] last_seq = seq_valid[src] ? seq_rd : 32'd0;

    // recent-nonce ring
    localparam NS = 1 << NONCE_SLOTS_LOG2;
    reg [31:0] nring [0:NS-1];
    reg [NS-1:0] nvalid;
    reg [NONCE_SLOTS_LOG2-1:0] nwp;
    reg nonce_seen;
    integer k;
    always @(*) begin
        nonce_seen = 1'b0;
        for (k=0;k<NS;k=k+1) if (nvalid[k] && nring[k] == nonce) nonce_seen = 1'b1;
    end

    wire [32:0] expiry = {1'b0,issued} + {17'd0,ttl};
    wire [32:0] horizon = {1'b0,now_s} + {1'b0,MAX_SKEW};

    // stage A (eval): every check evaluated in parallel and registered (timing: BRAM read +
    // 33-bit compares are kept off the priority chain); stage B (eval_b): priority verdict.
    wire [20:0] chk_now = {
        (all_stop && dst != BCAST),                          // 20 all-stop active
        (oversize || total < MIN_DGRAM),                     // 19 runt / oversize
        (magic != MAGIC),                                    // 18
        (ver != 8'd1),                                       // 17
        (rsvd != 16'd0 || (flags & 8'hFC) != 8'd0),          // 16
        (plen != {21'd0,total} - 32'd12),                    // 15
        (require_aead && !flags[0]),                         // 14
        (src == ANCHOR || src == BCAST),                     // 13
        (dst == ANCHOR),                                     // 12
        (dst != my_addr && dst != BCAST),                    // 11
        (!auth_q),                                           // 10
        (ttl < MIN_TTL || ttl > MAX_TTL),                    // 9
        ({1'b0,issued} > horizon),                           // 8
        ({1'b0,now_s} > expiry),                             // 7
        nonce_seen,                                          // 6
        (seq <= last_seq),                                   // 5
        (eff[0] || eff[1]),                                  // 4
        (!eff[7]),                                           // 3
        (route_withdrawn && !flags[1] && dst != BCAST),      // 2
        (dst == BCAST),                                      // 1
        1'b0 };
    reg [20:0] chk;
    reg eval_b;
    reg [7:0] code;
    always @(*) begin
        if      (chk[20]) code = V_ALLSTOP;
        else if (chk[19]) code = V_LEN;
        else if (chk[18]) code = V_MAGIC;
        else if (chk[17]) code = V_VER;
        else if (chk[16]) code = V_RSVD;
        else if (chk[15]) code = V_LEN;
        else if (chk[14]) code = V_PLAIN;
        else if (chk[13]) code = V_SRC;
        else if (chk[12]) code = V_DSTANCHOR;
        else if (chk[11]) code = V_NOTUS;
        else if (chk[10]) code = V_AUTH;
        else if (chk[9])  code = V_TTLRANGE;
        else if (chk[8])  code = V_FUTURE;
        else if (chk[7])  code = V_EXPIRED;
        else if (chk[6])  code = V_RNONCE;
        else if (chk[5])  code = V_RSEQ;
        else if (chk[4])  code = V_LAW;
        else if (chk[3])  code = V_NODECL;
        else if (chk[2])  code = V_ROUTE;
        else if (chk[1])  code = V_BCAST;
        else              code = V_ACCEPT;
    end
    wire accepted = (code == V_ACCEPT) || (code == V_BCAST);

    reg hb_seen;
    always @(posedge clk) begin
        verdict_valid <= 1'b0; deliver <= 1'b0; allstop_req <= 1'b0;
        withdraw_event <= 1'b0; seq_we <= 1'b0; eval <= 1'b0; eval_b <= eval;
        if (eval) chk <= chk_now;
        if (rst) begin
            idx <= 0; oversize <= 0; total <= 0; auth_q <= 0; chk <= 21'd0; eval_b <= 1'b0;
            magic<=0; plen<=0; seq<=0; nonce<=0; issued<=0; ver<=0; flags<=0; src<=0; dst<=0; eff<=0; rsvd<=0; ttl<=0;
            seq_valid <= 256'd0; nvalid <= 0; nwp <= 0;
            accept_count <= 0; refuse_count <= 0;
            verdict_code <= 0; verdict_src <= 0; verdict_dst <= 0; verdict_seq <= 0; verdict_effects <= 0;
            hb_missed <= 0; route_withdrawn <= 1'b0; hb_seen <= 1'b0;
            seq_waddr <= 0; seq_wdata <= 0;
        end else begin
            // ---- byte capture ----
            if (rx_valid) begin
                case (idx)
                    11'd0: magic[31:24] <= rx_data;  11'd1: magic[23:16] <= rx_data;
                    11'd2: magic[15:8]  <= rx_data;  11'd3: magic[7:0]   <= rx_data;
                    11'd4: ver <= rx_data;           11'd5: flags <= rx_data;
                    11'd6: rsvd[15:8] <= rx_data;    11'd7: rsvd[7:0] <= rx_data;
                    11'd8: plen[31:24] <= rx_data;   11'd9: plen[23:16] <= rx_data;
                    11'd10: plen[15:8] <= rx_data;   11'd11: plen[7:0] <= rx_data;
                    11'd12: src <= rx_data;          11'd13: dst <= rx_data;
                    11'd14: seq[31:24] <= rx_data;   11'd15: seq[23:16] <= rx_data;
                    11'd16: seq[15:8] <= rx_data;    11'd17: seq[7:0] <= rx_data;
                    11'd18: nonce[31:24] <= rx_data; 11'd19: nonce[23:16] <= rx_data;
                    11'd20: nonce[15:8] <= rx_data;  11'd21: nonce[7:0] <= rx_data;
                    11'd22: ttl[15:8] <= rx_data;    11'd23: ttl[7:0] <= rx_data;
                    11'd24: issued[31:24] <= rx_data;11'd25: issued[23:16] <= rx_data;
                    11'd26: issued[15:8] <= rx_data; 11'd27: issued[7:0] <= rx_data;
                    11'd28: eff <= rx_data;
                    default: ;
                endcase
                if (idx == MAX_DGRAM) oversize <= 1'b1;
                else idx <= idx + 1'b1;
                if (rx_last) begin
                    total  <= (idx == MAX_DGRAM) ? MAX_DGRAM : idx + 1'b1;
                    auth_q <= auth_ok;
                    eval   <= 1'b1;
                    idx    <= 0;
                end
            end
            // ---- verdict (stage B, two cycles after last byte) ----
            if (eval_b) begin
                verdict_valid <= 1'b1; verdict_code <= code; verdict_src <= src; verdict_dst <= dst;
                verdict_seq <= seq; verdict_effects <= eff;
                oversize <= 1'b0;
                if (accepted) begin
                    accept_count <= accept_count + 1;
                    seq_we <= 1'b1; seq_waddr <= src; seq_wdata <= seq; seq_valid[src] <= 1'b1;
                    nring[nwp] <= nonce; nvalid[nwp] <= 1'b1; nwp <= nwp + 1'b1;
                    if (code == V_BCAST) allstop_req <= 1'b1;
                    else deliver <= 1'b1;
                    if (flags[1] && src == hb_peer && code == V_ACCEPT) hb_seen <= 1'b1;
                end else if (code != V_NOTUS) begin
                    refuse_count <= refuse_count + 1;
                end
            end
            // ---- heartbeat watch (T-11) ----
            if (hb_proof) hb_seen <= 1'b1;
            if (reenroll) begin
                route_withdrawn <= 1'b0; hb_missed <= 8'd0; hb_seen <= 1'b0;
            end else if (hb_tick) begin
                if (hb_seen || hb_proof) begin
                    hb_missed <= 8'd0;
                end else begin
                    if (hb_missed != 8'hFF) hb_missed <= hb_missed + 8'd1;
                    if (hb_missed + 8'd1 >= HB_LIMIT && !route_withdrawn) begin
                        route_withdrawn <= 1'b1; withdraw_event <= 1'b1;
                    end
                end
                hb_seen <= 1'b0;
            end
        end
    end

`ifdef FORMAL
    reg f_first;
    reg f_past_valid;
    reg f_reset_done;
    reg h_rst;
    reg [7:0] h_my_addr;
    initial begin
        f_first = 1'b1;
        f_past_valid = 1'b0;
        f_reset_done = 1'b0;
        h_rst = 1'b0;
        h_my_addr = 8'd0;
    end
    always @(*) begin
        if (f_first) assume (rst);
        if (f_past_valid) assume (my_addr == h_my_addr);
    end
    always @(posedge clk) begin
        f_first <= 1'b0;
        f_past_valid <= 1'b1;
        if (rst) f_reset_done <= 1'b1;
        h_rst <= rst;
        h_my_addr <= my_addr;
        if (f_past_valid && h_rst) begin
            assert (deliver == 1'b0);
        end
        if (f_reset_done) begin
            // WS2 follow-through auxiliary invariant (scaffolding, not a claim):
            // in the verdict cycle (eval_b), an accept verdict implies the
            // captured header fields already satisfy the delivery conditions.
            // chk was loaded from chk_now in the eval cycle, and src/dst can
            // only be overwritten at byte indices 12/13, which would make the
            // datagram a runt (total < MIN_DGRAM) and force V_LEN, so the
            // captured fields still stand in the eval_b cycle. The filed
            // claims are stated one cycle later, on the registered verdict,
            // and are not k-inductive without this bridge.
            assert (!eval_b || code != V_ACCEPT ||
                    (src != 8'h00 && src != 8'hFF && dst != 8'h00 && dst == my_addr));
            assert (deliver == 1'b0 || verdict_src != 8'h00);
            assert (deliver == 1'b0 || verdict_dst != 8'h00);
            assert (deliver == 1'b0 || verdict_dst == my_addr);
        end
        if (f_reset_done) begin
            cover (deliver == 1'b1);
            cover (allstop_req == 1'b1);
            cover (verdict_valid == 1'b1 && verdict_code == 8'h10);
        end
    end
`endif
endmodule
`default_nettype wire
