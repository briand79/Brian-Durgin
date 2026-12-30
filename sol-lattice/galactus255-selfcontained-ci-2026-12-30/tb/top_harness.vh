// Shared galactus255_top harness: DUT, bus tasks, envelope sender, DAC monitor.
reg clk=0, rst=1; always #5 clk=~clk;
reg bus_we=0; reg [7:0] bus_addr=0; reg [31:0] bus_wdata=0; wire [31:0] bus_rdata;
reg tok_present=1, gv=0, gc=0, gt=0, mesh=1, rxv=0, rxl=0, hbt=0, sect=0;
`include "g255_test_params.vh"
wire tok_sclk, tok_mosi, tok_cs_n, rx_busy, crypto_busy, sealed_o, locked_o;
`include "token_model.vh"
reg [7:0] rxd=0; reg [255:0] adc_data=0; reg [15:0] adc_valid=0;
wire [255:0] dac_data; wire [15:0] dac_valid, adc_trig; wire alert_irq, frozen_o, all_stop_o, zeroize_o;
galactus255_top #(.LEDGER_DEPTH_LOG2(9), .RATE_WINDOW_LOG2(12)) dut (
    .clk(clk),.rst(rst),.bus_we(bus_we),.bus_addr(bus_addr),.bus_wdata(bus_wdata),.bus_rdata(bus_rdata),
    .tok_present(tok_present),.tok_sclk(tok_sclk),.tok_mosi(tok_mosi),.tok_cs_n(tok_cs_n),.tok_miso(tok_miso),
    .entropy_in(TB_ENTROPY),.glitch_volt(gv),.glitch_clk(gc),.glitch_temp(gt),
    .mesh_ok(mesh),.rx_valid(rxv),.rx_data(rxd),.rx_last(rxl),.rx_busy(rx_busy),.hb_tick(hbt),.sec_tick(sect),
    .dac_data(dac_data),.dac_valid(dac_valid),.adc_trig(adc_trig),.adc_data(adc_data),.adc_valid(adc_valid),
    .alert_irq(alert_irq),.frozen_o(frozen_o),.all_stop_o(all_stop_o),.zeroize_o(zeroize_o),
    .crypto_busy(crypto_busy),.sealed_o(sealed_o),.locked_o(locked_o));
localparam R_ID=8'h00, R_VER=8'h01, R_NODE=8'h02, R_STATUS=8'h03, R_CTRL=8'h04,
           R_TASK_ID=8'h08, R_TASK_EFF=8'h09, R_TASK_PC=8'h0A, R_TASK_MASK=8'h0B, R_TASK_Q=8'h0C,
           R_TASK_FLAGS=8'h0D, R_TASK_SUBMIT=8'h0E, R_GATE_VERDICT=8'h0F, R_GATE_PASS=8'h10, R_GATE_DENY=8'h11,
           R_RESUME_Q=8'h13, R_IMEM_ADDR=8'h18, R_IMEM_DATA=8'h19, R_WAVE_SEL=8'h1A, R_WAVE_DATA=8'h1B,
           R_SEQ_STATUS=8'h1C, R_KEY_ADDR=8'h24, R_KEY_DATA=8'h25, R_KEY_STATUS=8'h26,
           R_RT_STATUS=8'h28, R_RT_COUNT=8'h29, R_RT_LAST=8'h2A, R_RT_RATE=8'h2B, R_RT_DRIFT_LIM=8'h2C,
           R_DIAG_DRIFT=8'h2D, R_LG_COUNT=8'h30, R_LG_STATUS=8'h31, R_LG_RD_IDX=8'h32, R_LG_HASH0=8'h33,
           R_LG_REC0=8'h3B, R_LG_TIP0=8'h40, R_ENV_LAST=8'h50, R_ENV_ACC=8'h51, R_ENV_REF=8'h52,
           R_HB_STATUS=8'h53, R_NOW_S=8'h55,
           R_CR_CMD=8'h60, R_CR_STATUS=8'h61, R_CRAM_ADDR=8'h62, R_CRAM_DATA=8'h63, R_OP_CMD=8'h64, R_SIG_LEN=8'h65,
           R_VOTE_MEMBER=8'h66, R_ROUND_PARAMS=8'h67, R_VOTES=8'h68, R_ROUND=8'h69, R_AUTH_CNT=8'h6B,
           R_AEAD_CNT=8'h79, R_AEAD_REF=8'h7A, R_VOTE_CNT=8'h7B, R_APPROVAL=8'h7C;
