`timescale 1ns/1ps
module tb_cdc_option_c;
    reg clk = 0;
    reg clock_run = 1;
    always #10 if (clock_run) clk = ~clk;
    reg rst_n = 0;
    reg urx = 1, tokp = 1, miso = 0, gv = 0, gc = 0, gt = 0, mesh = 1;
    reg rxv = 0, rxl = 0, adcs = 0;
    reg [7:0] rxd = 0;
    reg [15:0] adcb = 0;
    reg [3:0] adcc = 0;
    galactus255_board #(.CORE_MHZ(48), .BAUD(4000000)) dut (
        .clk12(clk), .rst_n(rst_n), .uart_rx(urx), .uart_tx(), .led_n(),
        .tok_sclk(), .tok_mosi(), .tok_miso(miso), .tok_cs_n(), .tok_present(tokp),
        .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt), .mesh_ok(mesh),
        .rx_data(rxd), .rx_valid(rxv), .rx_last(rxl), .rx_busy(), .alert_irq(),
        .frozen_o(), .all_stop_o(), .zeroize_o(), .dac_bus(), .dac_ch(), .dac_strobe(),
        .adc_bus(adcb), .adc_ch(adcc), .adc_strobe(adcs), .trig_ch(), .trig_strobe());

    wire standalone_mesh, standalone_frozen, standalone_stop, standalone_valid;
    wire [7:0] standalone_code;
    redteam_monitor #(.RATE_WINDOW_LOG2(8)) standalone (
        .clk(clk), .rst(dut.rst), .glitch_volt(gv), .glitch_clk(gc), .glitch_temp(gt),
        .mesh_ok(mesh), .unknown_opcode(1'b0), .undeclared_access(1'b0),
        .rate_event(1'b0), .rate_limit(16'hFFFF), .drift_value(16'd0), .drift_limit(16'hFFFF),
        .ext_allstop(1'b0), .op_chip_ok(1'b0), .pin_ok(1'b0), .freeze_clear_req(1'b0),
        .allstop_clear_req(1'b0), .quorum_ok(1'b0), .alert_valid(standalone_valid),
        .alert_code(standalone_code), .alert_sev(), .frozen(standalone_frozen),
        .all_stop(standalone_stop), .zeroize(), .zeroized(), .alert_status(),
        .alert_count(), .glitch_count(), .coalesced(), .mesh_intact(standalone_mesh));

    reg unit_rst_n = 1, unit_lock = 1, unit_rst = 0, unit_in = 0;
    wire unit_reset, unit2, unit_tel;
    cdc_reset_sync u_reset (.clk(clk), .rst_n(unit_rst_n), .pll_lock(unit_lock), .rst(unit_reset));
    cdc_sync_2ff u_two (.clk(clk), .rst(unit_rst), .din(unit_in), .dout(unit2));
    cdc_sync_2ff #(.INIT(1'b1)) u_tel (.clk(clk), .rst(unit_rst), .din(unit_in), .dout(unit_tel));

    reg [7:0] spi_data = 0;
    integer spi_index = 0;
    reg spi_enabled = 0;
    always @(negedge dut.tok_sclk) if (spi_enabled && !dut.tok_cs_n) begin
        spi_index = spi_index + 1;
        if (spi_index < 8) miso = spi_data[7-spi_index];
        else miso = 0;
    end

    integer pass = 0, fail = 0;
    integer i, j, k, cyc;
    integer rx_count = 0, adc_count = 0, lfsr_errors = 0, lfsr_checks = 0;
    integer edge_errors = 0;
    reg ok;
    reg [8:0] last_rx, expected_rx;
    reg [19:0] expected_adc;
    reg [127:0] prev_lfsr;
    reg [31:0] seed = 32'h1234ABCD;
    realtime last_edge = -1.0, changed_at, elapsed;
        wire [3:0] board_sensors = {dut.u_top.u_rt.mesh_intact, dut.u_top.u_rt.t_s, dut.u_top.u_rt.c_s, dut.u_top.u_rt.v_s};
    wire [3:0] stand_sensors = {standalone.mesh_intact, standalone.t_s, standalone.c_s, standalone.v_s};

    task chk(input cond, input [8*100-1:0] name);
        begin
            if (cond === 1'b1) begin pass = pass + 1;
            end else begin
                fail = fail + 1;
                $display("FAIL %0s at %0t", name, $realtime);
            end
        end
    endtask

    always @(posedge clk) begin
        last_edge = $realtime;
        prev_lfsr = dut.lfsr;
        if (dut.rst === 1'b0 && ^prev_lfsr !== 1'bx) begin
            prev_lfsr = {prev_lfsr[126:0], prev_lfsr[127] ^ prev_lfsr[125] ^ prev_lfsr[100] ^ prev_lfsr[98] ^ dut.uart_rx_sync};
            #1;
            lfsr_checks = lfsr_checks + 1;
            if (dut.lfsr !== prev_lfsr && dut.rst === 1'b0) lfsr_errors = lfsr_errors + 1;
        end else #1;
        if (dut.rst === 1'b0) begin
            if (dut.rxv_q === 1'b1) begin
                rx_count = rx_count + 1;
                last_rx = {dut.rxl_q, dut.rxd_q};
            end
            if (dut.adc_valid != 16'd0 && ^dut.adc_valid !== 1'bx) begin
                adc_count = adc_count + 1;
            end
        end
    end

    always @(unit2) begin
        if ($time > 0 && $realtime != last_edge) edge_errors = edge_errors + 1;
    end

    reg [8:0] sent [0:31];
    integer sent_count = 0, received_count = 0, received_errors = 0;
    always @(posedge clk) begin
        if (!dut.rst && dut.u_top.u_aead_rx.bwe) begin
            if (dut.u_top.u_aead_rx.ba !== received_count[10:0] ||
                dut.u_top.u_aead_rx.bwd !== sent[received_count][7:0] ||
                dut.u_top.u_aead_rx.rx_last !== sent[received_count][8])
                received_errors = received_errors + 1;
            received_count = received_count + 1;
        end
    end

    task reset_board;
        begin
            @(negedge clk);
            rst_n = 0; rxv = 0; adcs = 0;
            repeat (5) @(posedge clk);
            @(negedge clk); rst_n = 1;
            repeat (8) @(posedge clk);
            #2;
        end
    endtask

    function observed(input integer which);
        begin
            case (which)
                0: observed = unit2;
                1: observed = dut.uart_rx_sync;
                2: observed = dut.s_gv;
                3: observed = dut.s_gc;
                4: observed = dut.s_gt;
                5: observed = dut.s_mesh;
                6: observed = dut.s_miso;
                7: observed = dut.s_tp;
                default: observed = 1'bx;
            endcase
        end
    endfunction

    task drive(input integer which, input value);
        begin
            case (which)
                0: unit_in = value;
                1: urx = value;
                2: gv = value;
                3: gc = value;
                4: gt = value;
                5: mesh = value;
                6: miso = value;
                7: tokp = value;
            endcase
        end
    endtask

    task latency(input integer which, input integer stages, input value, input integer phase);
        begin
            @(posedge clk);
            #(phase);
            drive(which, value);
            changed_at = $realtime;
            ok = 1;
            for (cyc = 1; cyc <= stages; cyc = cyc + 1) begin
                @(posedge clk); #2;
                if (cyc < stages) begin
                    if (observed(which) !== !value) ok = 0;
                end else begin
                    if (observed(which) !== value) ok = 0;
                end
                if (which >= 2 && which <= 5) begin
                    if (board_sensors !== stand_sensors) ok = 0;
                end
            end
            elapsed = $realtime - 2.0 - changed_at;
            if (elapsed < (stages - 1) * 20.0 || elapsed > stages * 20.0) ok = 0;
            chk(ok, "single-bit synchronizer latency");
            repeat (2) begin
                @(posedge clk); #2;
                chk(observed(which) === value, "synchronized output holds stable");
            end
        end
    endtask

    task transfer(input integer phase, input integer lastbit);
        integer r0, a0, n;
        reg good;
        reg [8:0] old_rx;
        reg [19:0] old_adc;
        begin
            @(posedge clk); #2;
            old_rx = {dut.rxl_q, dut.rxd_q};
            old_adc = {dut.adc_ch_q, dut.adc_bus_q};
            r0 = rx_count; a0 = adc_count;
            expected_rx = {lastbit[0], seed[7:0]};
            expected_adc = {seed[11:8], seed[31:16]};
            sent[sent_count] = expected_rx;
            sent_count = sent_count + 1;
            @(posedge clk); #0.2;
            rxd = seed[15:8] ^ 8'hA5;
            adcb = ~expected_adc[15:0];
            adcc = ~expected_adc[19:16];
            #0.3;
            @(negedge clk);
            rxd[3:0] = expected_rx[3:0];
            adcb[7:0] = expected_adc[7:0];
            @(posedge clk);
            #(phase);
            {rxl, rxd} = expected_rx;
            {adcc, adcb} = expected_adc;
            rxv = 1; adcs = 1;
            good = 1;
            for (n = 1; n <= 8; n = n + 1) begin
                @(posedge clk); #2;
                if (n < 4 && (dut.rxv_q !== 0 || {dut.rxl_q, dut.rxd_q} !== old_rx)) good = 0;
                if (n == 4 && (dut.rxv_q !== 1 || {dut.rxl_q, dut.rxd_q} !== expected_rx)) good = 0;
                if (n > 4 && dut.rxv_q !== 0) good = 0;
                if (n < 3 && (dut.adc_strobe_q !== 0 || {dut.adc_ch_q, dut.adc_bus_q} !== old_adc)) good = 0;
                if (n == 3 && (dut.adc_strobe_q !== 1 || {dut.adc_ch_q, dut.adc_bus_q} !== expected_adc)) good = 0;
                if (n > 3 && dut.adc_strobe_q !== 0) good = 0;
                if (n == 4) begin
                    if (dut.adc_valid !== (16'd1 << expected_adc[19:16])) good = 0;
                    if (dut.adc_data[expected_adc[19:16]*16 +: 16] !== expected_adc[15:0]) good = 0;
                    rxd = ~expected_rx[7:0]; rxl = ~expected_rx[8];
                    adcb = ~expected_adc[15:0]; adcc = ~expected_adc[19:16];
                end
                if (n > 4) begin
                    if ({dut.rxl_q, dut.rxd_q} !== expected_rx) good = 0;
                    if ({dut.adc_ch_q, dut.adc_bus_q} !== expected_adc) good = 0;
                end
            end
            if (rx_count != r0 + 1 || adc_count != a0 + 1 || last_rx !== expected_rx) good = 0;
            chk(good, "bundled Sol Lattice and ADC transfer");
            rxv = 0; adcs = 0;
            repeat (5) @(posedge clk);
            #2;
        end
    endtask

    task check_release(input integer unit_mode);
        reg good;
        reg value;
        begin
            good = 1;
            for (k = 1; k <= 4; k = k + 1) begin
                @(posedge clk); #2;
                value = unit_mode ? unit_reset : dut.rst;
                if (value !== (k < 4)) good = 0;
            end
            chk(good, "reset releases on exactly the fourth clock");
        end
    endtask

    initial begin
        repeat (3) @(posedge clk);
        #2; rst_n = 1;
        check_release(0);
        repeat (6) @(posedge clk);

        for (i = 0; i < 10; i = i + 1) begin
            for (j = 0; j < 8; j = j + 1) begin
                gv = 0; gc = 0; gt = 0; mesh = 1; miso = 0; tokp = 1; urx = 1; unit_in = 0;
                reset_board;
                if (j == 1 || j == 5 || j == 7) begin
                    latency(j, j < 2 ? 2 : 3, 1'b0, 1 + 2*i);
                    latency(j, j < 2 ? 2 : 3, 1'b1, 19 - 2*i);
                end else begin
                    latency(j, j < 2 ? 2 : 3, 1'b1, 1 + 2*i);
                    latency(j, j < 2 ? 2 : 3, 1'b0, 19 - 2*i);
                end
            end
        end

        gv = 0; gc = 0; gt = 0; mesh = 1; miso = 0; tokp = 1; urx = 1; unit_in = 0;
        reset_board;
        for (i = 0; i < 10; i = i + 1) begin
            @(posedge clk); #(1 + i);
            unit_in = 1; urx = 0; gv = 1; gc = 1; gt = 1; mesh = 0; miso = 1; tokp = 0;
            #3;
            unit_in = 0; urx = 1; gv = 0; gc = 0; gt = 0; mesh = 1; miso = 0; tokp = 1;
            repeat (5) begin
                @(posedge clk); #2;
                chk({unit2, dut.uart_rx_sync, dut.s_gv, dut.s_gc, dut.s_gt, dut.s_mesh, dut.s_miso, dut.s_tp} === 8'b01000101, "inter-clock pulse does not propagate");
            end
        end
        chk(edge_errors == 0, "synchronizer changes only on clock edges");
        chk(!dut.frozen_o && !standalone_frozen, "unsampled pulses do not freeze monitor");

        for (i = 0; i < 16; i = i + 1) begin
            seed = {seed[30:0], seed[31] ^ seed[21] ^ seed[1] ^ seed[0]};
            transfer(1 + (i % 10), 0);
        end
        for (i = 0; i < 16; i = i + 1) begin
            seed = {seed[30:0], seed[31] ^ seed[21] ^ seed[1] ^ seed[0]};
            seed[11:8] = i[3:0];
            transfer(19 - (i % 10), i == 15);
        end
        chk(received_count == 32 && received_errors == 0 && dut.rx_busy, "Sol Lattice receiver stores all bytes and recognizes final byte");

        reset_board;
        j = 0;
        @(negedge clk);
        rxd = 8'h5A; rxl = 0; adcb = 16'h1234; adcc = 4'd3;
        rxv = 1; adcs = 1;
        @(negedge clk); rxv = 0; adcs = 0;
        repeat (1) @(posedge clk);
        #2; rst_n = 0; #1;
        chk(dut.rst === 1'b1, "board reset asserts asynchronously");
        repeat (6) @(posedge clk); #2;
        chk(dut.rxv_q === 0 && dut.adc_strobe_q === 0 && dut.adc_valid === 0, "reset clears in-flight captures");
        reset_board;

        for (i = 0; i < 4; i = i + 1) begin
            gv = 0; gc = 0; gt = 0; mesh = 1;
            reset_board;
            @(posedge clk); #3;
            case (i)
                0: gv = 1;
                1: gc = 1;
                2: gt = 1;
                3: mesh = 0;
            endcase
            repeat (6) @(posedge clk); #2;
            chk(dut.frozen_o && standalone_frozen, "sensor fault freezes board and standalone monitor");
            if (i == 3) chk(dut.all_stop_o && standalone_stop, "mesh break stops board and standalone monitor");
            else chk(!dut.all_stop_o && !standalone_stop, "single glitch does not all-stop");
        end
        gv = 0; gc = 0; gt = 0; mesh = 1;
        reset_board;

        @(negedge clk);
        #1; clock_run = 0;
        #2; rst_n = 0; #1;
        chk(dut.rst === 1'b1, "rst_n asserts reset while clock is stopped");
        #20; rst_n = 1; #20;
        chk(dut.rst === 1'b1, "stopped clock prevents reset release");
        clock_run = 1;
        check_release(0);

        @(posedge clk); #3;
        unit_lock = 0; #1;
        chk(unit_reset === 1'b1, "PLL unlock asserts reset asynchronously");
        repeat (3) @(posedge clk); #2;
        chk(unit_reset === 1'b1, "reset remains asserted without PLL lock");
        unit_lock = 1;
        repeat (2) @(posedge clk); #2;
        chk(unit_reset === 1'b1, "partial reset release remains asserted");
        #1; unit_rst_n = 0; #1;
        chk(unit_reset === 1'b1 && dut.rst === 0, "interrupted release reasserts reset");
        unit_rst_n = 1;
        check_release(1);

        @(negedge clk); #1; clock_run = 0;
        #2; force dut.pll_lock = 1'b0; #1;
        chk(dut.rst === 1'b1, "board PLL unlock asserts asynchronously without clock");
        #10; release dut.pll_lock; #1;
        chk(dut.rst === 1'b1, "board remains reset after PLL lock returns without clock");
        clock_run = 1;
        check_release(0);

        urx = 1; repeat (3) @(posedge clk); #2;
        @(posedge clk); #3; urx = 0; #1;
        chk(dut.uart_rx_sync === 1'b1, "LFSR input does not follow raw UART pin");
        @(posedge clk); #2;
        chk(dut.uart_rx_sync === 1'b1, "LFSR waits for first UART stage");
        @(posedge clk); #2;
        chk(dut.uart_rx_sync === 1'b0, "LFSR receives second UART stage");
        @(posedge clk); #2;
        chk(lfsr_errors == 0 && lfsr_checks > 100, "LFSR matches synchronized UART reference");

        spi_enabled = 1;
        urx = 1;
        reset_board;
        for (i = 0; i < 2; i = i + 1) begin
            spi_data = i == 0 ? 8'hA6 : 8'h59;
            spi_index = 0;
            miso = spi_data[7];
            repeat (5) @(posedge clk);
            @(negedge clk);
            dut.u_top.u_crypto.spi_cs_n = 0;
            dut.u_top.u_crypto.ret2 = dut.u_top.u_crypto.ST_IDLE;
            dut.u_top.u_crypto.st = dut.u_top.u_crypto.ST_XS;
            repeat (110) @(posedge clk);
            #2;
            chk(dut.u_top.u_crypto.x_rx === spi_data && spi_index == 8, "board SPI receives mode-0 token byte through 3-FF synchronizer");
            @(negedge clk); dut.u_top.u_crypto.spi_cs_n = 1;
        end

        $display("RESULT tb_cdc_option_c pass=%0d fail=%0d", pass, fail);
        $finish;
    end

    initial begin
        #2000000;
        $display("RESULT tb_cdc_option_c pass=%0d fail=%0d", pass, fail + 1);
        $finish;
    end
endmodule
