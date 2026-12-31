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
    output wire  [12:0]  h_addr_q,
    output wire          h_refused,         // sticky: refused host RAM access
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
    output wire          spi_sclk,
    output wire          spi_mosi,
    output wire          spi_cs_n,
    input  wire         spi_miso,
    input  wire         tok_present,
    // safety
    input  wire         glitch_abort,
    input  wire         zeroize_req,
    input  wire         round_consume,
    // status / results
    output wire         busy,
    output wire  [3:0]   result,
    output wire  [3:0]   lms_err,
    output wire          sealed,
    output wire         locked,
    output wire  [2:0]   attempts,
    output wire          zero_verified,
    output wire          zero_done,
    output wire  [255:0] aead_key,
    output wire          key_valid,
    output wire          auth_pulse,
    output wire  [31:0]  auth_cmd,
    output wire  [10:0]  votes,
    output wire          round_open,
    output wire  [1:0]   round_purpose,
    output wire  [7:0]   round_task,
    output wire  [7:0]   round_eff,
    output wire  [31:0]  round_no,
    output wire  [255:0] challenge,
    output wire  [255:0] action_id,
    output wire  [255:0] digest,
    output wire  [31:0]  auth_ctr,
    output wire  [15:0]  auth_ok_cnt,
    output wire  [15:0]  auth_fail_cnt,
    output wire  [15:0]  vote_ok_cnt,
    output wire  [15:0]  vote_bad_cnt,
    output wire          ev_valid,
    output wire  [7:0]   ev_code,
    output wire  [31:0]  ev_data
);
    assign h_rdata = $anyseq;
    assign h_addr_q = $anyseq;
    assign h_refused = $anyseq;
    assign spi_sclk = $anyseq;
    assign spi_mosi = $anyseq;
    assign spi_cs_n = $anyseq;
    assign busy = $anyseq;
    assign result = $anyseq;
    assign lms_err = $anyseq;
    assign sealed = $anyseq;
    assign locked = $anyseq;
    assign attempts = $anyseq;
    assign zero_verified = $anyseq;
    assign zero_done = $anyseq;
    assign aead_key = $anyseq;
    assign key_valid = $anyseq;
    assign auth_pulse = $anyseq;
    assign auth_cmd = $anyseq;
    assign votes = $anyseq;
    assign round_open = $anyseq;
    assign round_purpose = $anyseq;
    assign round_task = $anyseq;
    assign round_eff = $anyseq;
    assign round_no = $anyseq;
    assign challenge = $anyseq;
    assign action_id = $anyseq;
    assign digest = $anyseq;
    assign auth_ctr = $anyseq;
    assign auth_ok_cnt = $anyseq;
    assign auth_fail_cnt = $anyseq;
    assign vote_ok_cnt = $anyseq;
    assign vote_bad_cnt = $anyseq;
    assign ev_valid = $anyseq;
    assign ev_code = $anyseq;
    assign ev_data = $anyseq;
endmodule