localparam DECL = 8'h80, MG = 32'h47323535, AEAD = 8'h01;
// STATUS bits
localparam S_BUSY=0, S_FAULT=1, S_FROZEN=2, S_ALLSTOP=3, S_ZEROIZED=4, S_WITHDRAWN=5, S_LFULL=6,
           S_VOK=7, S_VDONE=8, S_CFGREF=9, S_WRREF=10, S_KEYNZ=11, S_MESH=12, S_ZBUSY=13;
reg [31:0] rdv;
task wr(input [7:0] a, input [31:0] d); begin @(negedge clk); bus_we=1; bus_addr=a; bus_wdata=d; @(negedge clk); bus_we=0; bus_addr=8'h00; end endtask
task rd(input [7:0] a); begin @(negedge clk); bus_addr=a; #1 rdv=bus_rdata; end endtask
task rd_late(input [7:0] a); begin @(negedge clk); bus_addr=a; @(negedge clk); @(negedge clk); #1 rdv=bus_rdata; end endtask
task idle(input integer n); begin repeat(n) @(negedge clk); end endtask
// ---- phase 2: crypto engine / operator token / quorum helpers ----
integer cres, n_crcmd = 0, tb_round = 0, tb_purpose = 0; reg [7:0] fbuf [0:8191];
task cr_wait; begin idle(2); while (crypto_busy) idle(64); idle(2); rd(R_CR_STATUS); cres = rdv[7:4]; end endtask
task cr_cmd(input [3:0] c); begin wr(R_CR_CMD, c); n_crcmd = n_crcmd + 1; cr_wait; end endtask
task cram_load(input [8*48-1:0] fn, input [12:0] base, input integer n);
    integer j;
