`timescale 1ns/1ps
module tb_galactus255_cosim_bridge;
    localparam integer CPB = 12;
    localparam integer STDIN = 32'h8000_0000;
    localparam integer STDOUT = 32'h8000_0001;
    reg clk = 0;
    always #10.416667 clk = ~clk;
    reg rst_n = 0, uart_rx = 1, tok_present = 0;
    reg glitch_volt = 0, glitch_clk = 0, glitch_temp = 0, mesh_ok = 1;
    reg [7:0] rx_data = 0;
    reg rx_valid = 0, rx_last = 0;
    reg [15:0] adc_bus = 0;
    reg [3:0] adc_ch = 0;
    reg adc_strobe = 0;
    wire uart_tx, tok_sclk, tok_mosi, tok_cs_n, rx_busy, alert_irq, frozen_o, all_stop_o, zeroize_o;
    wire [7:0] led_n;
    wire tok_miso;
    galactus255_board #(.CORE_MHZ(48), .BAUD(4000000)) dut (
        .clk12(clk), .rst_n(rst_n), .uart_rx(uart_rx), .uart_tx(uart_tx), .led_n(led_n),
        .tok_sclk(tok_sclk), .tok_mosi(tok_mosi), .tok_miso(tok_miso), .tok_cs_n(tok_cs_n), .tok_present(tok_present),
        .glitch_volt(glitch_volt), .glitch_clk(glitch_clk), .glitch_temp(glitch_temp), .mesh_ok(mesh_ok),
        .rx_data(rx_data), .rx_valid(rx_valid), .rx_last(rx_last), .rx_busy(rx_busy), .alert_irq(alert_irq),
        .frozen_o(frozen_o), .all_stop_o(all_stop_o), .zeroize_o(zeroize_o),
        .dac_bus(), .dac_ch(), .dac_strobe(), .adc_bus(adc_bus), .adc_ch(adc_ch), .adc_strobe(adc_strobe),
        .trig_ch(), .trig_strobe());

    reg [7:0] tok_sig [0:8191];
    reg [7:0] tok_status;
    reg [63:0] tok_pin;
    integer tok_len;
    integer tok_sessions = 0, tok_bi, tok_bc;
    reg [7:0] tok_ts, tok_rs;
    reg tok_miso_r;
    reg [7:0] tok_req [0:63];
    integer spi_bits = 0, spi_period_errors = 0, spi_bytes_sampled = 0, spi_byte_errors = 0;
    real last_rise = -1.0, rise_delta;
    reg [7:0] first_mosi = 0;
    integer spi_min_period_ps = 0, spi_max_period_ps = 0;
    assign tok_miso = tok_miso_r;
    initial begin tok_status = 8'h5A; tok_pin = 64'h3230323631323133; tok_len = 2512; tok_miso_r = 0; tok_bi = 0; tok_bc = 0; end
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
    always @(negedge tok_cs_n) begin tok_sessions = tok_sessions + 1; tok_bi = 0; tok_bc = 0; tok_ts = tok_resp(0); tok_miso_r = tok_ts[7]; last_rise = -1.0; end
    always @(posedge tok_sclk) if (!tok_cs_n) begin
        spi_bits = spi_bits + 1;
        if (last_rise >= 0.0 && (spi_bits % 8) != 1) begin
            rise_delta = $realtime - last_rise;
            if (rise_delta < 249.9 || rise_delta > 250.1) spi_period_errors = spi_period_errors + 1;
            if (spi_min_period_ps == 0 || rise_delta * 1000.0 < spi_min_period_ps) spi_min_period_ps = rise_delta * 1000.0;
            if (rise_delta * 1000.0 > spi_max_period_ps) spi_max_period_ps = rise_delta * 1000.0;
        end
        last_rise = $realtime;
        tok_rs = {tok_rs[6:0], tok_mosi};
        if (spi_bits == 1) first_mosi = 8'hxx;
    end
    reg [7:0] mosi_shift;
    always @(posedge tok_sclk) if (!tok_cs_n) begin
        mosi_shift = {mosi_shift[6:0], tok_mosi};
        if ((spi_bits % 8) == 0 && tok_bi == 0 && spi_bits != 0) begin end
    end
    always @(negedge tok_sclk) if (!tok_cs_n) begin
        tok_bc = tok_bc + 1;
        if (tok_bc == 8) begin
            if (tok_bi < 37) tok_req[tok_bi] = tok_rs;
            tok_bi = tok_bi + 1; tok_bc = 0; tok_ts = tok_resp(tok_bi);
        end else tok_ts = {tok_ts[6:0], 1'b0};
        tok_miso_r = tok_ts[7];
    end
    always @(negedge tok_cs_n) spi_bits = 0;
    integer pull_at_edge = 0;
    integer pull_done = 0;
    always @(posedge tok_sclk) if (!tok_cs_n && pull_at_edge > 0 && spi_bits >= pull_at_edge) begin
        tok_present = 1'b0; pull_done = pull_done + 1; pull_at_edge = 0;
    end

    integer cycle = 0;
    integer env_events = 0, aead_events = 0;
    integer uart_tx_bytes = 0, uart_rx_bytes = 0, uart_txn = 0;
    integer sol_bytes = 0, sol_packets = 0;
    integer zero_pulses = 0, irq_pulses = 0;
    reg zero_prev = 0, irq_prev = 0;
    always @(posedge clk) begin
        cycle = cycle + 1;
        if (!dut.rst && dut.rxv_q) sol_bytes = sol_bytes + 1;
        if (dut.u_top.env_vv) env_events = env_events + 1;
        if (dut.u_top.ax_evv) aead_events = aead_events + 1;
        if (zeroize_o === 1'b1 && !zero_prev) zero_pulses = zero_pulses + 1;
        if (alert_irq === 1'b1 && !irq_prev) irq_pulses = irq_pulses + 1;
        zero_prev = (zeroize_o === 1'b1);
        irq_prev = (alert_irq === 1'b1);
    end

    task ticks(input integer n);
    begin repeat (n) @(negedge clk); end endtask

    task send_byte(input [7:0] b);
    integer z;
    begin
        @(negedge clk); uart_rx = 0;
        repeat (CPB) @(negedge clk);
        for (z = 0; z < 8; z = z + 1) begin uart_rx = b[z]; repeat (CPB) @(negedge clk); end
        uart_rx = 1;
        repeat (CPB) @(negedge clk);
        uart_rx_bytes = uart_rx_bytes + 1;
    end endtask

    task get_byte(output [7:0] b);
    integer z;
    begin
        @(negedge uart_tx);
        #((CPB + 6) * 20.833334);
        for (z = 0; z < 8; z = z + 1) begin b[z] = uart_tx; #(CPB * 20.833334); end
        uart_tx_bytes = uart_tx_bytes + 1;
    end endtask

    reg [7:0] ack;
    reg [31:0] word;
    integer c0;
    task bus_write(input [7:0] a, input [31:0] d);
    begin
        c0 = cycle;
        fork
            begin send_byte(8'h57); send_byte(a); send_byte(d[31:24]); send_byte(d[23:16]); send_byte(d[15:8]); send_byte(d[7:0]); end
            get_byte(ack);
        join
        uart_txn = uart_txn + 1;
        $display("R WR %02h %08h %02h %0d %0d", a, d, ack, cycle - c0, cycle);
        $fflush(STDOUT);
    end endtask

    task bus_read(input [7:0] a);
    begin
        c0 = cycle;
        fork
            begin send_byte(8'h52); send_byte(a); end
            begin get_byte(word[31:24]); get_byte(word[23:16]); get_byte(word[15:8]); get_byte(word[7:0]); end
        join
        uart_txn = uart_txn + 1;
        $display("R RD %02h %08h %0d %0d", a, word, cycle - c0, cycle);
        $fflush(STDOUT);
    end endtask

    task reply_status(input [8*16-1:0] tag);
    begin
        $display("R %0s cycle=%0d rst_n=%b pll_lock=%b chain=%b rst=%b led_n=%b tok_present=%b tok_sync=%b cs_n=%b sclk=%b frozen=%b all_stop=%b zeroize=%b alert=%b rx_busy=%b sealed=%b locked=%b crypto_busy=%b rt_status=%08h rt_count=%0d rt_glitch=%0d cfg_refused=%b node=%0d cr_result=%0d env_code=%02h env_src=%0d env_dst=%0d env_acc=%0d env_ref=%0d gate_code=%02h gate_pass=%b env_events=%0d aead_events=%0d uart_txn=%0d uart_rx_bytes=%0d uart_tx_bytes=%0d sol_bytes=%0d tok_sessions=%0d spi_bits=%0d spi_period_errors=%0d spi_min_ps=%0d spi_max_ps=%0d zero_pulses=%0d irq_pulses=%0d boot_nonce=%032h auth_ctr=%0d cfg_unlock=%b time=%0.3f",
            tag, cycle, rst_n, dut.pll_lock, dut.u_reset.chain, dut.rst, led_n, tok_present, dut.s_tp, tok_cs_n, tok_sclk,
            frozen_o, all_stop_o, zeroize_o, alert_irq, rx_busy, dut.sealed, dut.locked, dut.crypto_busy,
            dut.u_top.rt_status, dut.u_top.rt_count, dut.u_top.rt_glitch, dut.u_top.cfg_refused, dut.u_top.node_addr,
            dut.u_top.cr_result, dut.u_top.env_code, dut.u_top.env_src, dut.u_top.env_dst, dut.u_top.env_acc, dut.u_top.env_ref,
            dut.u_top.gate_code, dut.u_top.gate_pass, env_events, aead_events, uart_txn, uart_rx_bytes, uart_tx_bytes, sol_bytes,
            tok_sessions, spi_bits, spi_period_errors, spi_min_period_ps, spi_max_period_ps, zero_pulses, irq_pulses,
            dut.u_top.u_crypto.boot_nonce, dut.u_top.u_crypto.auth_ctr, dut.u_top.cfg_unlock, $realtime);
        $fflush(STDOUT);
    end endtask

    reg [8*1024-1:0] line;
    reg [8*32-1:0] cmd;
    reg [8*1024-1:0] arg;
    integer got, n1, n2, k, e0, a0, w, plen;
    reg [7:0] pb [0:4095];
    reg [8*9000-1:0] hex;
    reg [15:0] pair;
    reg [127:0] ent;
    reg running;
    initial begin
        running = 1;
        force dut.pll_lock = 1'b0;
        ticks(3);
        $display("R READY cycle=%0d", cycle);
        $fflush(STDOUT);
        while (running) begin
            got = $fgets(line, STDIN);
            if (got == 0) running = 0;
            else begin
                cmd = ""; arg = ""; n1 = 0; n2 = 0;
                got = $sscanf(line, "%s %h %h", cmd, n1, n2);
                if (cmd == "STATUS") reply_status("STATUS");
                else if (cmd == "COLD") begin
                    rst_n = 0; force dut.pll_lock = 1'b0; ticks(4); reply_status("COLD");
                end
                else if (cmd == "RSTN") begin rst_n = n1[0]; #1; reply_status("RSTN"); end
                else if (cmd == "PLL") begin
                    if (n1[0]) release dut.pll_lock; else force dut.pll_lock = 1'b0;
                    #1; reply_status("PLL");
                end
                else if (cmd == "STEP") begin
                    for (k = 0; k < n1; k = k + 1) begin
                        @(posedge clk); #4;
                        $display("R EDGE %0d chain=%b rst=%b pll_lock=%b rst_n=%b cycle=%0d", k + 1, dut.u_reset.chain, dut.rst, dut.pll_lock, rst_n, cycle);
                    end
                    @(negedge clk);
                    $fflush(STDOUT);
                end
                else if (cmd == "RUN") begin ticks(n1); reply_status("RUN"); end
                else if (cmd == "WR") bus_write(n1[7:0], n2[31:0]);
                else if (cmd == "RD") bus_read(n1[7:0]);
                else if (cmd == "PIN") begin
                    got = $sscanf(line, "%s %s %d", cmd, arg, n1);
                    if (arg == "token") tok_present = n1[0];
                    else if (arg == "gv") glitch_volt = n1[0];
                    else if (arg == "gc") glitch_clk = n1[0];
                    else if (arg == "gt") glitch_temp = n1[0];
                    else if (arg == "mesh") mesh_ok = n1[0];
                    ticks(n2 > 0 ? 0 : 0);
                    reply_status("PIN");
                end
                else if (cmd == "PULLAT") begin
                    pull_at_edge = n1; pull_done = 0;
                    $display("R PULLAT %0d", pull_at_edge); $fflush(STDOUT);
                end
                else if (cmd == "UARTTRUNC") begin
                    send_byte(8'h52);
                    ticks(12 * (32 + 12));
                    $display("R UARTTRUNC parser_state=%0d", dut.u_uart.cs); $fflush(STDOUT);
                    reply_status("UARTTRUNC");
                end
                else if (cmd == "PULLDONE") begin
                    $display("R PULLDONE %0d tok_present=%b", pull_done, tok_present); $fflush(STDOUT);
                end
                else if (cmd == "ENTROPY") begin
                    got = $sscanf(line, "%s %h", cmd, ent);
                    force dut.lfsr = ent;
                    reply_status("ENTROPY");
                end
                else if (cmd == "TOKLOAD") begin
                    got = $sscanf(line, "%s %s %d", cmd, arg, n1);
                    for (k = 0; k < 8192; k = k + 1) tok_sig[k] = 8'h00;
                    $readmemh(arg, tok_sig, 0, n1 - 1);
                    tok_len = n1;
                    $display("R TOKLOAD %0s %0d first=%02h last=%02h", arg, n1, tok_sig[0], tok_sig[n1-1]);
                    $fflush(STDOUT);
                end
                else if (cmd == "TOKSIGLEN") begin tok_len = n1; reply_status("TOKSIGLEN"); end
                else if (cmd == "SOL") begin
                    got = $sscanf(line, "%s %s", cmd, hex);
                    plen = 0;
                    while (hex[8*9000-1 -: 8] == 8'h00 && plen < 9000) hex = hex << 8;
                    k = 0;
                    while (hex[8*9000-1 -: 8] != 8'h00) begin
                        pair = hex[8*9000-1 -: 16]; got = $sscanf(pair, "%h", pb[k]);
                        k = k + 1;
                        hex = hex << 16;
                    end
                    plen = k;
                    e0 = env_events; a0 = aead_events; c0 = cycle;
                    for (k = 0; k < plen; k = k + 1) begin
                        @(negedge clk);
                        rx_data = pb[k]; rx_last = (k == plen - 1); rx_valid = 1;
                        ticks(6);
                        @(negedge clk);
                        rx_valid = 0; rx_last = 0;
                        ticks(5);
                    end
                    sol_packets = sol_packets + 1;
                    w = 0;
                    while (env_events == e0 && aead_events == a0 && w < 20000) begin ticks(1); w = w + 1; end
                    ticks(12);
                    $display("R SOL len=%0d waited=%0d env_delta=%0d aead_delta=%0d latency=%0d", plen, w, env_events - e0, aead_events - a0, cycle - c0);
                    $fflush(STDOUT);
                    reply_status("SOLST");
                end
                else if (cmd == "WAITCRYPTO") begin
                    ticks(4); w = 0;
                    while (dut.crypto_busy === 1'b1 && w < 50000000) begin ticks(32); w = w + 32; end
                    ticks(4);
                    reply_status("WAITCRYPTO");
                end
                else if (cmd == "QUIT") begin
                    reply_status("QUIT");
                    running = 0;
                end
                else begin $display("R ERR unknown"); $fflush(STDOUT); end
            end
        end
        $finish;
    end
endmodule
