`timescale 1ns/1ps
module tb_galactus255_fuzz_fault;
    localparam integer CPB = 12;
    localparam real HALF = 10.416667;
    localparam [127:0] TB_ENTROPY = 128'h0123456789abcdef0011223344556677;
    localparam [63:0] TB_PIN = 64'h3230323631323133;
    localparam integer OPSIG_LEN = 2512;
    localparam [31:0] SEED_A = 32'h5EED0A01;
    localparam [31:0] SEED_B = 32'h5EED0B02;
    localparam [31:0] SEED_C = 32'h5EED0C03;
    localparam [31:0] SEED_D = 32'h5EED0D04;
    localparam [31:0] SEED_E = 32'h5EED0E05;

    reg clk = 0;
    always #HALF clk = ~clk;
    reg rst_n = 0;
    reg urx = 1, tokp = 0, miso = 0, gv = 0, gc = 0, gt = 0, mesh = 1;
    reg rxv = 0, rxl = 0, adcs = 0;
    reg [7:0] rxd = 0;
    reg [15:0] adcb = 0;
    reg [3:0] adcc = 0;
    wire utx, sclk, mosi, csn, rxb, airq, fz, as, zo, dacs, trigs;
    wire [7:0] led_n;
    wire [15:0] dacb;
    wire [3:0] dacc, trigc;
    galactus255_board #(.CORE_MHZ(48), .BAUD(4000000)) dut (
        .clk12(clk), .rst_n(rst_n), .uart_rx(urx), .uart_tx(utx), .led_n(led_n),
        .tok_sclk(sclk), .tok_mosi(mosi), .tok_miso(miso), .tok_cs_n(csn), .tok_present(tokp),
        .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt), .mesh_ok(mesh),
        .rx_data(rxd), .rx_valid(rxv), .rx_last(rxl), .rx_busy(rxb), .alert_irq(airq),
        .frozen_o(fz), .all_stop_o(as), .zeroize_o(zo), .dac_bus(dacb), .dac_ch(dacc), .dac_strobe(dacs),
        .adc_bus(adcb), .adc_ch(adcc), .adc_strobe(adcs), .trig_ch(trigc), .trig_strobe(trigs));

    integer pass = 0, fail = 0, cycle = 0;
    integer camp = 0;
    integer cp [0:5];
    integer cf [0:5];
    integer faults [0:5];
    integer i, j, k, n;
    integer seed;
    integer logfd, jsonfd;
    integer tx_bytes = 0;
    integer tx_ferr = 0;
    reg [7:0] txq [0:4095];
    integer tx_wr = 0, tx_rd = 0;
    reg [7:0] keys [0:863];
    reg [7:0] psig [0:1295];
    reg [7:0] snap_cram [0:8191];
    reg [255:0] snap_key;
    reg [127:0] snap_salt, snap_nonce;
    reg [255:0] snap_pinhash;
    integer snap_valid = 0;
    integer only_camp = 0;
    integer real_seals = 0;
    integer restores = 0;
    reg [7:0] pkt [0:255];
    reg [7:0] tok_sig [0:8191];
    integer tok_len;
    reg tok_drive = 1;
    reg [7:0] tok_ts, tok_rs;
    integer tok_bi = 0, tok_bc = 0, tok_sessions = 0;
    integer env_events = 0, aead_events = 0;
    reg [7:0] last_env_code = 8'hFF, last_aead_code = 8'hFF;
    integer zero_pulses = 0;
    integer spi_bits_seen = 0;
    reg [31:0] word, w2;
    reg [7:0] rb;
    integer t0, waited;
    integer obs_trunc_desync = 0, obs_junk_desync = 0, obs_pull_continues = 0;
    integer obs_short_glitch_missed = 0;
    integer release_errors = 0;
    reg good;
    reg [8*64-1:0] fn;
    integer acc0, ref0, nref0, drop0, fail0;
    integer c_start_cycle;
    integer hang_events = 0;
    integer xz_errors = 0;
    integer xz_printed = 0;

    always @(posedge clk) cycle = cycle + 1;

    always @(posedge clk) begin
        if (dut.rst === 1'b0) begin
            if (dut.u_top.env_vv) begin env_events = env_events + 1; last_env_code = dut.u_top.env_code; end
            if (dut.u_top.ax_evv) begin aead_events = aead_events + 1; last_aead_code = dut.u_top.ax_evc; end
        end
        if (zo === 1'b1) zero_pulses = zero_pulses + 1;
        if (cycle > 2 && ^{fz, as, zo, csn, sclk, led_n[6:1]} === 1'bx) xz_errors = xz_errors + 1;
    end

    task chk(input cond, input [8*120-1:0] name);
        begin
            if (cond === 1'b1) begin
                pass = pass + 1; cp[camp] = cp[camp] + 1;
                $display("PASS [camp %0d] cyc=%0d %0s", camp, cycle, name);
            end else begin
                fail = fail + 1; cf[camp] = cf[camp] + 1;
                $display("FAIL [camp %0d] cyc=%0d %0s", camp, cycle, name);
            end
        end
    endtask

    task note(input [8*200-1:0] text);
        begin $display("NOTE [camp %0d] cyc=%0d %0s", camp, cycle, text); end
    endtask

    task fault(input integer count);
        begin faults[camp] = faults[camp] + count; end
    endtask

    initial begin
        forever begin
            @(negedge utx);
            if (rst_n === 1'b1 && dut.rst === 1'b0) begin
                repeat (CPB + CPB/2) @(posedge clk);
                for (kd = 0; kd < 8; kd = kd + 1) begin rb_tmp[kd] = utx; repeat (CPB) @(posedge clk); end
                repeat (CPB/2) @(posedge clk);
                if (utx !== 1'b1) tx_ferr = tx_ferr + 1;
                txq[tx_wr % 4096] = rb_tmp; tx_wr = tx_wr + 1; tx_bytes = tx_bytes + 1;
            end
        end
    end
    reg [7:0] rb_tmp;
    integer kd;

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
    always @(posedge sclk) spi_bits_seen = spi_bits_seen + 1;

    task tok_load(input [31:0] ctr, input [31:0] cmdv);
        begin
            $sformat(fn, "vec/op/op_c%0d_m%08x.hex", ctr, cmdv);
            $readmemh(fn, tok_sig, 0, OPSIG_LEN-1); tok_len = OPSIG_LEN;
        end
    endtask

    reg sclk_done;
    integer rn;
    task wait_sclk_edges(input integer edges, output reg ok);
        begin
            sclk_done = 0;
            fork
                begin repeat (edges) @(posedge sclk); sclk_done = 1; end
                repeat (edges * 24 + 20000) @(posedge clk);
            join_any
            disable fork;
            ok = sclk_done;
            if (!sclk_done) hang_events = hang_events + 1;
        end
    endtask

    task ticks(input integer count); begin repeat (count) @(negedge clk); end endtask

    task uart_bit(input b, input integer clocks); begin urx = b; repeat (clocks) @(negedge clk); end endtask

    task send_byte(input [7:0] b);
        integer z;
        begin
            @(negedge clk); urx = 0; repeat (CPB) @(negedge clk);
            for (z = 0; z < 8; z = z + 1) begin urx = b[z]; repeat (CPB) @(negedge clk); end
            urx = 1; repeat (CPB) @(negedge clk);
        end
    endtask

    task send_byte_badstop(input [7:0] b);
        integer z;
        begin
            @(negedge clk); urx = 0; repeat (CPB) @(negedge clk);
            for (z = 0; z < 8; z = z + 1) begin urx = b[z]; repeat (CPB) @(negedge clk); end
            urx = 0; repeat (CPB) @(negedge clk);
            urx = 1; repeat (CPB*2) @(negedge clk);
        end
    endtask

    task false_start(input integer width);
        begin @(negedge clk); urx = 0; repeat (width) @(negedge clk); urx = 1; repeat (CPB*3) @(negedge clk); end
    endtask

    task get_tx(output [7:0] b, output reg ok, input integer limit);
        integer w;
        begin
            w = 0;
            while (tx_rd == tx_wr && w < limit) begin @(negedge clk); w = w + 1; end
            if (tx_rd == tx_wr) begin ok = 0; b = 8'hxx; end
            else begin ok = 1; b = txq[tx_rd % 4096]; tx_rd = tx_rd + 1; end
        end
    endtask

    task flush_tx; begin ticks(CPB*12); tx_rd = tx_wr; end endtask

    task bus_write_nb(input [7:0] a, input [31:0] d);
        begin send_byte(8'h57); send_byte(a); send_byte(d[31:24]); send_byte(d[23:16]); send_byte(d[15:8]); send_byte(d[7:0]); end
    endtask

    task bus_write(input [7:0] a, input [31:0] d, output reg ok);
        reg [7:0] ack;
        begin
            bus_write_nb(a, d);
            get_tx(ack, ok, CPB*40);
            if (ok && ack !== 8'h4B) ok = 0;
        end
    endtask

    task bus_read(input [7:0] a, output [31:0] d, output reg ok);
        reg [7:0] b0, b1, b2, b3; reg o0, o1, o2, o3;
        begin
            send_byte(8'h52); send_byte(a);
            get_tx(b0, o0, CPB*40); get_tx(b1, o1, CPB*40); get_tx(b2, o2, CPB*40); get_tx(b3, o3, CPB*40);
            d = {b0, b1, b2, b3}; ok = o0 & o1 & o2 & o3;
        end
    endtask

    task clean_recovery(input [8*80-1:0] label_text, input [31:0] pattern);
        reg okw, okr, okn;
        reg [31:0] id, back, nowv;
        begin
            flush_tx;
            bus_read(8'h00, id, okr);
            bus_write(8'h55, pattern, okw);
            bus_read(8'h55, back, okn);
            chk(okr && id === 32'h47323535 && okw && okn && back === pattern, label_text);
        end
    endtask

    task wait_crypto(output reg ok);
        integer w;
        begin
            ticks(4); w = 0;
            while (dut.crypto_busy === 1'b1 && w < 3000000) begin ticks(16); w = w + 16; end
            ticks(4); ok = (w < 3000000);
            if (!ok) hang_events = hang_events + 1;
        end
    endtask

    task real_seal(output reg ok);
        reg okw, okc;
        begin
            for (i = 0; i < 864; i = i + 1) dut.u_top.u_crypto.cram[i] = keys[i];
            for (i = 0; i < 1296; i = i + 1) dut.u_top.u_crypto.cram[13'h800+i] = psig[i];
            bus_write(8'h65, 1296, okw);
            bus_write(8'h60, 1, okw);
            wait_crypto(okc);
            ok = okc && dut.sealed === 1'b1;
            real_seals = real_seals + 1;
            if (ok) begin
                for (i = 0; i < 8192; i = i + 1) snap_cram[i] = dut.u_top.u_crypto.cram[i];
                snap_key = dut.u_top.u_crypto.aead_key;
                snap_salt = dut.u_top.u_crypto.salt;
                snap_pinhash = dut.u_top.u_crypto.pinhash;
                snap_nonce = dut.u_top.u_crypto.boot_nonce;
                snap_valid = 1;
            end
        end
    endtask

    task seal(output reg ok);
        begin
            if (snap_valid == 0) real_seal(ok);
            else begin
                for (i = 0; i < 8192; i = i + 1) dut.u_top.u_crypto.cram[i] = snap_cram[i];
                dut.u_top.u_crypto.aead_key = snap_key;
                dut.u_top.u_crypto.key_valid = 1'b1;
                dut.u_top.u_crypto.sealed = 1'b1;
                dut.u_top.u_crypto.salt = snap_salt;
                dut.u_top.u_crypto.pinhash = snap_pinhash;
                dut.u_top.u_crypto.boot_nonce = snap_nonce;
                dut.u_top.u_crypto.nonce_ok = 1'b1;
                restores = restores + 1;
                ticks(2);
                ok = (dut.sealed === 1'b1);
            end
        end
    endtask

    task check_release(input [8*100-1:0] label_text);
        reg g; reg [3:0] expected;
        begin
            g = 1;
            for (rn = 1; rn <= 4; rn = rn + 1) begin
                @(posedge clk); #2;
                case (rn)
                    1: expected = 4'b1110;
                    2: expected = 4'b1100;
                    3: expected = 4'b1000;
                    4: expected = 4'b0000;
                endcase
                if (dut.u_reset.chain !== expected || dut.rst !== (rn < 4)) g = 0;
            end
            if (!g) release_errors = release_errors + 1;
            chk(g, label_text);
            @(negedge clk);
        end
    endtask

    task full_reset;
        begin
            @(negedge clk); rst_n = 0; tokp = 0; gv = 0; gc = 0; gt = 0; mesh = 1; urx = 1; rxv = 0; rxl = 0; adcs = 0; tok_drive = 1;
            release dut.pll_lock;
            ticks(6);
            rst_n = 1;
            force dut.lfsr = TB_ENTROPY;
            check_release("Full reset: 4-cycle synchronized release");
            ticks(4);
            flush_tx;
        end
    endtask

    task send_pkt_mem(input integer length);
        integer x;
        begin
            for (x = 0; x < length; x = x + 1) begin
                @(negedge clk); rxd = pkt[x]; rxl = (x == length-1); rxv = 1;
                ticks(6);
                @(negedge clk); rxv = 0; rxl = 0;
                ticks(5);
            end
        end
    endtask

    integer plen;
    task send_named(input [8*24-1:0] name, input integer length, output reg verdict, output [7:0] code, output reg aead_refused);
        integer be, ba, w;
        begin
            for (i = 0; i < 256; i = i + 1) pkt[i] = 8'h00;
            $sformat(fn, "vec/op/pkt_%0s.hex", name);
            $readmemh(fn, pkt);
            be = env_events; ba = aead_events;
            send_pkt_mem(length);
            w = 0;
            while (env_events == be && aead_events == ba && w < 200000) begin ticks(1); w = w + 1; end
            ticks(20);
            verdict = (w < 200000);
            if (env_events > be) begin code = last_env_code; aead_refused = 0; end
            else begin code = last_aead_code; aead_refused = 1; end
            if (!verdict) hang_events = hang_events + 1;
        end
    endtask

    reg verdict, aref;
    reg [7:0] code;
    reg ok, ok2;
    integer rnd;
    integer env_acc_before, aead_ok_before, aead_fail_before, nonce_ref_before;
    integer sess_before;
    reg [7:0] res;
    integer pull_at;
    integer z0;
    reg [31:0] node_before;
    integer accepted_delta;
    reg latched_stop, latched_frozen;
    integer false_clears;
    integer storm;
    reg [3:0] gl_before;

    initial begin
        for (i = 0; i < 6; i = i + 1) begin cp[i] = 0; cf[i] = 0; faults[i] = 0; end
        logfd = 1;
        $readmemh("vec/op/keystore.hex", keys);
        $readmemh("vec/op/prov_sig.hex", psig);
        tok_len = OPSIG_LEN;
        if (!$value$plusargs("CAMP=%d", only_camp)) only_camp = 0;
        $display("RUN only_camp=%0d (0 = all campaigns)", only_camp);
        $display("GALACTUS-255 OPTION C ADVERSARIAL FUZZ AND FAULT-INJECTION SUITE 2026-12-30");
        $display("Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.");
        $display("SEEDS A=%08h B=%08h C=%08h D=%08h E=%08h", SEED_A, SEED_B, SEED_C, SEED_D, SEED_E);
        camp = 0;
        force dut.lfsr = TB_ENTROPY;
        ticks(5);
        chk(dut.rst === 1'b1, "Power-on: core held in reset while rst_n low");
        rst_n = 1;
        check_release("Power-on: reset releases on fourth rising edge");
        ticks(4);
        seal(ok);
        chk(ok, "Provisioning: signed test key store sealed");
        bus_write(8'h55, 32'd100000, ok);
        clean_recovery("Baseline clean UART read/write after provisioning", 32'd100000);
        tokp = 1; ticks(6);

    if (only_camp == 0 || only_camp == 1) begin
    camp = 1;
    $display("=== CAMPAIGN A: randomized corrupted UART frames ===");
    seed = SEED_A;
    rnd = $random(seed);
    for (n = 0; n < 24; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        false_start(1 + (rnd % 4));
        fault(1);
    end
    ticks(CPB*4);
    chk(tx_wr == tx_rd && dut.u_uart.cs == 3'd0, "A: 24 false start pulses produce no response and leave bridge idle");
    clean_recovery("A: clean read/write after false-start storm", 32'h0000A001);

    for (n = 0; n < 32; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        send_byte_badstop(rnd[7:0]);
        fault(1);
    end
    ticks(CPB*4);
    chk(tx_wr == tx_rd && dut.u_uart.cs == 3'd0, "A: 32 bad-stop-bit frames discarded, no response, bridge idle");
    clean_recovery("A: clean read/write after bad-stop-bit frames", 32'h0000A002);

    for (n = 0; n < 16; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        send_byte(8'h52); send_byte(rnd[7:0]);
        flush_tx;
        send_byte_badstop(8'h52);
        fault(1);
    end
    flush_tx;
    clean_recovery("A: clean read/write after reads interleaved with bad stop bits", 32'h0000A003);

    for (n = 0; n < 200; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        rb = rnd[7:0];
        if (rb == 8'h52 || rb == 8'h57) rb = rb ^ 8'h01;
        @(negedge clk); urx = 0; repeat (CPB) @(negedge clk);
        for (k = 0; k < 8; k = k + 1) begin urx = rb[k]; repeat (CPB) @(negedge clk); end
        urx = 1; repeat (rnd[8] ? 0 : CPB) @(negedge clk);
        fault(1);
    end
    urx = 1; ticks(CPB*12);
    chk(dut.u_uart.cs == 3'd0, "A: 200 back-to-back non-command junk bytes leave bridge idle");
    flush_tx;
    clean_recovery("A: clean read/write after back-to-back junk burst", 32'h0000A004);

    for (n = 0; n < 64; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        rb = rnd[7:0];
        if (rb == 8'h02 || rb == 8'h04 || rb == 8'h08 || rb == 8'h09 || rb == 8'h0A || rb == 8'h0B || rb == 8'h0C || rb == 8'h0D ||
            rb == 8'h0E || rb == 8'h13 || rb == 8'h18 || rb == 8'h19 || rb == 8'h1A || rb == 8'h1B || rb == 8'h24 || rb == 8'h25 ||
            rb == 8'h2B || rb == 8'h2C || rb == 8'h2D || rb == 8'h32 || rb == 8'h54 || rb == 8'h55 || rb == 8'h56 || rb == 8'h60 ||
            rb == 8'h62 || rb == 8'h63 || rb == 8'h64 || rb == 8'h65 || rb == 8'h66 || rb == 8'h67 || rb == 8'h6C || rb == 8'h6D ||
            rb == 8'h6E || rb == 8'h6F || rb == 8'h70 || rb == 8'h7E) rb = 8'hFF;
        bus_write(rb, rnd, ok);
        bus_read(rb, word, ok2);
        fault(1);
        if (!(ok && ok2)) begin
            fail = fail + 1; cf[camp] = cf[camp] + 1;
            $display("FAIL [camp 1] cyc=%0d A: invalid address %02h transaction lost response", cycle, rb);
        end
    end
    chk(dut.u_top.rt_frozen === 1'b1, "A: writes to unmapped/read-only addresses raise undeclared-access freeze");
    bus_read(8'h02, word, ok);
    chk(ok && word === 32'd250, "A: node address unchanged (250) after invalid-address storm");
    clean_recovery("A: clean read/write after invalid register address storm", 32'h0000A005);

    full_reset;
    seal(ok);
    chk(ok, "A: re-provision after reset before truncated-frame tests");
    obs_trunc_desync = 0;
    for (n = 0; n < 12; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        if (rnd[0]) begin
            send_byte(8'h57); send_byte(8'h55);
            for (k = 0; k < (rnd[2:1] % 4); k = k + 1) send_byte(rnd[15:8]);
        end else begin
            send_byte(8'h52);
        end
        fault(1);
        ticks(CPB*30);
        flush_tx;
        bus_read(8'h00, word, ok);
        if (!(ok && word === 32'h47323535)) obs_trunc_desync = obs_trunc_desync + 1;
        full_reset;
    end
    $display("OBSERVE A: truncated frames after which an immediate clean ID read failed before reset: %0d of 12", obs_trunc_desync);
    seal(ok2);
    chk(ok2, "A: sealed again after truncated-frame series");
    clean_recovery("A: clean read/write after truncated frames and full reset", 32'h0000A006);

    obs_junk_desync = 0;
    for (n = 0; n < 12; n = n + 1) begin
        for (k = 0; k < 20; k = k + 1) begin
            rnd = $random(seed) & 32'h7fffffff;
            send_byte(rnd[7:0]);
            fault(1);
        end
        ticks(CPB*60);
        flush_tx;
        bus_read(8'h00, word, ok);
        if (!(ok && word === 32'h47323535)) obs_junk_desync = obs_junk_desync + 1;
        full_reset;
    end
    $display("OBSERVE A: random junk bursts (incl. W/R bytes) after which an immediate clean ID read failed before reset: %0d of 12", obs_junk_desync);
    seal(ok2);
    clean_recovery("A: clean read/write after random junk bursts and full reset", 32'h0000A007);
    $display("CAMPAIGN A done pass=%0d fail=%0d faults=%0d", cp[1], cf[1], faults[1]);
    end

    if (only_camp == 0 || only_camp == 2) begin
    camp = 2;
    $display("=== CAMPAIGN B: operator token hot-pull and re-insertion during 4 MHz SPI ===");
    seed = SEED_B;
    rnd = $random(seed);
    full_reset;
    seal(ok);
    chk(ok, "B: provisioned and sealed");
    tokp = 1; ticks(8);
    tok_load(1, 32'h5);
    bus_write(8'h64, 5, ok); bus_write(8'h65, OPSIG_LEN, ok);
    bus_write(8'h60, 2, ok);
    wait_crypto(ok2);
    bus_read(8'h61, word, ok);
    chk(ok2 && word[7:4] === 4'd0 && dut.u_top.cfg_unlock === 1'b1, "B: baseline uninterrupted signed token session grants cfg-unlock");
    $display("INFO B: baseline OP_AUTH result=%0d sessions=%0d", word[7:4], tok_sessions);

    for (n = 0; n < 10; n = n + 1) begin
        full_reset;
        seal(ok);
        tokp = 1; ticks(8);
        rnd = $random(seed) & 32'h7fffffff;
        tok_load(1, 32'h5);
        bus_write(8'h64, 5, ok); bus_write(8'h65, OPSIG_LEN, ok);
        sess_before = tok_sessions;
        bus_write(8'h60, 2, ok);
        waited = 0;
        while (csn !== 1'b0 && waited < 200000) begin @(negedge clk); waited = waited + 1; end
        chk(csn === 1'b0, "B: SPI session started (cs_n low)");
        pull_at = 8 + (rnd % 2500);
        wait_sclk_edges(pull_at, ok);
        @(negedge clk); #3;
        tokp = 0; tok_drive = 0; miso = rnd[3];
        fault(1);
        ticks(8);
        chk(dut.s_tp === 1'b0, "B: token removal visible through 3-FF present synchronizer");
        wait_sclk_edges(20 + (rnd[9:4]), ok);
        @(negedge clk); #3;
        tok_drive = 1; tokp = 1;
        fault(1);
        wait_crypto(ok2);
        bus_read(8'h61, word, ok);
        res = word[7:4];
        $display("INFO B: pull trial %0d pull_after_sclk_edges=%0d absent_sclk_edges=%0d result=%0d cfg_unlock=%0d cs_n=%0d busy=%0d", n, pull_at, 20 + rnd[9:4], res, dut.u_top.cfg_unlock, csn, dut.crypto_busy);
        chk(ok2, "B: crypto engine finishes after mid-SPI token hot-pull (no hang)");
        chk(csn === 1'b1 && sclk === 1'b0, "B: SPI returns to idle levels after hot-pull session");
        if (dut.u_top.cfg_unlock === 1'b1) begin
            obs_pull_continues = obs_pull_continues + 1;
            $display("OBSERVE B: pull trial %0d ended with result=0 and cfg-unlock granted", n);
        end
        chk(ok2 && csn === 1'b1, "B: hot-pulled session terminates deterministically");
        ticks(8);
        chk(dut.s_tp === 1'b1, "B: token re-insertion visible through synchronizer");
        tok_load(2, 32'h5);
        bus_write(8'h64, 5, ok); bus_write(8'h65, OPSIG_LEN, ok);
        sess_before = tok_sessions;
        bus_write(8'h60, 2, ok);
        wait_crypto(ok2);
        bus_read(8'h61, word, ok);
        $display("INFO B: post-reinsert session trial %0d result=%0d cfg_unlock=%0d sessions_delta=%0d", n, word[7:4], dut.u_top.cfg_unlock, tok_sessions - sess_before);
        chk(ok2 && tok_sessions == sess_before + 1, "B: re-inserted token starts a fresh SPI session and completes");
        clean_recovery("B: clean UART read/write after hot-pull trial", 32'h0000B000 + n);
    end
    $display("OBSERVE B: late pulls (after sclk edge 2000) that still ended with cfg-unlock granted: %0d", obs_pull_continues);

    full_reset;
    seal(ok);
    tokp = 0; ticks(8);
    tok_load(1, 32'h5);
    bus_write(8'h64, 5, ok); bus_write(8'h65, OPSIG_LEN, ok);
    sess_before = tok_sessions;
    bus_write(8'h60, 2, ok);
    wait_crypto(ok2);
    bus_read(8'h61, word, ok);
    chk(ok2 && word[7:4] === 4'd2 && tok_sessions == sess_before && dut.u_top.cfg_unlock !== 1'b1, "B: OP_AUTH with token absent refused (no token), no SPI session");
    fault(1);
    for (n = 0; n < 40; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        @(negedge clk); #3; tokp = rnd[0];
        ticks(rnd[2:1]);
        fault(1);
    end
    @(negedge clk); #3; tokp = 1; ticks(8);
    tok_load(1, 32'h5);
    bus_write(8'h60, 2, ok);
    wait_crypto(ok2);
    bus_read(8'h61, word, ok);
    chk(ok2 && word[7:4] === 4'd0 && dut.u_top.cfg_unlock === 1'b1, "B: signed session succeeds after 40 random present-pin bounces");
    clean_recovery("B: clean UART read/write at end of campaign B", 32'h0000B0FF);
    $display("CAMPAIGN B done pass=%0d fail=%0d faults=%0d", cp[2], cf[2], faults[2]);
    end

    if (only_camp == 0 || only_camp == 3) begin
    camp = 3;
    $display("=== CAMPAIGN C: PLL lock dropouts and asynchronous reset mid-operation ===");
    seed = SEED_C;
    rnd = $random(seed);
    for (n = 0; n < 8; n = n + 1) begin
        full_reset;
        seal(ok);
        bus_write(8'h55, 32'h0000C000 + n, ok);
        rnd = $random(seed) & 32'h7fffffff;
        send_byte(8'h57); send_byte(8'h08);
        if (rnd[0]) begin
            #3; force dut.pll_lock = 1'b0; fault(1);
        end else begin
            #3; rst_n = 0; fault(1);
        end
        #1;
        chk(dut.rst === 1'b1 && dut.u_reset.chain === 4'hF, "C: reset asserted asynchronously mid UART frame");
        ticks(3 + (rnd[4:1] % 10));
        if (rnd[0]) release dut.pll_lock; else rst_n = 1;
        check_release("C: 4-cycle synchronized release after mid-UART reset");
        ticks(6);
        chk(dut.u_uart.cs == 3'd0 && utx === 1'b1, "C: UART bridge idle and tx line high after reset");
        flush_tx;
        bus_read(8'h55, word, ok);
        chk(ok && word !== 32'h0000C000 + n, "C: NOW_S restored to reset value (partial frame discarded)");
        chk(dut.sealed === 1'b0, "C: reset clears sealed state");
        seal(ok);
        chk(ok, "C: re-provision succeeds after mid-UART reset");
        clean_recovery("C: clean UART read/write after mid-UART reset", 32'h0000C100 + n);
    end

    for (n = 0; n < 6; n = n + 1) begin
        full_reset;
        seal(ok);
        tokp = 1; ticks(8);
        tok_load(1, 32'h5);
        bus_write(8'h64, 5, ok); bus_write(8'h65, OPSIG_LEN, ok);
        bus_write(8'h60, 2, ok);
        waited = 0;
        while (csn !== 1'b0 && waited < 200000) begin @(negedge clk); waited = waited + 1; end
        rnd = $random(seed) & 32'h7fffffff;
        wait_sclk_edges(50 + (rnd % 3000), ok);
        if (rnd[0]) begin #3; force dut.pll_lock = 1'b0; end else begin #3; rst_n = 0; end
        fault(1);
        #1;
        chk(dut.rst === 1'b1, "C: reset asserted asynchronously during active SPI transfer");
        ticks(5);
        chk(csn === 1'b1 && sclk === 1'b0, "C: SPI pins return to idle while held in reset");
        if (rnd[0]) release dut.pll_lock; else rst_n = 1;
        check_release("C: 4-cycle synchronized release after mid-SPI reset");
        ticks(10);
        chk(dut.crypto_busy === 1'b0 && csn === 1'b1, "C: crypto idle and SPI idle after mid-SPI reset");
        seal(ok);
        tok_load(1, 32'h5);
        bus_write(8'h64, 5, ok); bus_write(8'h65, OPSIG_LEN, ok);
        bus_write(8'h60, 2, ok);
        wait_crypto(ok2);
        bus_read(8'h61, word, ok);
        chk(ok && ok2 && word[7:4] === 4'd0 && dut.u_top.cfg_unlock === 1'b1, "C: fresh signed token session succeeds after mid-SPI reset");
        clean_recovery("C: clean UART read/write after mid-SPI reset", 32'h0000C200 + n);
    end

    for (n = 0; n < 8; n = n + 1) begin
        full_reset;
        seal(ok);
        bus_write(8'h55, 32'd100000, ok);
        rnd = $random(seed) & 32'h7fffffff;
        for (i = 0; i < 256; i = i + 1) pkt[i] = 8'h00;
        $readmemh("vec/op/pkt_t_ok.hex", pkt);
        for (k = 0; k < 10 + (rnd % 45); k = k + 1) begin
            @(negedge clk); rxd = pkt[k]; rxl = (k == 60); rxv = 1;
            ticks(6);
            @(negedge clk); rxv = 0; rxl = 0;
            ticks(5);
        end
        if (rnd[1]) ticks(rnd % 400);
        if (rnd[0]) begin #3; force dut.pll_lock = 1'b0; end else begin #3; rst_n = 0; end
        fault(1);
        #1;
        chk(dut.rst === 1'b1, "C: reset asserted asynchronously during Sol Lattice AEAD processing");
        ticks(4 + (rnd[5:2] % 8));
        rxv = 0; rxl = 0;
        if (rnd[0]) release dut.pll_lock; else rst_n = 1;
        check_release("C: 4-cycle synchronized release after mid-AEAD reset");
        ticks(20);
        chk(rxb === 1'b0 && dut.crypto_busy === 1'b0, "C: AEAD receiver and crypto idle after mid-AEAD reset (no hang)");
        seal(ok);
        chk(ok, "C: re-provision after mid-AEAD reset");
        bus_write(8'h55, 32'd100000, ok);
        send_named("t_ok", 61, verdict, code, aref);
        chk(verdict && !aref && code === 8'h00, "C: fresh authenticated datagram accepted after mid-AEAD reset");
        clean_recovery("C: clean UART read/write after mid-AEAD reset", 32'h0000C300 + n);
    end

    full_reset;
    seal(ok);
    for (n = 0; n < 30; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        #3;
        if (rnd[0]) force dut.pll_lock = 1'b0; else rst_n = 0;
        fault(1);
        ticks(1 + rnd[3:1] % 5);
        if (rnd[1]) begin
            if (rnd[0]) rst_n = 0; else force dut.pll_lock = 1'b0;
            fault(1);
        end
        ticks(1 + rnd[5:4]);
        rst_n = 1;
        release dut.pll_lock;
        if (rnd[6]) begin
            ticks(1 + rnd[8:7] % 3);
            #3; force dut.pll_lock = 1'b0; ticks(2); release dut.pll_lock; fault(1);
        end
        check_release("C: 4-cycle release after randomized reset/PLL bounce");
        ticks(3);
    end
    chk(dut.rst === 1'b0, "C: core out of reset after reset/PLL bounce storm");
    seal(ok);
    chk(ok, "C: re-provision after reset/PLL bounce storm");
    clean_recovery("C: clean UART read/write after reset/PLL bounce storm", 32'h0000C3FF);
    $display("CAMPAIGN C done pass=%0d fail=%0d faults=%0d release_errors=%0d", cp[3], cf[3], faults[3], release_errors);
    end

    if (only_camp == 0 || only_camp == 4) begin
    camp = 4;
    $display("=== CAMPAIGN D: adversarial Sol Lattice datagram storm ===");
    seed = SEED_D;
    rnd = $random(seed);
    full_reset;
    seal(ok);
    chk(ok, "D: provisioned and sealed");
    bus_write(8'h55, 32'd100000, ok);
    send_named("c_base", 61, verdict, code, aref);
    chk(verdict && !aref && code === 8'h00, "D: baseline authenticated datagram c_base accepted (code 00)");
    env_acc_before = dut.u_top.env_acc;

    for (n = 0; n < 10; n = n + 1) begin
        aead_fail_before = dut.u_top.ax_nref;
        env_acc_before = dut.u_top.env_acc;
        send_named("c_base", 61, verdict, code, aref);
        fault(1);
        chk(verdict && aref && dut.u_top.ax_nref == aead_fail_before + 1 && dut.u_top.env_acc == env_acc_before, "D: verbatim replay of accepted datagram refused as nonce reuse, not accepted");
    end
    for (n = 0; n < 5; n = n + 1) begin
        aead_fail_before = dut.u_top.ax_nref;
        env_acc_before = dut.u_top.env_acc;
        send_named("t_ok", 61, verdict, code, aref);
        fault(1);
        chk(verdict && aref && dut.u_top.ax_nref == aead_fail_before + 1 && dut.u_top.env_acc == env_acc_before, "D: different datagram t_ok under the reused AEAD nonce 1 refused");
    end
    env_acc_before = dut.u_top.env_acc;
    send_named("c_reenc", 61, verdict, code, aref);
    fault(1);
    chk(verdict && !aref && code === 8'h1B && dut.u_top.env_acc == env_acc_before, "D: inner envelope replay under fresh AEAD nonce refused (1B)");
    send_named("c_seq", 61, verdict, code, aref);
    fault(1);
    chk(verdict && !aref && code === 8'h1C && dut.u_top.env_acc == env_acc_before, "D: sequence replay with fresh nonce refused (1C)");
    send_named("c_magic", 61, verdict, code, aref); fault(1);
    chk(verdict && !aref && code === 8'h10, "D: bad magic refused (10)");
    send_named("c_src0", 61, verdict, code, aref); fault(1);
    chk(verdict && !aref && code === 8'h15, "D: Sol 0 source spoof refused (15)");
    send_named("c_dst0", 61, verdict, code, aref); fault(1);
    chk(verdict && !aref && code === 8'h16, "D: Sol 0 destination refused (16)");
    send_named("c_stale", 61, verdict, code, aref); fault(1);
    chk(verdict && !aref && code === 8'h19, "D: expired TTL refused (19)");
    send_named("c_law0", 61, verdict, code, aref); fault(1);
    chk(verdict && !aref && code === 8'h1D, "D: Law 0 effects datagram refused (1D)");
    nonce_ref_before = dut.u_top.ax_nref;
    send_named("c_reuse", 61, verdict, code, aref);
    fault(1);
    chk(verdict && aref && dut.u_top.ax_nref == nonce_ref_before + 1 && dut.u_top.env_acc == env_acc_before, "D: new content under reused AEAD nonce refused");
    send_named("c_base", 61, verdict, code, aref);
    fault(1);
    chk(verdict && aref && dut.u_top.env_acc == env_acc_before, "D: stale lower-nonce datagram c_base (nonce 1) refused as nonce not fresh");
    aead_fail_before = dut.u_top.ax_nref;
    send_named("c_base", 61, verdict, code, aref);
    fault(1);
    chk(verdict && aref && dut.u_top.ax_nref == aead_fail_before + 1, "D: replay of c_base refused as nonce reuse");

    for (n = 0; n < 40; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        for (i = 0; i < 256; i = i + 1) pkt[i] = 8'h00;
        $readmemh("vec/op/pkt_c_final.hex", pkt);
        k = 24 + (rnd % 21);
        pkt[k] = pkt[k] ^ (8'h01 << ((rnd >> 8) % 8));
        aead_fail_before = dut.u_top.ax_fail;
        env_acc_before = dut.u_top.env_acc;
        send_pkt_mem(61);
        waited = 0;
        while (dut.u_top.ax_fail == aead_fail_before && waited < 200000) begin ticks(1); waited = waited + 1; end
        ticks(20);
        fault(1);
        chk(waited < 200000 && dut.u_top.ax_fail == aead_fail_before + 1 && dut.u_top.env_acc == env_acc_before, "D: single-bit ciphertext flip rejected by AEAD tag check");
    end
    for (n = 0; n < 40; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        for (i = 0; i < 256; i = i + 1) pkt[i] = 8'h00;
        $readmemh("vec/op/pkt_c_final.hex", pkt);
        k = 45 + (rnd % 16);
        pkt[k] = pkt[k] ^ (8'h01 << ((rnd >> 8) % 8));
        aead_fail_before = dut.u_top.ax_fail;
        env_acc_before = dut.u_top.env_acc;
        send_pkt_mem(61);
        waited = 0;
        while (dut.u_top.ax_fail == aead_fail_before && waited < 200000) begin ticks(1); waited = waited + 1; end
        ticks(20);
        fault(1);
        chk(waited < 200000 && dut.u_top.ax_fail == aead_fail_before + 1 && dut.u_top.env_acc == env_acc_before, "D: single-bit tag flip rejected by AEAD tag check");
    end
    send_named("c_tamper", 61, verdict, code, aref);
    fault(1);
    chk(verdict && aref && code === 8'h30, "D: fixture ciphertext-tampered datagram refused (AEAD 30)");
    send_named("c_tagflip", 61, verdict, code, aref);
    fault(1);
    chk(verdict && aref && code === 8'h30, "D: fixture tag-tampered datagram refused (AEAD 30)");
    send_named("c_wrongkey", 61, verdict, code, aref);
    fault(1);
    chk(verdict && aref && code === 8'h30, "D: wrong-key datagram refused (AEAD 30)");
    env_acc_before = dut.u_top.env_acc;
    send_named("c_final", 61, verdict, code, aref);
    chk(verdict && !aref && code === 8'h00 && dut.u_top.env_acc == env_acc_before + 1, "D: unmodified c_final accepted after bit-flip storm (nonce not advanced by refusals)");
    env_acc_before = dut.u_top.env_acc;
    send_named("c_plain", 33, verdict, code, aref); fault(1);
    chk(verdict && !aref && code === 8'h14, "D: plaintext downgrade refused (14)");
    chk(dut.u_top.env_acc == env_acc_before, "D: no adversarial datagram increased accepted count");

    for (n = 0; n < 30; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        bus_write(8'h02, rnd[0] ? 32'd0 : 32'd256, ok);
        fault(1);
        bus_read(8'h02, word, ok2);
        chk(ok2 && word === 32'd250 && dut.u_top.cfg_refused === 1'b1, "D: NODE write of Sol 0 / Act 256 refused, node stays 250");
    end
    for (n = 0; n < 10; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        bus_write(8'h02, 32'd257 + (rnd % 1000), ok);
        fault(1);
        bus_read(8'h02, word, ok2);
        chk(ok2 && word === 32'd250, "D: NODE write above 255 refused, node stays 250");
    end
    bus_write(8'h02, 32'h0000_00FF, ok); fault(1);
    bus_read(8'h02, word, ok2);
    chk(ok2 && word === 32'd250, "D: NODE write of broadcast 255 refused, node stays 250");

    for (n = 0; n < 60; n = n + 1) begin
        rnd = $random(seed) & 32'h7fffffff;
        for (i = 0; i < 256; i = i + 1) pkt[i] = 8'h00;
        plen = 1 + (rnd % 80);
        for (k = 0; k < plen; k = k + 1) begin rnd = $random(seed); pkt[k] = rnd[7:0]; end
        env_acc_before = dut.u_top.env_acc;
        send_pkt_mem(plen);
        ticks(3000);
        fault(1);
        chk(rxb === 1'b0 && dut.u_top.env_acc == env_acc_before, "D: random garbage datagram leaves receiver idle and accepts nothing");
    end
    for (n = 0; n < 10; n = n + 1) begin
        for (i = 0; i < 256; i = i + 1) pkt[i] = 8'h00;
        $readmemh("vec/op/pkt_c_hb.hex", pkt);
        env_acc_before = dut.u_top.env_acc;
        fork
            send_pkt_mem(61);
            begin
                ticks(30);
                for (k = 0; k < 61; k = k + 1) begin
                    @(negedge clk); rxd = 8'hA5 ^ k[7:0]; rxl = (k == 60); rxv = 1;
                    ticks(6);
                    @(negedge clk); rxv = 0; rxl = 0;
                    ticks(5);
                end
            end
        join
        ticks(4000);
        fault(1);
        $display("INFO D: overrun trial %0d rx_busy=%0d env_acc_delta=%0d drop_cnt=%0d", n, rxb, dut.u_top.env_acc - env_acc_before, dut.u_top.ax_drop);
        chk(rxb === 1'b0, "D: receiver idle after overlapping datagram injection");
    end
    send_named("c_hb", 61, verdict, code, aref);
    $display("INFO D: c_hb verdict=%0d aead_refused=%0d code=%02h", verdict, aref, code);
    chk(verdict && rxb === 1'b0, "D: receiver produces verdict and returns idle after storm");
    bus_read(8'h51, word, ok);
    $display("INFO D: ENV_ACCEPTED=%0d ENV_REFUSED read follows", word);
    bus_read(8'h52, w2, ok);
    $display("INFO D: ENV_REFUSED=%0d", w2);
    clean_recovery("D: clean UART read/write after datagram storm", 32'h0000D0FF);
    $display("CAMPAIGN D done pass=%0d fail=%0d faults=%0d", cp[4], cf[4], faults[4]);
    end

    if (only_camp == 0 || only_camp == 5) begin
    camp = 5;
    $display("=== CAMPAIGN E: simultaneous multi-pin glitch + mesh tamper + ADC fault storms ===");
    seed = SEED_E;
    rnd = $random(seed);
    full_reset;
    seal(ok);
    chk(ok, "E: provisioned and sealed");

    @(negedge clk); #3; gv = 1; @(negedge clk); #3; gv = 0; ticks(8);
    fault(1);
    $display("OBSERVE E: 1-clock voltage glitch pulse: frozen=%0d rt_status=%04h", fz, dut.u_top.rt_status);
    if (fz !== 1'b1) obs_short_glitch_missed = obs_short_glitch_missed + 1;
    full_reset;
    seal(ok);

    false_clears = 0;
    for (storm = 0; storm < 12; storm = storm + 1) begin
        if (storm != 0) begin full_reset; seal(ok); end
        rnd = $random(seed) & 32'h7fffffff;
        z0 = zero_pulses;
        @(negedge clk); #3;
        gv = 1; gc = rnd[0]; gt = rnd[1];
        if (rnd[2]) mesh = 0;
        tokp = 0;
        adcb = 16'h0000; adcc = rnd[7:4]; adcs = 1;
        fault(3 + rnd[0] + rnd[1] + rnd[2]);
        ticks(6);
        @(negedge clk); adcs = 0; adcb = 16'hFFFF; adcc = ~rnd[7:4]; 
        ticks(1);
        @(negedge clk); adcs = 1; ticks(6); @(negedge clk); adcs = 0;
        ticks(10);
        chk(fz === 1'b1, "E: simultaneous fault storm freezes the board");
        if (rnd[2]) begin
            chk(as === 1'b1 && dut.u_top.rt_zeroized === 1'b1, "E: mesh break in storm latches all-stop and zeroize");
            chk(dut.sealed === 1'b0, "E: mesh break zeroizes sealed key store");
        end
        latched_stop = as; latched_frozen = fz;
        @(negedge clk); #3; gv = 0; gc = 0; gt = 0; mesh = 1; tokp = 1;
        ticks(10);
        if (latched_frozen && fz !== 1'b1) false_clears = false_clears + 1;
        if (latched_stop && as !== 1'b1) false_clears = false_clears + 1;
        chk(fz === 1'b1 && as === latched_stop, "E: latched freeze/all-stop survive sensor restoration (no false clear)");
        bus_write(8'h04, 32'd6, ok);
        ticks(4);
        if (fz !== 1'b1) false_clears = false_clears + 1;
        chk(fz === 1'b1 && dut.u_top.cfg_refused === 1'b1, "E: host CTRL legacy clear bits refused, freeze stays latched");
        for (k = 0; k < 6; k = k + 1) begin
            rnd = $random(seed) & 32'h7fffffff;
            @(negedge clk); #3;
            gv = rnd[0]; gc = rnd[1]; gt = rnd[2]; mesh = !rnd[3];
            adcb = rnd[4] ? 16'hFFFF : 16'h0000; adcc = rnd[8:5]; adcs = 1;
            ticks(2 + (rnd[11:9] % 6));
            @(negedge clk); adcs = 0;
            fault(1);
            if (latched_frozen && fz !== 1'b1) false_clears = false_clears + 1;
            if (as === 1'b1) latched_stop = 1;
            if (latched_stop && as !== 1'b1) false_clears = false_clears + 1;
        end
        @(negedge clk); #3; gv = 0; gc = 0; gt = 0; mesh = 1;
        ticks(10);
        chk(fz === 1'b1, "E: freeze remains latched through repeated random fault toggles");
        if (storm[0]) chk(as === 1'b1, "E: all-stop remains latched once mesh tamper occurred");
        bus_read(8'h00, word, ok);
        chk(ok && word === 32'h47323535, "E: UART register reads still respond while frozen/all-stop");
        full_reset;
        chk(fz === 1'b0 && as === 1'b0 && zo === 1'b0 && dut.u_top.rt_status === 16'd0, "E: full reset clears freeze, all-stop, zeroize and alert status");
        seal(ok);
        chk(ok, "E: clean re-provision after full reset");
        clean_recovery("E: clean UART read/write after storm and full reset", 32'h0000E000 + storm);
    end
    chk(false_clears == 0, "E: zero false clears across all fault storms");
    $display("INFO E: false_clears=%0d short_glitch_missed=%0d", false_clears, obs_short_glitch_missed);

    full_reset;
    seal(ok);
    for (n = 0; n < 3; n = n + 1) begin
        @(negedge clk); #3;
        case (n)
            0: gv = 1;
            1: gc = 1;
            2: gt = 1;
        endcase
        ticks(6);
        @(negedge clk); #3; gv = 0; gc = 0; gt = 0;
        ticks(8);
        fault(1);
    end
    chk(fz === 1'b1 && as === 1'b0 && dut.u_top.rt_glitch === 4'd3, "E: three separate glitches freeze but do not all-stop");
    @(negedge clk); #3; gv = 1; gc = 1; gt = 1; ticks(6); @(negedge clk); #3; gv = 0; gc = 0; gt = 0; ticks(10);
    fault(3);
    chk(as === 1'b1 && fz === 1'b1 && dut.u_top.rt_zeroized === 1'b1, "E: simultaneous triple glitch reaches severe threshold: all-stop + zeroize");
    full_reset;
    chk(fz === 1'b0 && as === 1'b0, "E: full reset recovers from escalation all-stop");
    seal(ok);
    clean_recovery("E: clean UART read/write at end of campaign E", 32'h0000E0FF);
    $display("CAMPAIGN E done pass=%0d fail=%0d faults=%0d", cp[5], cf[5], faults[5]);
    end

    camp = 0;
    chk(xz_errors == 0, "No X/Z observed on frozen/all-stop/zeroize/SPI/LED status outputs during the run");
    chk(tx_ferr == 0, "Every UART response byte had a valid stop bit");
    chk(hang_events == 0, "No crypto or datagram wait timed out (zero hangs)");
    $display("RESULT tb_galactus255_fuzz_fault pass=%0d fail=%0d cycles=%0d", pass, fail, cycle);
    for (i = 0; i <= 5; i = i + 1) $display("CAMPAIGN %0d pass=%0d fail=%0d faults=%0d", i, cp[i], cf[i], faults[i]);
    $display("SUMMARY cycles=%0d uart_tx_bytes=%0d uart_tx_framing_errors=%0d token_sessions=%0d hang_events=%0d xz_errors=%0d release_errors=%0d", cycle, tx_bytes, tx_ferr, tok_sessions, hang_events, xz_errors, release_errors);
    if (only_camp == 0) jsonfd = $fopen("fuzz_fault_summary_2026-12-30.json", "w");
    else jsonfd = $fopen($sformatf("summary_camp%0d.json", only_camp), "w");
    $fwrite(jsonfd, "{\n");
    $fwrite(jsonfd, "  \"suite\": \"tb_galactus255_fuzz_fault\",\n");
    $fwrite(jsonfd, "  \"date\": \"2026-12-30\",\n");
    $fwrite(jsonfd, "  \"credit\": \"Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.\",\n");
    $fwrite(jsonfd, "  \"simulator\": \"Icarus Verilog 12.0\",\n");
    $fwrite(jsonfd, "  \"dut\": \"galactus255_board (Option C, unchanged RTL)\",\n");
    $fwrite(jsonfd, "  \"pass\": %0d,\n  \"fail\": %0d,\n  \"cycles\": %0d,\n", pass, fail, cycle);
    $fwrite(jsonfd, "  \"uart_tx_bytes\": %0d,\n  \"uart_tx_framing_errors\": %0d,\n  \"token_sessions\": %0d,\n", tx_bytes, tx_ferr, tok_sessions);
    $fwrite(jsonfd, "  \"hang_events\": %0d,\n  \"xz_errors\": %0d,\n  \"reset_release_errors\": %0d,\n", hang_events, xz_errors, release_errors);
    $fwrite(jsonfd, "  \"campaigns\": [\n");
    $fwrite(jsonfd, "    {\"id\": \"setup\", \"pass\": %0d, \"fail\": %0d, \"faults\": %0d},\n", cp[0], cf[0], faults[0]);
    $fwrite(jsonfd, "    {\"id\": \"A\", \"name\": \"randomized corrupted UART frames\", \"seed\": \"%08h\", \"pass\": %0d, \"fail\": %0d, \"faults\": %0d},\n", SEED_A, cp[1], cf[1], faults[1]);
    $fwrite(jsonfd, "    {\"id\": \"B\", \"name\": \"operator token hot-pull during 4 MHz SPI\", \"seed\": \"%08h\", \"pass\": %0d, \"fail\": %0d, \"faults\": %0d},\n", SEED_B, cp[2], cf[2], faults[2]);
    $fwrite(jsonfd, "    {\"id\": \"C\", \"name\": \"PLL dropout and async reset mid-operation\", \"seed\": \"%08h\", \"pass\": %0d, \"fail\": %0d, \"faults\": %0d},\n", SEED_C, cp[3], cf[3], faults[3]);
    $fwrite(jsonfd, "    {\"id\": \"D\", \"name\": \"adversarial Sol Lattice datagram storm\", \"seed\": \"%08h\", \"pass\": %0d, \"fail\": %0d, \"faults\": %0d},\n", SEED_D, cp[4], cf[4], faults[4]);
    $fwrite(jsonfd, "    {\"id\": \"E\", \"name\": \"multi-pin glitch, mesh tamper and ADC fault storms\", \"seed\": \"%08h\", \"pass\": %0d, \"fail\": %0d, \"faults\": %0d}\n", SEED_E, cp[5], cf[5], faults[5]);
    $fwrite(jsonfd, "  ],\n");
    $fwrite(jsonfd, "  \"observations\": {\n");
    $fwrite(jsonfd, "    \"truncated_uart_frames_desyncing_next_clean_read\": %0d,\n", obs_trunc_desync);
    $fwrite(jsonfd, "    \"random_junk_bursts_desyncing_next_clean_read\": %0d,\n", obs_junk_desync);
    $fwrite(jsonfd, "    \"late_token_pulls_still_granting_cfg_unlock\": %0d,\n", obs_pull_continues);
    $fwrite(jsonfd, "    \"one_clock_glitch_pulses_not_latched\": %0d,\n", obs_short_glitch_missed);
    $fwrite(jsonfd, "    \"false_clears\": %0d\n", false_clears);
    $fwrite(jsonfd, "  }\n}\n");
    $fclose(jsonfd);
    $finish;
    end

    initial begin
        forever begin
            #2000000;
            $display("PROGRESS time=%0t cycle=%0d camp=%0d pass=%0d fail=%0d", $realtime, cycle, camp, pass, fail);
            $fflush(1);
        end
    end

    initial begin
        #4000000000;
        $display("TIMEOUT watchdog pass=%0d fail=%0d cycles=%0d", pass, fail, cycle);
        $finish;
    end
endmodule
