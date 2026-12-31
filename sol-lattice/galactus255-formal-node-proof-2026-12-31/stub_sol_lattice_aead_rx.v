module sol_lattice_aead_rx (
    input  wire         clk,
    input  wire         rst,
    input  wire         rx_valid,
    input  wire [7:0]   rx_data,
    input  wire         rx_last,
    input  wire [255:0] key,
    input  wire         key_valid,
    input  wire         nonce_reset,       // zeroize: forget nonce state together with the key
    output wire          out_valid,
    output wire  [7:0]   out_data,
    output wire          out_last,
    output wire          out_auth,
    output wire         rx_busy,
    output wire          ev_valid,
    output wire  [7:0]   ev_code,           // 0x30 tag fail, 0x31 nonce not fresh, 0x32 no key, 0x33 malformed, 0x34 overrun
    output wire  [15:0]  aead_ok_cnt,
    output wire  [15:0]  aead_fail_cnt,
    output wire  [15:0]  nonce_refused_cnt,
    output wire  [15:0]  rx_drop_cnt
);
    assign out_valid = $anyseq;
    assign out_data = $anyseq;
    assign out_last = $anyseq;
    assign out_auth = $anyseq;
    assign rx_busy = $anyseq;
    assign ev_valid = $anyseq;
    assign ev_code = $anyseq;
    assign aead_ok_cnt = $anyseq;
    assign aead_fail_cnt = $anyseq;
    assign nonce_refused_cnt = $anyseq;
    assign rx_drop_cnt = $anyseq;
endmodule
