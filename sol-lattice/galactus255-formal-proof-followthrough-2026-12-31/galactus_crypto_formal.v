// Galactus-255 FPGA prototype, phase 2 — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype; not hardware-tested.
`timescale 1ns/1ps
// galactus_crypto: operator chip block + key store + quorum vote verifier.
//  * 8 KB crypto RAM: key store (AEAD key, PIN salt/hash, operator + 11 member HSS public keys),
//    anchor public key copy, message area, signature buffer. Secrets are never host-readable.
//  * SEAL: verifies the Sol 0 trust-anchor HSS/LMS signature over SHA-256(key store) before the
//    key store is used (anchor public key is an RTL constant).
//  * OP_AUTH: SPI operator-token challenge-response. Fresh challenge = SHA-256(domain || boot
//    nonce || counter); token returns status, PIN and an HSS/LMS signature over
//    (domain || challenge || op_cmd). PIN checked against a salted SHA-256 hash with a
//    constant-time compare; attempt counter commits before any check; lockout at 5.
//  * Quorum: ROUND_OPEN derives action_id; VOTE_VERIFY checks each member's HSS/LMS signature
//    over (domain || action_id || member) and records distinct valid voters (7 of 11 + blocs
//    enforced by the consumer).
//  * ZEROIZE: overwrites all 8192 bytes, reads every byte back, clears every secret register.
// Result codes: 0 ok, 1 not sealed, 2 no token, 3 locked, 4 bad PIN, 5 bad signature,
// 6 aborted (glitch), 7 token protocol error, 8 bad member, 9 no round, 10 duplicate voter,
// 11 quorum not met, 12 region refused, 13 busy/zeroizing, 14 unknown command.
`default_nettype none
module galactus_crypto #(
    parameter [479:0] ANCHOR_PK = 480'd0,     // HSS public key of the Sol 0 trust anchor (60 bytes)
    parameter integer SPI_DIV = 2
) (
    input  wire         clk,
    input  wire         rst,
    // host interface (from the register bus)
    input  wire         h_cmd_we,
    input  wire [3:0]   h_cmd,
    input  wire         h_addr_we,
    input  wire [12:0]  h_addr,
    input  wire         h_data_we,
    input  wire [7:0]   h_wdata,
    input  wire         h_data_re,
    output wire [7:0]   h_rdata,
    output reg  [12:0]  h_addr_q,
    output reg          h_refused,         // sticky: refused host RAM access
    input  wire [31:0]  p_op_cmd,
    input  wire [12:0]  p_sig_len,
    input  wire [3:0]   p_member,
    input  wire [1:0]   p_purpose,
    input  wire [7:0]   p_task,
    input  wire [7:0]   p_eff,
    input  wire [12:0]  p_off,             // HASH offset / LMS_RAW pk offset
    input  wire [12:0]  p_len,             // HASH length
    input  wire [12:0]  p_msg_off,         // LMS_RAW message offset
    input  wire [12:0]  p_msg_len,
    input  wire [127:0] entropy_in,        // boot nonce source (board: placeholder, see docs)
    // operator token (SPI master, mode 0)
    output reg          spi_sclk,
    output reg          spi_mosi,
    output reg          spi_cs_n,
    input  wire         spi_miso,
    input  wire         tok_present,
    // safety
    input  wire         glitch_abort,
    input  wire         zeroize_req,
    input  wire         round_consume,
    // status / results
    output wire         busy,
    output reg  [3:0]   result,
    output reg  [3:0]   lms_err,
    output reg          sealed,
    output wire         locked,
    output reg  [2:0]   attempts,
    output reg          zero_verified,
    output reg          zero_done,
    output reg  [255:0] aead_key,
    output reg          key_valid,
    output reg          auth_pulse,
    output reg  [31:0]  auth_cmd,
    output reg  [10:0]  votes,
    output reg          round_open,
    output reg  [1:0]   round_purpose,
    output reg  [7:0]   round_task,
    output reg  [7:0]   round_eff,
    output reg  [31:0]  round_no,
    output reg  [255:0] challenge,
    output reg  [255:0] action_id,
    output reg  [255:0] digest,
    output reg  [31:0]  auth_ctr,
    output reg  [15:0]  auth_ok_cnt,
    output reg  [15:0]  auth_fail_cnt,
    output reg  [15:0]  vote_ok_cnt,
    output reg  [15:0]  vote_bad_cnt,
    output reg          ev_valid,
    output reg  [7:0]   ev_code,
    output reg  [31:0]  ev_data
);
    localparam [12:0] A_KEY = 13'h000, A_OPK = 13'h060, A_MPK = 13'h0A0, KS_LEN = 13'h360,
                      A_ANCH = 13'h3A0, A_MSG = 13'h400, A_SIG = 13'h800, SECRET_END = 13'h060;
    localparam [12:0] SIG_MAX = 13'd6144;
    // domain strings (NUL terminated)
    localparam [8*18-1:0] S_CHAL = {"G255/CHALLENGE/v1", 8'h00};
    localparam [8*22-1:0] S_OPA  = {"G255/OPERATOR-AUTH/v1", 8'h00};
    localparam [8*15-1:0] S_ACT  = {"G255/ACTION/v1", 8'h00};
    localparam [8*20-1:0] S_VOTE = {"G255/QUORUM-VOTE/v1", 8'h00};
    localparam [8*12-1:0] S_PIN  = {"G255/PIN/v1", 8'h00};
    localparam [8*18-1:0] S_PROV = {"G255/PROVISION/v1", 8'h00};
    localparam B_CHAL=3'd0, B_OP=3'd1, B_ACT=3'd2, B_VOTE=3'd3, B_PIN=3'd4, B_PROV=3'd5, B_ANCH=3'd6;
    // ---------------- state ----------------
    localparam ST_IDLE=6'd0, ST_BUILD=6'd1, ST_HA=6'd2, ST_HP=6'd3, ST_HW=6'd4, ST_RA=6'd5, ST_RC=6'd6,
               ST_LMS=6'd7, ST_LMSW=6'd8, ST_ZW=6'd9, ST_ZRA=6'd10, ST_ZRC=6'd11,
               ST_XS=6'd12, ST_XL=6'd13, ST_XH=6'd14, ST_FIN=6'd15,
               // SEAL
               SE_0=6'd16, SE_1=6'd17, SE_2=6'd18, SE_3=6'd19, SE_4=6'd20, SE_5=6'd21,
               // OP_AUTH
               OA_0=6'd22, OA_1=6'd23, OA_2=6'd24, OA_CS=6'd25, OA_TX=6'd26, OA_RX=6'd27, OA_RXD=6'd28,
               OA_ST=6'd29, OA_END=6'd30, OA_P1=6'd31, OA_P2=6'd32, OA_S1=6'd33, OA_S2=6'd34, OA_DONE=6'd35,
               // quorum
               RO_0=6'd36, RO_1=6'd37, VV_0=6'd38, VV_1=6'd39, VV_2=6'd40,
               HC_0=6'd41, LR_0=6'd42, LR_1=6'd43, ST_ZS=6'd44;
    localparam integer XDIVI = SPI_DIV - 1;
    localparam [7:0] XDIV = XDIVI[7:0];
    reg [5:0]  st, ret, ret2;
    reg [3:0]  cmd;
    reg [127:0] boot_nonce; reg nonce_ok;
    // builder
    reg [2:0]  bkind; reg [6:0] bk, blen; reg [12:0] bbase;
    // hash-from-RAM
    reg [12:0] hoff, hlen, hi; reg sh_start, sh_v, sh_last, sh_fe; reg [7:0] sh_b;
    wire sh_rdy, sh_done; wire [255:0] sh_dig;
    // RAM reader
    reg [12:0] rbase; reg [6:0] ri, rn; reg [639:0] rsh;
    // LMS
    reg l_start; reg [12:0] l_pk, l_sl, l_mo, l_ml; wire [12:0] l_addr; wire l_busy, l_done, l_ok; wire [3:0] l_err;
    reg lms_ok_r;
    // SPI
    reg [7:0] x_tx, x_rx; reg [2:0] x_bit; reg [7:0] x_cnt;
    reg [6:0] sk; reg [12:0] sgi, sglen; reg [7:0] tok_status; reg [63:0] pin;
    reg [255:0] salt_pinhash_unused;
    reg [127:0] salt; reg [255:0] pinhash; reg pin_ok_r, aborted, proto_err;
    reg [12:0] zk; reg zbad;
    reg sp_we; reg [7:0] sp_wd;
    reg [3:0] res_n;
    wire zeroizing = (st == ST_ZW) || (st == ST_ZRA) || (st == ST_ZRC) || (st == ST_ZS);
    assign busy = (st != ST_IDLE);
    assign locked = (attempts >= 3'd5);
    // ---------------- byte builder ----------------
    function [7:0] by256(input [255:0] x, input [6:0] j); reg [255:0] t; begin t = x >> (8 * (31 - j)); by256 = t[7:0]; end endfunction
    function [7:0] by128(input [127:0] x, input [6:0] j); reg [127:0] t; begin t = x >> (8 * (15 - j)); by128 = t[7:0]; end endfunction
    function [7:0] by64(input [63:0] x, input [6:0] j); reg [63:0] t; begin t = x >> (8 * (7 - j)); by64 = t[7:0]; end endfunction
    function [7:0] by32(input [31:0] x, input [6:0] j); reg [31:0] t; begin t = x >> (8 * (3 - j)); by32 = t[7:0]; end endfunction
    function [7:0] sbyte(input [479:0] x, input [6:0] len, input [6:0] k); reg [479:0] t; begin t = x >> (8 * (len - 1 - k)); sbyte = t[7:0]; end endfunction
    reg [7:0] bb;
    always @(*) begin
        bb = 8'h00;
        case (bkind)
        B_CHAL: bb = (bk < 18) ? sbyte({336'd0, S_CHAL}, 7'd18, bk) : (bk < 34) ? by128(boot_nonce, bk - 7'd18) : by64({32'd0, auth_ctr}, bk - 7'd34);
        B_OP:   bb = (bk < 22) ? sbyte({304'd0, S_OPA}, 7'd22, bk) : (bk < 54) ? by256(challenge, bk - 7'd22) : by32(p_op_cmd, bk - 7'd54);
        B_ACT:  bb = (bk < 15) ? sbyte({360'd0, S_ACT}, 7'd15, bk) : (bk < 31) ? by128(boot_nonce, bk - 7'd15) :
                     (bk < 39) ? by64({32'd0, round_no}, bk - 7'd31) : (bk == 39) ? {6'd0, round_purpose} :
                     (bk == 40) ? round_task : round_eff;
        B_VOTE: bb = (bk < 20) ? sbyte({320'd0, S_VOTE}, 7'd20, bk) : (bk < 52) ? by256(action_id, bk - 7'd20) : {4'd0, p_member};
        B_PIN:  bb = (bk < 12) ? sbyte({384'd0, S_PIN}, 7'd12, bk) : (bk < 28) ? by128(salt, bk - 7'd12) : by64(pin, bk - 7'd28);
        B_PROV: bb = (bk < 18) ? sbyte({336'd0, S_PROV}, 7'd18, bk) : by256(digest, bk - 7'd18);
        B_ANCH: bb = sbyte(ANCHOR_PK, 7'd60, bk);
        default: bb = 8'h00;
        endcase
    end
    // ---------------- crypto RAM (8 KB, single port, sync read) ----------------
`ifdef FORMAL_RAM_ABSTRACT
    reg [7:0] ram_q;
`else
    reg [7:0] cram [0:8191]; reg [7:0] ram_q;
`endif
    reg [12:0] ram_a; reg ram_we; reg [7:0] ram_wd;
    wire h_wr_ok = (h_addr_q < KS_LEN) ? !sealed : (h_addr_q >= A_MSG);
    always @(*) begin
        ram_we = 1'b0; ram_wd = 8'h00; ram_a = h_addr_q;
        case (st)
            ST_LMS, ST_LMSW: ram_a = l_addr;
            ST_BUILD: begin ram_a = bbase + {6'd0, bk}; ram_we = 1'b1; ram_wd = bb; end
            ST_HA, ST_HP: ram_a = hoff + hi;
            ST_RA, ST_RC: ram_a = rbase + {6'd0, ri};
            ST_ZW: begin ram_a = zk; ram_we = 1'b1; ram_wd = 8'h00; end
            ST_ZRA, ST_ZRC: ram_a = zk;
            OA_ST: begin ram_a = A_SIG + sgi; ram_we = sp_we; ram_wd = sp_wd; end
            ST_IDLE: begin ram_a = h_addr_q; ram_we = h_data_we && h_wr_ok && !h_cmd_we; ram_wd = h_wdata; end
            default: ram_a = h_addr_q;
        endcase
    end
`ifdef FORMAL_RAM_ABSTRACT
    always @(posedge clk) ram_q <= $anyseq;
`else
    always @(posedge clk) begin
        if (ram_we) cram[ram_a] <= ram_wd;
        ram_q <= cram[ram_a];
    end
`endif
    assign h_rdata = (h_addr_q < SECRET_END || st != ST_IDLE) ? 8'h00 : ram_q;
    // ---------------- engines ----------------
    wire eng_rst = rst | zeroizing;
    sha256_stream u_sh(.clk(clk),.rst(eng_rst),.start(sh_start),.in_valid(sh_v),.in_byte(ram_q),.in_last(sh_last),
                       .finish_empty(sh_fe),.in_ready(sh_rdy),.done(sh_done),.digest(sh_dig));
    lms_verify u_lms(.clk(clk),.rst(eng_rst),.start(l_start),.pk_off(l_pk),.sig_off(A_SIG),.sig_len(l_sl),
                     .msg_off(l_mo),.msg_len(l_ml),.ram_addr(l_addr),.ram_rdata(ram_q),.busy(l_busy),
                     .done(l_done),.ok(l_ok),.err(l_err));
    // ---------------- helpers ----------------
    task build(input [2:0] k, input [6:0] n, input [12:0] base, input [5:0] r);
    begin bkind <= k; blen <= n; bk <= 7'd0; bbase <= base; ret <= r; st <= ST_BUILD; end endtask
    task hashr(input [12:0] off, input [12:0] n, input [5:0] r);
    begin hoff <= off; hlen <= n; hi <= 13'd0; sh_start <= 1'b1; ret <= r; st <= (n == 13'd0) ? ST_HW : ST_HA;
          sh_fe <= 1'b0; end endtask
    task rd(input [12:0] base, input [6:0] n, input [5:0] r);
    begin rbase <= base; rn <= n; ri <= 7'd0; ret <= r; st <= ST_RA; end endtask
    task lms(input [12:0] pk, input [12:0] mo, input [12:0] ml, input [5:0] r);
    begin l_pk <= pk; l_sl <= p_sig_len; l_mo <= mo; l_ml <= ml; l_start <= 1'b1; ret <= r; st <= ST_LMS; end endtask
    task xfer(input [7:0] b, input [5:0] r);
    begin x_tx <= b; ret2 <= r; st <= ST_XS; end endtask
    task finish(input [3:0] r); begin res_n <= r; st <= ST_FIN; end endtask
    function [3:0] popc(input [10:0] x); integer j; begin popc = 0; for (j = 0; j < 11; j = j + 1) popc = popc + {3'd0, x[j]}; end endfunction
    wire [2:0] blocs = {2'd0, |votes[2:0]} + {2'd0, |votes[5:3]} + {2'd0, |votes[8:6]} + {2'd0, |votes[10:9]};
    wire quorum_met = (popc(votes) >= 4'd7) && (blocs >= 3'd3);
    wire [12:0] mpk = A_MPK + {3'd0, p_member - 4'd1, 6'd0};
    wire [13:0] hend = {1'b0, p_off} + {1'b0, p_len};
    integer zi;
    always @(posedge clk) begin
        sh_start <= 1'b0; sh_v <= 1'b0; sh_last <= 1'b0; sh_fe <= 1'b0; l_start <= 1'b0;
        auth_pulse <= 1'b0; ev_valid <= 1'b0; sp_we <= 1'b0;
        if (rst) begin
            st <= ST_IDLE; ret <= ST_IDLE; ret2 <= ST_IDLE; cmd <= 0; result <= 0; lms_err <= 0;
            sealed <= 1'b0; attempts <= 0; zero_verified <= 1'b0; zero_done <= 1'b0; aead_key <= 0; key_valid <= 1'b0;
            auth_cmd <= 0; votes <= 0; round_open <= 1'b0; round_purpose <= 0; round_task <= 0; round_eff <= 0;
            round_no <= 0; challenge <= 0; action_id <= 0; digest <= 0; auth_ctr <= 0;
            auth_ok_cnt <= 0; auth_fail_cnt <= 0; vote_ok_cnt <= 0; vote_bad_cnt <= 0; ev_code <= 0; ev_data <= 0;
            boot_nonce <= 0; nonce_ok <= 1'b0; bkind <= 0; bk <= 0; blen <= 0; bbase <= 0;
            hoff <= 0; hlen <= 0; hi <= 0; rbase <= 0; ri <= 0; rn <= 0; rsh <= 0;
            l_pk <= 0; l_sl <= 0; l_mo <= 0; l_ml <= 0; lms_ok_r <= 0;
            x_tx <= 0; x_rx <= 0; x_bit <= 0; x_cnt <= 0; sk <= 0; sgi <= 0; sglen <= 0; tok_status <= 0; pin <= 0;
            salt <= 0; pinhash <= 0; pin_ok_r <= 0; aborted <= 0; proto_err <= 0; zk <= 0; zbad <= 0; sp_wd <= 0; res_n <= 0;
            spi_sclk <= 1'b0; spi_mosi <= 1'b0; spi_cs_n <= 1'b1; h_addr_q <= 0; h_refused <= 1'b0;
            salt_pinhash_unused <= 0;
        end else begin
            if (glitch_abort && st != ST_IDLE && cmd == 4'd2) aborted <= 1'b1;
            if (round_consume) begin round_open <= 1'b0; votes <= 11'd0; end
            // host address / data pointer
            if (h_addr_we) h_addr_q <= h_addr;
            else if (st == ST_IDLE && (h_data_re || h_data_we)) begin
                if (h_data_we && !h_wr_ok) h_refused <= 1'b1;
                if (h_data_re && h_addr_q < SECRET_END) h_refused <= 1'b1;
                h_addr_q <= h_addr_q + 13'd1;
            end
            if (zeroize_req && !zeroizing) begin
                // red-team zeroize: abandon any command, wipe everything
                st <= ST_ZW; zk <= 13'd0; zbad <= 1'b0; cmd <= 4'd8; spi_cs_n <= 1'b1; spi_sclk <= 1'b0;
                sealed <= 1'b0; key_valid <= 1'b0; aead_key <= 256'd0; salt <= 128'd0; pinhash <= 256'd0; pin <= 64'd0;
                votes <= 11'd0; round_open <= 1'b0; challenge <= 256'd0; action_id <= 256'd0; digest <= 256'd0;
                rsh <= 640'd0; zero_done <= 1'b0; zero_verified <= 1'b0;
            end else case (st)
            ST_IDLE: if (h_cmd_we) begin
                cmd <= h_cmd; aborted <= 1'b0; lms_err <= 4'd0;
                case (h_cmd)
                4'd1: begin
                      // boot nonce latched at the first SEAL (after host provisioning), not at reset release
                      if (!nonce_ok) begin boot_nonce <= entropy_in; nonce_ok <= 1'b1; end
                      if (sealed) finish(4'd0); else build(B_ANCH, 7'd60, A_ANCH, SE_0);
                end
                4'd2: if (!sealed) finish(4'd1); else if (!tok_present) finish(4'd2); else if (locked) finish(4'd3);
                      else begin attempts <= attempts + 3'd1; auth_ctr <= auth_ctr + 32'd1; st <= OA_0; end
                4'd3: if (!sealed) finish(4'd1);
                      else begin round_no <= round_no + 32'd1; round_purpose <= p_purpose; round_task <= p_task;
                                 round_eff <= p_eff; votes <= 11'd0; round_open <= 1'b0; st <= RO_0; end
                4'd4: if (!sealed) finish(4'd1); else if (p_member < 4'd1 || p_member > 4'd11) finish(4'd8);
                      else if (!round_open) finish(4'd9); else build(B_VOTE, 7'd53, A_MSG, VV_0);
                4'd5: if (!sealed) finish(4'd1);
                      else if (round_open && round_purpose == 2'd3 && quorum_met) begin
                          attempts <= 3'd0; round_open <= 1'b0; votes <= 11'd0; finish(4'd0); end
                      else finish(4'd11);
                4'd6: if (p_off < SECRET_END || hend > 14'd8192) finish(4'd12); else hashr(p_off, p_len, HC_0);
                4'd7: if (p_off < SECRET_END) finish(4'd12); else lms(p_off, p_msg_off, p_msg_len, LR_0);
                4'd8: begin st <= ST_ZW; zk <= 13'd0; zbad <= 1'b0; sealed <= 1'b0; key_valid <= 1'b0;
                            aead_key <= 256'd0; salt <= 128'd0; pinhash <= 256'd0; pin <= 64'd0; votes <= 11'd0;
                            round_open <= 1'b0; challenge <= 256'd0; action_id <= 256'd0; digest <= 256'd0;
                            rsh <= 640'd0; zero_done <= 1'b0; zero_verified <= 1'b0; end
                default: finish(4'd14);
                endcase
            end
            // ---------------- generic sub-operations ----------------
            ST_BUILD: begin bk <= bk + 7'd1; if (bk + 7'd1 == blen) st <= ret; end
            ST_HA: st <= ST_HP;
            ST_HP: if (sh_rdy) begin
                sh_v <= 1'b1; sh_last <= (hi + 13'd1 == hlen); hi <= hi + 13'd1;
                st <= (hi + 13'd1 == hlen) ? ST_HW : ST_HA;
            end
            ST_HW: begin
                if (hlen == 13'd0 && sh_rdy && !sh_start) begin sh_fe <= 1'b1; hlen <= 13'd1; hi <= 13'd1; end
                if (sh_done) begin digest <= sh_dig; st <= ret; end
            end
            ST_RA: st <= ST_RC;
            ST_RC: begin rsh <= {rsh[631:0], ram_q}; ri <= ri + 7'd1; st <= (ri + 7'd1 == rn) ? ret : ST_RA; end
            ST_LMS: st <= ST_LMSW;
            ST_LMSW: if (l_done) begin lms_ok_r <= l_ok; lms_err <= l_err; st <= ret; end
            ST_ZW: begin zk <= zk + 13'd1; if (zk == 13'd8191) begin zk <= 13'd0; st <= ST_ZRA; end end
            ST_ZRA: st <= ST_ZRC;
            ST_ZRC: begin
                if (ram_q != 8'h00) zbad <= 1'b1;
                zk <= zk + 13'd1;
                st <= (zk == 13'd8191) ? ST_ZS : ST_ZRA;
            end
            ST_ZS: begin zero_done <= 1'b1; zero_verified <= !zbad; attempts <= attempts; finish(zbad ? 4'd12 : 4'd0); end
            // SPI byte transfer, mode 0, MSB first
            ST_XS: begin spi_mosi <= x_tx[7]; spi_sclk <= 1'b0; x_bit <= 3'd0; x_cnt <= 8'd0; st <= ST_XL; end
            ST_XL: if (x_cnt == XDIV) begin x_cnt <= 8'd0; spi_sclk <= 1'b1; x_rx <= {x_rx[6:0], spi_miso}; st <= ST_XH; end
                   else x_cnt <= x_cnt + 8'd1;
            ST_XH: if (x_cnt == XDIV) begin
                       x_cnt <= 8'd0; spi_sclk <= 1'b0; x_tx <= {x_tx[6:0], 1'b0};
                       if (x_bit == 3'd7) st <= ret2;
                       else begin x_bit <= x_bit + 3'd1; spi_mosi <= x_tx[6]; st <= ST_XL; end
                   end else x_cnt <= x_cnt + 8'd1;
            ST_FIN: begin
                result <= res_n; st <= ST_IDLE;
                ev_valid <= 1'b1; ev_code <= {cmd, res_n};
                ev_data <= {round_no[7:0], p_member, lms_err, 1'b0, attempts, 1'b0, votes[10:8], (cmd == 4'd2) ? auth_ctr[7:0] : votes[7:0]};
                if (cmd == 4'd2 && res_n != 4'd0 && res_n > 4'd3) auth_fail_cnt <= auth_fail_cnt + 16'd1;
            end
            // ---------------- SEAL ----------------
            SE_0: hashr(A_KEY, KS_LEN, SE_1);                     // digest = SHA-256(key store)
            SE_1: build(B_PROV, 7'd50, A_MSG, SE_2);
            SE_2: lms(A_ANCH, A_MSG, 13'd50, SE_3);
            SE_3: if (!lms_ok_r) finish(4'd5); else rd(A_KEY, 7'd80, SE_4);
            SE_4: begin
                for (zi = 0; zi < 32; zi = zi + 1) aead_key[8*zi +: 8] <= rsh[639 - 8*zi -: 8];   // byte k at [8k+7:8k] (ChaCha20 key order)
                salt <= rsh[383:256]; pinhash <= rsh[255:0]; rsh <= 640'd0;
                key_valid <= |rsh[639:384]; sealed <= 1'b1; zero_verified <= 1'b0; finish(4'd0);
            end
            // ---------------- OP_AUTH ----------------
            OA_0: build(B_CHAL, 7'd42, A_MSG, OA_1);
            OA_1: hashr(A_MSG, 13'd42, OA_2);
            OA_2: begin challenge <= digest; spi_cs_n <= 1'b0; sk <= 7'd0; proto_err <= 1'b0; st <= OA_CS; end
            OA_CS: xfer(8'hA5, OA_TX);
            OA_TX: begin   // after 0xA5: op_cmd (4) then challenge (32)
                if (sk == 7'd36) begin sk <= 7'd0; xfer(8'h00, OA_RX); end
                else begin sk <= sk + 7'd1; xfer((sk < 7'd4) ? by32(p_op_cmd, sk) : by256(challenge, sk - 7'd4), OA_TX); end
            end
            OA_RX: begin   // header bytes: status, pin[8], siglen[2]
                case (sk)
                    7'd0: tok_status <= x_rx;
                    7'd1, 7'd2, 7'd3, 7'd4, 7'd5, 7'd6, 7'd7, 7'd8: pin <= {pin[55:0], x_rx};
                    7'd9: sglen[12:8] <= x_rx[4:0];
                    default: sglen[7:0] <= x_rx;
                endcase
                if (sk == 7'd9 && x_rx[7:5] != 3'd0) proto_err <= 1'b1;
                if (sk == 7'd10) begin
                    if (proto_err || tok_status != 8'h5A || {sglen[12:8], x_rx} == 13'd0 || {sglen[12:8], x_rx} > SIG_MAX ||
                        {sglen[12:8], x_rx} != p_sig_len) begin proto_err <= 1'b1; st <= OA_END; end
                    else begin sgi <= 13'd0; xfer(8'h00, OA_RXD); end
                end else begin sk <= sk + 7'd1; xfer(8'h00, OA_RX); end
            end
            OA_RXD: begin sp_we <= 1'b1; sp_wd <= x_rx; st <= OA_ST; end
            OA_ST: begin
                sgi <= sgi + 13'd1;
                if (sgi + 13'd1 == sglen) st <= OA_END; else xfer(8'h00, OA_RXD);
            end
            OA_END: begin spi_cs_n <= 1'b1; spi_mosi <= 1'b0;
                if (proto_err) begin pin <= 64'd0; auth_fail_cnt <= auth_fail_cnt + 16'd1; finish(aborted ? 4'd6 : 4'd7); end
                else build(B_PIN, 7'd36, A_MSG, OA_P1);
            end
            OA_P1: begin pin <= 64'd0; hashr(A_MSG, 13'd36, OA_P2); end
            OA_P2: begin pin_ok_r <= ~|(digest ^ pinhash); digest <= 256'd0; build(B_OP, 7'd58, A_MSG, OA_S1); end   // constant-time compare
            OA_S1: lms(A_OPK, A_MSG, 13'd58, OA_S2);                  // signature always checked (no early exit)
            OA_S2: begin
                if (aborted) begin auth_fail_cnt <= auth_fail_cnt + 16'd1; finish(4'd6); end
                else if (!pin_ok_r) begin auth_fail_cnt <= auth_fail_cnt + 16'd1; finish(4'd4); end
                else if (!lms_ok_r) begin auth_fail_cnt <= auth_fail_cnt + 16'd1; finish(4'd5); end
                else begin
                    attempts <= 3'd0; auth_pulse <= 1'b1; auth_cmd <= p_op_cmd; auth_ok_cnt <= auth_ok_cnt + 16'd1; finish(4'd0);
                end
                pin_ok_r <= 1'b0;
            end
            // ---------------- quorum ----------------
            RO_0: build(B_ACT, 7'd42, A_MSG, RO_1);
            RO_1: begin hashr(A_MSG, 13'd42, VV_2); end
            VV_2: begin
                if (cmd == 4'd3) begin action_id <= digest; round_open <= 1'b1; finish(4'd0); end
                else st <= ST_IDLE;
            end
            VV_0: lms(mpk, A_MSG, 13'd53, VV_1);
            VV_1: begin
                if (!lms_ok_r) begin vote_bad_cnt <= vote_bad_cnt + 16'd1; finish(4'd5); end
                else if (votes[p_member - 4'd1]) finish(4'd10);           // duplicate voter: counted once
                else begin votes[p_member - 4'd1] <= 1'b1; vote_ok_cnt <= vote_ok_cnt + 16'd1; finish(4'd0); end
            end
            HC_0: finish(4'd0);
            LR_0: finish(lms_ok_r ? 4'd0 : 4'd5);
            default: st <= ST_IDLE;
            endcase
            // hardened v2: continuous operator-token presence monitoring. tok_present is the
            // Option C 3-FF synchronized input. If it is low on any cycle while an OP_AUTH
            // session is active (challenge build, SPI exchange, PIN hash or signature check),
            // the session is aborted at once: SPI released (cs_n high, sclk/mosi idle), the
            // received PIN cleared, result 6 (aborted) recorded, and auth_pulse never issued,
            // so cfg_unlock cannot be granted even if the token is re-inserted before the end.
            if (cmd == 4'd2 && !tok_present && st != ST_IDLE && st != ST_FIN &&
                !(zeroize_req && !zeroizing)) begin
                spi_cs_n <= 1'b1; spi_sclk <= 1'b0; spi_mosi <= 1'b0;
                pin <= 64'd0; pin_ok_r <= 1'b0; aborted <= 1'b1; auth_pulse <= 1'b0;
                finish(4'd6);
            end
        end
    end
`ifdef FORMAL
    function f_reaches_sealed(input [5:0] s0, input [5:0] r, input [5:0] r2, input [3:0] c);
        reg [5:0] cur;
        integer i;
        begin
            cur = s0;
            f_reaches_sealed = 1'b0;
            for (i = 0; i < 8; i = i + 1) begin
                if ((cur >= OA_0 && cur <= OA_DONE) || cur == VV_0 || cur == VV_1 ||
                    cur == RO_0 || cur == RO_1 || (cur == VV_2 && c == 4'd3))
                    f_reaches_sealed = 1'b1;
                if (cur == ST_BUILD || cur == ST_HA || cur == ST_HP || cur == ST_HW ||
                    cur == ST_RA || cur == ST_RC || cur == ST_LMS || cur == ST_LMSW)
                    cur = r;
                else if (cur == ST_XS || cur == ST_XL || cur == ST_XH)
                    cur = r2;
                else
                    i = 8;
            end
        end
    endfunction
    reg f_first;
    reg f_past_valid;
    reg f_reset_done;
    reg [5:0]  s_st;
    reg [3:0]  s_cmd;
    reg        s_cmdwe;
    reg        s_rst;
    reg [3:0]  s_hcmd;
    reg        s_sealed;
    reg        s_tok;
    reg [2:0]  s_attempts;
    reg [31:0] s_auth_ctr;
    reg [10:0] s_votes;
    reg [3:0]  s_member;
    reg        s_lms_ok;
    reg        s_pin_ok;
    reg        s_aborted;
    reg        s_consume;
    reg        s_zreq;
    reg        s_key_valid;
    reg        s_round_open;
    reg [15:0] s_vote_ok_cnt;
    reg [3:0]  s_res_n;
    initial begin
        f_first = 1'b1;
        f_past_valid = 1'b0;
        f_reset_done = 1'b0;
        s_st = 6'd0;
        s_cmd = 4'd0;
        s_cmdwe = 1'b0;
        s_rst = 1'b0;
        s_hcmd = 4'd0;
        s_sealed = 1'b0;
        s_tok = 1'b0;
        s_attempts = 3'd0;
        s_auth_ctr = 32'd0;
        s_votes = 11'd0;
        s_member = 4'd0;
        s_lms_ok = 1'b0;
        s_pin_ok = 1'b0;
        s_aborted = 1'b0;
        s_consume = 1'b0;
        s_zreq = 1'b0;
        s_key_valid = 1'b0;
        s_round_open = 1'b0;
        s_vote_ok_cnt = 16'd0;
        s_res_n = 4'd0;
    end
    always @(*) begin
        if (f_first) assume (rst);
    end
    always @(posedge clk) begin
        f_first <= 1'b0;
        f_past_valid <= 1'b1;
        if (rst) f_reset_done <= 1'b1;
        s_st <= st;
        s_cmd <= cmd;
        s_cmdwe <= h_cmd_we;
        s_rst <= rst;
        s_hcmd <= h_cmd;
        s_sealed <= sealed;
        s_tok <= tok_present;
        s_attempts <= attempts;
        s_auth_ctr <= auth_ctr;
        s_votes <= votes;
        s_member <= p_member;
        s_lms_ok <= lms_ok_r;
        s_pin_ok <= pin_ok_r;
        s_aborted <= aborted;
        s_consume <= round_consume;
        s_zreq <= zeroize_req;
        s_key_valid <= key_valid;
        s_round_open <= round_open;
        s_vote_ok_cnt <= vote_ok_cnt;
        s_res_n <= res_n;
        if (f_reset_done) begin
            assert (!key_valid || sealed);
            assert (!auth_pulse || sealed);
            assert (!round_open || sealed);
            assert (votes == 11'd0 || sealed);
            assert (attempts <= 3'd5);
            assert (cmd != 4'd2 || st == ST_IDLE || st == ST_FIN || sealed);
            assert (st != VV_1 || sealed);
            assert (sealed || st == ST_IDLE || st == ST_FIN ||
                    (cmd != 4'd2 && cmd != 4'd3 && cmd != 4'd4 && cmd != 4'd5));
            assert ((st < OA_0 || st > OA_DONE) || sealed);
            assert (st != VV_0 || sealed);
            assert (st != RO_0 || sealed);
            assert (st != RO_1 || sealed);
            assert (!f_reaches_sealed(st, ret, ret2, cmd) || sealed);
        end
        if (f_past_valid && !s_rst) begin
            if (s_st == ST_IDLE && s_cmdwe && s_hcmd == 4'd2 && s_sealed && s_tok &&
                s_attempts < 3'd5 && !s_zreq) begin
                assert (attempts == s_attempts + 3'd1);
                assert (auth_ctr == s_auth_ctr + 32'd1);
                assert (st == OA_0);
                assert (!auth_pulse);
            end
            if (s_st == ST_IDLE && s_cmdwe && s_hcmd == 4'd2 && !s_sealed && !s_zreq) begin
                assert (attempts == s_attempts);
                assert (auth_ctr == s_auth_ctr);
                assert (st == ST_FIN);
                assert (res_n == 4'd1);
            end
            if (s_st == ST_IDLE && s_cmdwe && s_hcmd == 4'd2 && s_sealed && !s_tok &&
                s_attempts < 3'd5 && !s_zreq) begin
                assert (attempts == s_attempts);
                assert (st == ST_FIN);
                assert (res_n == 4'd2);
            end
            if (s_st == ST_IDLE && s_cmdwe && s_hcmd == 4'd2 && s_sealed && s_tok &&
                s_attempts >= 3'd5 && !s_zreq) begin
                assert (attempts == s_attempts);
                assert (st == ST_FIN);
                assert (res_n == 4'd3);
            end
            if (s_st == OA_S2 && s_tok && !s_aborted && s_pin_ok && s_lms_ok && !s_zreq) begin
                assert (attempts == 3'd0);
                assert (auth_pulse);
                assert (st == ST_FIN);
                assert (res_n == 4'd0);
            end
            if (s_st == OA_S2 && s_tok && !s_aborted && !s_pin_ok && !s_zreq) begin
                assert (!auth_pulse);
                assert (attempts == s_attempts);
                assert (st == ST_FIN);
                assert (res_n == 4'd4);
            end
            if (!s_sealed && sealed) assert (s_st == SE_4);
            if (!s_key_valid && key_valid) assert (s_st == SE_4);
            if (s_st == SE_3 && !s_lms_ok && !s_zreq && !(s_cmd == 4'd2 && !s_tok)) begin
                assert (st == ST_FIN);
                assert (res_n == 4'd5);
                assert (sealed == s_sealed);
            end
            if (s_st == VV_1 && s_lms_ok && s_member >= 4'd1 && s_member <= 4'd11 &&
                s_votes[s_member - 4'd1] && !s_consume && !s_zreq && !(s_cmd == 4'd2 && !s_tok)) begin
                assert (votes == s_votes);
                assert (st == ST_FIN);
                assert (res_n == 4'd10);
            end
            if (s_st == VV_1 && s_lms_ok && s_member >= 4'd1 && s_member <= 4'd11 &&
                !s_votes[s_member - 4'd1] && !s_consume && !s_zreq && !(s_cmd == 4'd2 && !s_tok)) begin
                assert (votes == (s_votes | (11'd1 << (s_member - 4'd1))));
                assert (vote_ok_cnt == s_vote_ok_cnt + 16'd1);
                assert (st == ST_FIN);
                assert (res_n == 4'd0);
            end
            if (s_st == VV_1 && !s_lms_ok && !s_consume && !s_zreq && !(s_cmd == 4'd2 && !s_tok)) begin
                assert (votes == s_votes);
                assert (st == ST_FIN);
                assert (res_n == 4'd5);
            end
            if (!s_round_open && round_open) begin
                assert (s_st == VV_2);
                assert (s_cmd == 4'd3);
            end
        end
    end
`endif
endmodule
`default_nettype wire
