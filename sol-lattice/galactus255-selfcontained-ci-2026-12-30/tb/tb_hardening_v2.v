`timescale 1ns/1ps
module tb_hardening_v2;
    localparam integer CPB4 = 12;
    localparam integer CPB115 = 416;
    localparam integer TOBITS = 32;
    localparam [127:0] TB_ENTROPY = 128'h0123456789abcdef0011223344556677;
    localparam [63:0] TB_PIN = 64'h3230323631323133;
    localparam integer OPSIG_LEN = 2512;

    reg clk = 0;
    always #5 clk = ~clk;
    reg rst_n = 0;
    reg urx4 = 1, urx1 = 1, tokp = 0, miso = 0, gv = 0, gc = 0, gt = 0, mesh = 1;
    reg rxv = 0, rxl = 0, adcs = 0;
    reg [7:0] rxd = 0;
    reg [15:0] adcb = 0;
    reg [3:0] adcc = 0;
    wire utx4, sclk, mosi, csn, rxb, airq, fz, as, zo, dacs, trigs;
    wire [7:0] led_n;
    wire [15:0] dacb;
    wire [3:0] dacc, trigc;
    wire utx1, sclk1, mosi1, csn1, rxb1, airq1, fz1, as1, zo1, dacs1, trigs1;
    wire [7:0] led_n1;
    wire [15:0] dacb1;
    wire [3:0] dacc1, trigc1;

    galactus255_board #(.CORE_MHZ(48), .BAUD(4000000)) dut (
        .clk12(clk), .rst_n(rst_n), .uart_rx(urx4), .uart_tx(utx4), .led_n(led_n),
        .tok_sclk(sclk), .tok_mosi(mosi), .tok_miso(miso), .tok_cs_n(csn), .tok_present(tokp),
        .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt), .mesh_ok(mesh),
        .rx_data(rxd), .rx_valid(rxv), .rx_last(rxl), .rx_busy(rxb), .alert_irq(airq),
        .frozen_o(fz), .all_stop_o(as), .zeroize_o(zo), .dac_bus(dacb), .dac_ch(dacc), .dac_strobe(dacs),
        .adc_bus(adcb), .adc_ch(adcc), .adc_strobe(adcs), .trig_ch(trigc), .trig_strobe(trigs));

    galactus255_board #(.CORE_MHZ(48), .BAUD(115200)) dut115 (
        .clk12(clk), .rst_n(rst_n), .uart_rx(urx1), .uart_tx(utx1), .led_n(led_n1),
        .tok_sclk(sclk1), .tok_mosi(mosi1), .tok_miso(1'b0), .tok_cs_n(csn1), .tok_present(1'b0),
        .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt), .mesh_ok(mesh),
        .rx_data(rxd), .rx_valid(rxv), .rx_last(rxl), .rx_busy(rxb1), .alert_irq(airq1),
        .frozen_o(fz1), .all_stop_o(as1), .zeroize_o(zo1), .dac_bus(dacb1), .dac_ch(dacc1), .dac_strobe(dacs1),
        .adc_bus(adcb), .adc_ch(adcc), .adc_strobe(adcs), .trig_ch(trigc1), .trig_strobe(trigs1));

    integer pass = 0, fail = 0;
    integer i, k, n;
    integer tx_wr4 = 0, tx_rd4 = 0, tx_wr1 = 0, tx_rd1 = 0;
    reg [7:0] txq4 [0:1023];
    reg [7:0] txq1 [0:1023];
    reg [7:0] keys [0:863];
    reg [7:0] psig [0:1295];
    reg [7:0] tok_sig [0:8191];
    integer tok_len;
    reg tok_drive = 1;
    reg [7:0] tok_ts, tok_rs;
    integer tok_bi = 0, tok_bc = 0, tok_sessions = 0;
    integer pull_grants = 0, pull_aborts = 0, reinsert_ok = 0;
    integer trunc_ok4 = 0, trunc_ok1 = 0;
    reg [31:0] word;
    reg ok, ok2;
    reg [8*64-1:0] fn;
    integer pull_at, waited, sess_before, edges_seen;
    reg [3:0] res;
    integer gap_bits;
    reg [7:0] rb4, rb1;
    integer kd, k1;

    task chk(input cond, input [8*120-1:0] name);
        begin
            if (cond === 1'b1) begin pass = pass + 1; $display("PASS %0s", name); end
            else begin fail = fail + 1; $display("FAIL %0s", name); end
        end
    endtask

    initial forever begin
        @(negedge utx4);
        if (rst_n === 1'b1) begin
            repeat (CPB4 + CPB4/2) @(posedge clk);
            for (kd = 0; kd < 8; kd = kd + 1) begin rb4[kd] = utx4; repeat (CPB4) @(posedge clk); end
            txq4[tx_wr4 % 1024] = rb4; tx_wr4 = tx_wr4 + 1;
        end
    end
    initial forever begin
        @(negedge utx1);
        if (rst_n === 1'b1) begin
            repeat (CPB115 + CPB115/2) @(posedge clk);
            for (k1 = 0; k1 < 8; k1 = k1 + 1) begin rb1[k1] = utx1; repeat (CPB115) @(posedge clk); end
            txq1[tx_wr1 % 1024] = rb1; tx_wr1 = tx_wr1 + 1;
        end
    end

    function [7:0] tok_resp(input integer bi);
        begin
            if (bi < 37) tok_resp = 8'h00;
            else if (bi == 37) tok_resp = 8'h5A;
            else if (bi < 46) tok_resp = TB_PIN[8*(45-bi) +: 8];
            else if (bi == 46) tok_resp = tok_len[15:8];
            else if (bi == 47) tok_resp = tok_len[7:0];
            else tok_resp = tok_sig[bi - 48];
        end
    endfunction
    always @(negedge csn) begin tok_sessions = tok_sessions + 1; tok_bi = 0; tok_bc = 0; tok_ts = tok_resp(0); if (tok_drive) miso = tok_ts[7]; end
    always @(posedge sclk) if (!csn) tok_rs = {tok_rs[6:0], mosi};
    always @(negedge sclk) if (!csn) begin
        tok_bc = tok_bc + 1;
        if (tok_bc == 8) begin tok_bi = tok_bi + 1; tok_bc = 0; tok_ts = tok_resp(tok_bi); end
        else tok_ts = {tok_ts[6:0], 1'b0};
        if (tok_drive) miso = tok_ts[7];
    end

    task tok_load(input [31:0] ctr, input [31:0] cmdv);
        begin
            $sformat(fn, "tb/vec/op/op_c%0d_m%08x.hex", ctr, cmdv);
            $readmemh(fn, tok_sig, 0, OPSIG_LEN-1); tok_len = OPSIG_LEN;
        end
    endtask

    task ticks(input integer count); begin repeat (count) @(negedge clk); end endtask

    task send_byte4(input [7:0] b);
        integer z;
        begin
            @(negedge clk); urx4 = 0; repeat (CPB4) @(negedge clk);
            for (z = 0; z < 8; z = z + 1) begin urx4 = b[z]; repeat (CPB4) @(negedge clk); end
            urx4 = 1; repeat (CPB4) @(negedge clk);
        end
    endtask
    task send_byte1(input [7:0] b);
        integer z;
        begin
            @(negedge clk); urx1 = 0; repeat (CPB115) @(negedge clk);
            for (z = 0; z < 8; z = z + 1) begin urx1 = b[z]; repeat (CPB115) @(negedge clk); end
            urx1 = 1; repeat (CPB115) @(negedge clk);
        end
    endtask
    task gap4(input integer bits); begin repeat (bits * CPB4) @(negedge clk); end endtask
    task gap1(input integer bits); begin repeat (bits * CPB115) @(negedge clk); end endtask

    task get4(output [7:0] b, output reg gok, input integer limit);
        integer w;
        begin
            w = 0;
            while (tx_rd4 == tx_wr4 && w < limit) begin @(negedge clk); w = w + 1; end
            if (tx_rd4 == tx_wr4) begin gok = 0; b = 8'hxx; end
            else begin gok = 1; b = txq4[tx_rd4 % 1024]; tx_rd4 = tx_rd4 + 1; end
        end
    endtask
    task get1(output [7:0] b, output reg gok, input integer limit);
        integer w;
        begin
            w = 0;
            while (tx_rd1 == tx_wr1 && w < limit) begin @(negedge clk); w = w + 1; end
            if (tx_rd1 == tx_wr1) begin gok = 0; b = 8'hxx; end
            else begin gok = 1; b = txq1[tx_rd1 % 1024]; tx_rd1 = tx_rd1 + 1; end
        end
    endtask

    task flush4; begin ticks(CPB4*12); tx_rd4 = tx_wr4; end endtask
    task flush1; begin ticks(CPB115*12); tx_rd1 = tx_wr1; end endtask

    task write4(input [7:0] a, input [31:0] d, output reg wok);
        reg [7:0] ack;
        begin
            send_byte4(8'h57); send_byte4(a); send_byte4(d[31:24]); send_byte4(d[23:16]); send_byte4(d[15:8]); send_byte4(d[7:0]);
            get4(ack, wok, CPB4*60);
            if (wok && ack !== 8'h4B) wok = 0;
        end
    endtask
    task read4(input [7:0] a, output [31:0] d, output reg rok);
        reg [7:0] b0, b1, b2, b3; reg o0, o1, o2, o3;
        begin
            send_byte4(8'h52); send_byte4(a);
            get4(b0, o0, CPB4*60); get4(b1, o1, CPB4*60); get4(b2, o2, CPB4*60); get4(b3, o3, CPB4*60);
            d = {b0, b1, b2, b3}; rok = o0 & o1 & o2 & o3;
        end
    endtask
    task write1(input [7:0] a, input [31:0] d, output reg wok);
        reg [7:0] ack;
        begin
            send_byte1(8'h57); send_byte1(a); send_byte1(d[31:24]); send_byte1(d[23:16]); send_byte1(d[15:8]); send_byte1(d[7:0]);
            get1(ack, wok, CPB115*60);
            if (wok && ack !== 8'h4B) wok = 0;
        end
    endtask
    task read1(input [7:0] a, output [31:0] d, output reg rok);
        reg [7:0] b0, b1, b2, b3; reg o0, o1, o2, o3;
        begin
            send_byte1(8'h52); send_byte1(a);
            get1(b0, o0, CPB115*60); get1(b1, o1, CPB115*60); get1(b2, o2, CPB115*60); get1(b3, o3, CPB115*60);
            d = {b0, b1, b2, b3}; rok = o0 & o1 & o2 & o3;
        end
    endtask

    task wait_crypto(output reg cok);
        integer w;
        begin
            ticks(4); w = 0;
            while (dut.crypto_busy === 1'b1 && w < 6000000) begin ticks(16); w = w + 16; end
            ticks(4); cok = (w < 6000000);
        end
    endtask

    task seal(output reg sok);
        reg okw, okc;
        begin
            for (i = 0; i < 864; i = i + 1) dut.u_top.u_crypto.cram[i] = keys[i];
            for (i = 0; i < 1296; i = i + 1) dut.u_top.u_crypto.cram[13'h800+i] = psig[i];
            write4(8'h65, 1296, okw);
            write4(8'h60, 1, okw);
            wait_crypto(okc);
            sok = okc && dut.sealed === 1'b1;
        end
    endtask

    task full_reset;
        begin
            @(negedge clk); rst_n = 0; tokp = 0; urx4 = 1; urx1 = 1; tok_drive = 1; miso = 0;
            ticks(6);
            rst_n = 1;
            force dut.lfsr = TB_ENTROPY;
            ticks(12);
            flush4; flush1;
        end
    endtask

    task recover4(input [31:0] pattern, output reg rok);
        reg okr, okw, okn; reg [31:0] id, back;
        begin
            flush4;
            read4(8'h00, id, okr);
            write4(8'h55, pattern, okw);
            read4(8'h55, back, okn);
            rok = okr && id === 32'h47323535 && okw && okn && back === pattern;
        end
    endtask
    task recover1(input [31:0] pattern, output reg rok);
        reg okr, okw, okn; reg [31:0] id, back;
        begin
            flush1;
            read1(8'h00, id, okr);
            write1(8'h55, pattern, okw);
            read1(8'h55, back, okn);
            rok = okr && id === 32'h47323535 && okw && okn && back === pattern;
        end
    endtask

    task wait_edges(input integer target);
        begin
            edges_seen = 0;
            while (edges_seen < target && csn === 1'b0) begin
                @(posedge sclk or posedge csn);
                if (csn === 1'b0) edges_seen = edges_seen + 1;
            end
        end
    endtask

    initial begin
        $readmemh("tb/vec/op/keystore.hex", keys);
        $readmemh("tb/vec/op/prov_sig.hex", psig);
        full_reset;

        $display("=== A: truncated UART frames at 4 Mbaud ===");
        for (n = 0; n < 12; n = n + 1) begin
            if (n[0]) begin
                send_byte4(8'h57); send_byte4(8'h55);
                for (k = 0; k < (n % 4); k = k + 1) send_byte4(8'hA0 + k[7:0]);
            end else begin
                send_byte4(8'h52);
            end
            ticks(CPB4 * (TOBITS + 12));
            flush4;
            recover4(32'h0000A100 + n, ok);
            if (ok) trunc_ok4 = trunc_ok4 + 1;
            chk(ok, "A: 4 Mbaud truncated frame auto-recovers; next ID read and NOW_S write/read succeed without reset");
            chk(dut.u_uart.cs === 3'd0, "A: 4 Mbaud parser back in C_IDLE after recovery");
        end
        $display("INFO A: 4 Mbaud truncated frames recovered without reset: %0d of 12", trunc_ok4);

        $display("=== A2: truncated UART frames at 115200 baud ===");
        for (n = 0; n < 12; n = n + 1) begin
            if (n[0]) begin
                send_byte1(8'h57); send_byte1(8'h55);
                for (k = 0; k < (n % 4); k = k + 1) send_byte1(8'hB0 + k[7:0]);
            end else begin
                send_byte1(8'h52);
            end
            ticks(CPB115 * (TOBITS + 12));
            flush1;
            recover1(32'h0000A200 + n, ok);
            if (ok) trunc_ok1 = trunc_ok1 + 1;
            chk(ok, "A2: 115200 baud truncated frame auto-recovers; next ID read and NOW_S write/read succeed without reset");
        end
        $display("INFO A2: 115200 baud truncated frames recovered without reset: %0d of 12", trunc_ok1);

        $display("=== C: normal back-to-back UART and slow-but-valid inter-byte gaps ===");
        for (n = 0; n < 8; n = n + 1) begin
            recover4(32'h0000C000 + n, ok);
            chk(ok, "C: 4 Mbaud back-to-back ID read and NOW_S write/read succeed");
        end
        for (n = 0; n < 4; n = n + 1) begin
            recover1(32'h0000C100 + n, ok);
            chk(ok, "C: 115200 baud back-to-back ID read and NOW_S write/read succeed");
        end
        gap_bits = 20;
        send_byte4(8'h57); gap4(gap_bits); send_byte4(8'h55); gap4(gap_bits);
        send_byte4(8'h00); gap4(gap_bits); send_byte4(8'h00); gap4(gap_bits); send_byte4(8'hC4); gap4(gap_bits); send_byte4(8'h44);
        get4(rb4, ok, CPB4*60);
        chk(ok && rb4 === 8'h4B, "C: 4 Mbaud write with 20-bit inter-byte gaps (below 32-bit timeout) is acknowledged");
        read4(8'h55, word, ok);
        chk(ok && word === 32'h0000C444, "C: 4 Mbaud gapped write stored the correct NOW_S value");
        send_byte1(8'h57); gap1(gap_bits); send_byte1(8'h55); gap1(gap_bits);
        send_byte1(8'h00); gap1(gap_bits); send_byte1(8'h00); gap1(gap_bits); send_byte1(8'hC5); gap1(gap_bits); send_byte1(8'h55);
        get1(rb1, ok, CPB115*60);
        chk(ok && rb1 === 8'h4B, "C: 115200 baud write with 20-bit inter-byte gaps (below 32-bit timeout) is acknowledged");
        read1(8'h55, word, ok);
        chk(ok && word === 32'h0000C555, "C: 115200 baud gapped write stored the correct NOW_S value");

        $display("=== B: mid-SPI operator token hot-pulls ===");
        full_reset;
        seal(ok);
        chk(ok, "B: provisioned and sealed");
        tokp = 1; ticks(8);
        tok_load(1, 32'h5);
        write4(8'h64, 5, ok); write4(8'h65, OPSIG_LEN, ok);
        write4(8'h60, 2, ok);
        wait_crypto(ok2);
        read4(8'h61, word, ok);
        chk(ok2 && word[7:4] === 4'd0 && dut.u_top.cfg_unlock === 1'b1, "C: baseline uninterrupted signed token session grants cfg-unlock");

        pull_grants = 0; pull_aborts = 0; reinsert_ok = 0;
        for (n = 0; n < 10; n = n + 1) begin
            full_reset;
            seal(ok);
            tokp = 1; ticks(8);
            tok_load(1, 32'h5);
            write4(8'h64, 5, ok); write4(8'h65, OPSIG_LEN, ok);
            sess_before = tok_sessions;
            write4(8'h60, 2, ok);
            if (n < 9) begin
                waited = 0;
                while (csn !== 1'b0 && waited < 400000) begin @(negedge clk); waited = waited + 1; end
                chk(csn === 1'b0, "B: SPI session started (cs_n low)");
                case (n)
                    0: pull_at = 2;
                    1: pull_at = 40;
                    2: pull_at = 150;
                    3: pull_at = 296;
                    4: pull_at = 600;
                    5: pull_at = 2000;
                    6: pull_at = 8000;
                    7: pull_at = 16000;
                    default: pull_at = 20000;
                endcase
                wait_edges(pull_at);
                @(negedge clk); #1;
                tokp = 0; tok_drive = 0; miso = n[0];
                ticks(10);
                chk(dut.s_tp === 1'b0, "B: token removal visible through 3-FF present synchronizer");
                chk(csn === 1'b1 && sclk === 1'b0, "B: SPI released immediately after hot-pull (cs_n high, sclk idle)");
                ticks(30);
                tok_drive = 1; tokp = 1;
            end else begin
                waited = 0;
                while (csn !== 1'b0 && waited < 400000) begin @(negedge clk); waited = waited + 1; end
                waited = 0;
                while (csn !== 1'b1 && waited < 4000000) begin @(negedge clk); waited = waited + 1; end
                ticks(200);
                chk(dut.crypto_busy === 1'b1, "B: late pull happens after SPI ends while OP_AUTH verification still active");
                tokp = 0;
                ticks(10);
                chk(dut.s_tp === 1'b0, "B: token removal visible through 3-FF present synchronizer");
                ticks(30);
                tokp = 1;
            end
            wait_crypto(ok2);
            read4(8'h61, word, ok);
            res = word[7:4];
            $display("INFO B: pull trial %0d pull_after_sclk_edges=%0d result=%0d cfg_unlock=%0d cs_n=%0d sclk=%0d busy=%0d", n, (n < 9) ? pull_at : -1, res, dut.u_top.cfg_unlock, csn, sclk, dut.crypto_busy);
            chk(ok2, "B: crypto engine finishes after hot-pull (no hang)");
            chk(res === 4'd6, "B: hot-pulled session records aborted result code 6");
            chk(dut.u_top.cfg_unlock === 1'b0, "B: hot-pulled session does not grant cfg_unlock");
            chk(csn === 1'b1 && sclk === 1'b0, "B: SPI idle after aborted session");
            if (dut.u_top.cfg_unlock === 1'b1) pull_grants = pull_grants + 1;
            if (res === 4'd6 && dut.u_top.cfg_unlock === 1'b0) pull_aborts = pull_aborts + 1;
            ticks(8);
            tokp = 1; tok_drive = 1; ticks(8);
            tok_load(2, 32'h5);
            write4(8'h64, 5, ok); write4(8'h65, OPSIG_LEN, ok);
            sess_before = tok_sessions;
            write4(8'h60, 2, ok);
            wait_crypto(ok2);
            read4(8'h61, word, ok);
            $display("INFO B: post-reinsert trial %0d result=%0d cfg_unlock=%0d", n, word[7:4], dut.u_top.cfg_unlock);
            chk(ok2 && word[7:4] === 4'd0 && dut.u_top.cfg_unlock === 1'b1 && tok_sessions == sess_before + 1,
                "B: re-inserted token completes a fresh OP_AUTH and grants cfg_unlock");
            if (ok2 && word[7:4] === 4'd0 && dut.u_top.cfg_unlock === 1'b1) reinsert_ok = reinsert_ok + 1;
            recover4(32'h0000B000 + n, ok);
            chk(ok, "B: clean UART read/write after hot-pull trial");
        end
        $display("INFO B: hot-pull trials aborted with result 6 and no cfg_unlock: %0d of 10; cfg_unlock grants: %0d of 10; fresh re-auth successes: %0d of 10", pull_aborts, pull_grants, reinsert_ok);
        chk(pull_aborts == 10 && pull_grants == 0, "B: 10/10 hot-pulls aborted, 0/10 cfg_unlock grants");
        chk(reinsert_ok == 10, "B: 10/10 fresh authentications succeed after re-insertion");
        chk(trunc_ok4 == 12, "A: 12/12 truncated 4 Mbaud frames recovered");
        chk(trunc_ok1 == 12, "A2: 12/12 truncated 115200 baud frames recovered");

        $display("RESULT tb_hardening_v2 pass=%0d fail=%0d", pass, fail);
        $finish;
    end

    initial begin
        #2000000000;
        $display("RESULT tb_hardening_v2 pass=%0d fail=%0d (timeout)", pass, fail + 1);
        $finish;
    end
endmodule
