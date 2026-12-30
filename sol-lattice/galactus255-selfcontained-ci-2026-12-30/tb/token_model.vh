// SPI operator-token model (mode 0 slave) shared by the operator-chip and top benches.
// Response layout after the 37-byte request (0xA5, op_cmd[4], challenge[32]):
//   status (0x5A), PIN[8], siglen[2] (big-endian), signature[siglen]
reg [7:0] tok_sig [0:8191];
reg [7:0] tok_status; reg [63:0] tok_pin; integer tok_len; integer tok_sess; integer tok_bi, tok_bc;
reg [7:0] tok_ts, tok_rs; reg [7:0] tok_req [0:36]; reg tok_miso;
initial begin tok_status = 8'h5A; tok_pin = TB_PIN; tok_len = OPSIG_LEN; tok_sess = 0; tok_miso = 0; tok_bi = 0; tok_bc = 0; end
function [7:0] tok_resp(input integer bi);
begin
    if (bi < 37) tok_resp = 8'h00;
    else if (bi == 37) tok_resp = tok_status;
    else if (bi < 46) tok_resp = tok_pin[8*(45-bi) +: 8];
    else if (bi == 46) tok_resp = tok_len[15:8];
    else if (bi == 47) tok_resp = tok_len[7:0];
    else tok_resp = tok_sig[bi - 48];
end
endfunction
always @(negedge tok_cs_n) begin tok_sess = tok_sess + 1; tok_bi = 0; tok_bc = 0; tok_ts = tok_resp(0); tok_miso = tok_ts[7]; end
always @(posedge tok_sclk) if (!tok_cs_n) tok_rs = {tok_rs[6:0], tok_mosi};
always @(negedge tok_sclk) if (!tok_cs_n) begin
    tok_bc = tok_bc + 1;
    if (tok_bc == 8) begin
        if (tok_bi < 37) tok_req[tok_bi] = tok_rs;
        tok_bi = tok_bi + 1; tok_bc = 0; tok_ts = tok_resp(tok_bi);
    end else tok_ts = {tok_ts[6:0], 1'b0};
    tok_miso = tok_ts[7];
end
task tok_load(input [8*24-1:0] kind, input integer sess, input [31:0] cmdv);
    reg [8*64-1:0] fn;
begin
    $sformat(fn, "tb/vec/op/%0s_c%0d_m%08x.hex", kind, sess, cmdv);
    $readmemh(fn, tok_sig, 0, OPSIG_LEN-1); tok_len = OPSIG_LEN;
end
endtask