begin $readmemh(fn, fbuf, 0, n-1); wr(R_CRAM_ADDR, base); for (j=0;j<n;j=j+1) wr(R_CRAM_DATA, fbuf[j]); end
endtask
task crypto_seal;
begin
    cram_load("tb/vec/op/keystore.hex", 13'h000, 864); cram_load("tb/vec/op/prov_sig.hex", 13'h800, PROV_LEN);
    wr(R_SIG_LEN, PROV_LEN); cr_cmd(4'd1);
end
endtask
task op_auth_kind(input [8*24-1:0] kind, input [31:0] c);
begin tok_load(kind, tok_sess + 1, c); wr(R_OP_CMD, c); wr(R_SIG_LEN, OPSIG_LEN); cr_cmd(4'd2); idle(4); end
endtask
task op_auth(input [31:0] c); begin op_auth_kind("op", c); end endtask
task approve(input [7:0] id); begin op_auth({16'd0, id, 8'h06}); end endtask
task cfg_unlock; begin op_auth(32'h5); end endtask
task open_round(input integer p);
begin
    tb_purpose = p;
    wr(R_ROUND_PARAMS, (p == 1) ? {14'd0, 2'd1, 8'h10, 8'hA0} : {14'd0, p[1:0], 16'd0});
    cr_cmd(4'd3); rd(R_ROUND); tb_round = rdv;
end
endtask
task vote_as(input integer r, input integer p, input integer m, input integer claim);
    reg [8*48-1:0] fn;
begin
    $sformat(fn, "tb/vec/op/vote_r%0d_p%0d_m%0d.hex", r, p, m); cram_load(fn, 13'h800, VSIG_LEN);
    wr(R_VOTE_MEMBER, claim); wr(R_SIG_LEN, VSIG_LEN); cr_cmd(4'd4);
end
endtask
task vote(input integer m); begin vote_as(tb_round, tb_purpose, m, m); end endtask
task quorum(input integer p, input integer nvotes);
    integer j;
begin open_round(p); for (j=1;j<=nvotes;j=j+1) vote(j); end
endtask
task clear_freeze; begin op_auth(32'h1); end endtask
task clear_allstop; begin if (!sealed_o) crypto_seal; quorum(2, 7); op_auth(32'h2); end endtask
task submit(input [7:0] id, input [7:0] eff, input crit, input [10:0] q, input [7:0] pc, input [15:0] mask);
begin
    // q is ignored in phase 2: the quorum comes only from verified member votes
    wr(R_TASK_ID,id); wr(R_TASK_EFF,eff); wr(R_TASK_FLAGS,crit); wr(R_TASK_PC,pc); wr(R_TASK_MASK,mask);
    wr(R_TASK_SUBMIT,1); idle(2); rd(R_GATE_VERDICT);
end
endtask
task wait_seq; begin idle(2); rd(R_STATUS); while (rdv[S_BUSY]) rd(R_STATUS); idle(4); end endtask
task load_imem(input [7:0] a, input [31:0] d); begin wr(R_IMEM_ADDR,a); wr(R_IMEM_DATA,d); end endtask
task load_wave(input [3:0] ch, input [7:0] a, input [15:0] d); begin wr(R_WAVE_SEL,{20'd0,ch,a}); wr(R_WAVE_DATA,d); end endtask
task ctrl(input [31:0] bits); begin wr(R_CTRL,bits); idle(4); end endtask
task ledger_verify; begin ctrl(1); rd(R_LG_STATUS); while (!rdv[3] || rdv[2]) rd(R_LG_STATUS); idle(2); end endtask
task ledger_settle; begin idle(400); end endtask
// envelopes
`include "env_pkt.vh"
task send_raw;
    integer j;
begin
    for (j=0;j<pkt_len;j=j+1) begin @(negedge clk); rxv=1; rxd=pkt[j]; rxl=(j==pkt_len-1); end
    @(negedge clk); rxv=0; rxl=0; idle(2); while (rx_busy) idle(16); idle(12); rd(R_ENV_LAST);
end
endtask
// AEAD datagram from the generator (outer header || nonce || ct || tag)
task send_pkt(input [8*24-1:0] name, input integer n);
    reg [8*64-1:0] fn;
begin $sformat(fn, "tb/vec/op/pkt_%0s.hex", name); $readmemh(fn, pkt, 0, n-1); pkt_len = n; send_raw; end
endtask
// DAC monitor
integer dac_n [0:15]; integer dac_bad; reg [15:0] dac_exp [0:15];
integer mc;
task dac_clear; begin for (mc=0;mc<16;mc=mc+1) dac_n[mc]=0; dac_bad=0; end endtask
always @(negedge clk) for (mc=0;mc<16;mc=mc+1) if (dac_valid[mc]) begin
    if (dac_data[mc*16 +: 16] != dac_exp[mc] + dac_n[mc]) dac_bad = dac_bad + 1;
    dac_n[mc] = dac_n[mc] + 1;
end
// ledger record type census
integer lg_types [0:7];
task ledger_census;
    integer j, n;
begin
    for (j=0;j<8;j=j+1) lg_types[j]=0;
    rd(R_LG_COUNT); n = rdv;
    for (j=0;j<n;j=j+1) begin wr(R_LG_RD_IDX,j); rd_late(R_LG_REC0+2); lg_types[rdv[15:8] & 7] = lg_types[rdv[15:8] & 7] + 1; end
end
endtask
// zeroize readback over the bus (instruction + all waveform banks) and key memory
integer zr_bad;
task zeroize_readback;
    integer j, ch;
begin
    zr_bad = 0;
    for (j=0;j<256;j=j+1) begin wr(R_IMEM_ADDR,j); rd_late(R_IMEM_DATA); if (rdv!==32'd0) zr_bad=zr_bad+1; end
    for (ch=0;ch<16;ch=ch+1) for (j=0;j<256;j=j+1) begin wr(R_WAVE_SEL,{20'd0,ch[3:0],j[7:0]}); rd_late(R_WAVE_DATA); if (rdv!==32'd0) zr_bad=zr_bad+1; end
    for (j=0;j<8;j=j+1) if (dut.key_mem[j] !== 32'd0) zr_bad = zr_bad + 1;
    rd(R_KEY_STATUS); if (rdv[0]) zr_bad = zr_bad + 1;
end
endtask
task load_baseline;
    integer j;
begin
    for (j=0;j<4;j=j+1) load_wave(0, j, 16'h2000+j);
    for (j=0;j<4;j=j+1) load_wave(3, j, 16'h3000+j);
    load_imem(0, 32'h1000_0300);            // PLAY ch0 addr0 len4
    load_imem(1, 32'hF000_0000);            // HALT
    load_imem(16, 32'h1000_0100);           // PLAY ch0 len 2
    load_imem(17, 32'h9000_0000);           // unknown opcode 0x9
    load_imem(18, 32'hF000_0000);
    load_imem(24, 32'h1300_0300);           // PLAY ch3 (undeclared when mask=0x0001)
    load_imem(25, 32'hF000_0000);
    wr(R_KEY_ADDR, 0);
    for (j=0;j<8;j=j+1) wr(R_KEY_DATA, 32'hC0DE0000 + j);
    dac_exp[0] = 16'h2000; dac_exp[3] = 16'h3000;
end
endtask
// watchdog: no testbench may hang silently
initial begin #2000000000; $display("TIMEOUT watchdog: status=%h seq_st=%0d lg_st=%0d", dut.status, dut.u_seq.st, dut.u_ledger.st); $display("RESULT watchdog fail=1"); $finish; end
