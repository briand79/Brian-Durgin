`timescale 1ns/1ps
module tb_u9_bridge_cdc;
    reg         clk;
    reg         rst_n;
    reg         pwr_ok;
    reg         native_bypass;
    reg  [15:0] host_dac_drv;
    reg  [3:0]  tdm_ch;
    reg         dac_valid;
    wire        adc_valid;
    wire        tdm_oe;
    wire        bus_contention_o;
    wire [15:0] tdm_bus;
    reg  [3:0]  trig_ch;
    reg         trig_strobe;
    wire [3:0]  adc_ch;
    reg  [15:0] adc_sd_db;
    reg         adc_busy_a;
    reg         adc_busy_b;
    wire        adc_convst_a_n;
    wire        adc_convst_b_n;
    wire        adc_cs_a_n;
    wire        adc_cs_b_n;
    wire        adc_rd_n;
    wire        adc_reset;
    reg         dac_busy_n;
    wire        dac_sdi;
    wire        dac_sclk;
    wire        dac_sync_n;
    wire        dac_ldac_n;
    wire        dac_clr_n;
    wire        dac_reset_n;
    wire        adc_fault_o;
    wire        dac_overrun_o;

    integer err_cnt;
    reg     mon_en;
    reg     glitch_watch;
    reg     glitch_rose;

    assign tdm_bus = dac_valid ? host_dac_drv : 16'hZZZZ;

    u9_bridge #(
        .CLK_HZ(25000000),
        .CONVST_PULSE_CLKS(2),
        .CONVST_TO_BUSY_CLKS(3),
        .BUSY_TIMEOUT_CLKS(120),
        .RD_LOW_CLKS(2),
        .RD_HIGH_CLKS(2),
        .STROBE_HOLD_CLKS(2),
        .SPI_HALF_DIV(1),
        .SYNC_GAP_CLKS(2),
        .LDAC_LOW_CLKS(2)
    ) dut (
        .clk(clk),
        .rst_n(rst_n),
        .pwr_ok(pwr_ok),
        .native_bypass(native_bypass),
        .tdm_bus(tdm_bus),
        .tdm_ch(tdm_ch),
        .dac_valid(dac_valid),
        .adc_valid(adc_valid),
        .tdm_oe(tdm_oe),
        .bus_contention_o(bus_contention_o),
        .trig_ch(trig_ch),
        .trig_strobe(trig_strobe),
        .adc_ch(adc_ch),
        .adc_sd_db(adc_sd_db),
        .adc_busy_a(adc_busy_a),
        .adc_busy_b(adc_busy_b),
        .adc_convst_a_n(adc_convst_a_n),
        .adc_convst_b_n(adc_convst_b_n),
        .adc_cs_a_n(adc_cs_a_n),
        .adc_cs_b_n(adc_cs_b_n),
        .adc_rd_n(adc_rd_n),
        .adc_reset(adc_reset),
        .dac_busy_n(dac_busy_n),
        .dac_sdi(dac_sdi),
        .dac_sclk(dac_sclk),
        .dac_sync_n(dac_sync_n),
        .dac_ldac_n(dac_ldac_n),
        .dac_clr_n(dac_clr_n),
        .dac_reset_n(dac_reset_n),
        .adc_fault_o(adc_fault_o),
        .dac_overrun_o(dac_overrun_o)
    );

    initial begin
        clk = 1'b0;
        forever #20.0 clk = ~clk;
    end

    always @(dut.adc_busy_a_s or dut.adc_busy_b_s or dut.dac_busy_n_s or dut.pwr_ok_s) begin
        if (mon_en && ($time % 40) != 20) begin
            err_cnt = err_cnt + 1;
        end
    end

    always @(posedge dut.adc_busy_a_s) begin
        if (glitch_watch) begin
            glitch_rose = 1'b1;
        end
    end

    task run_busy_a_latency_test;
        begin
            @(negedge clk);
            #1 adc_busy_a = 1'b1;
            @(posedge clk);
            #1;
            if (dut.adc_busy_a_s !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (dut.adc_busy_a_s !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            @(negedge clk);
            #1 adc_busy_a = 1'b0;
            @(posedge clk);
            #1;
            if (dut.adc_busy_a_s !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (dut.adc_busy_a_s !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    task run_busy_a_glitch_test;
        begin
            glitch_rose  = 1'b0;
            glitch_watch = 1'b1;
            @(negedge clk);
            #5 adc_busy_a = 1'b1;
            #10 adc_busy_a = 1'b0;
            repeat (4) @(posedge clk);
            #1;
            glitch_watch = 1'b0;
            if (glitch_rose !== 1'b0 || dut.adc_busy_a_s !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    task run_dac_busy_latency_test;
        begin
            @(negedge clk);
            #1 dac_busy_n = 1'b0;
            @(posedge clk);
            #1;
            if (dut.dac_busy_n_s !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (dut.dac_busy_n_s !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            @(negedge clk);
            #1 dac_busy_n = 1'b1;
            @(posedge clk);
            #1;
            if (dut.dac_busy_n_s !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (dut.dac_busy_n_s !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    task run_async_adc_conversion_test;
        integer rd_idx;
        begin
            @(posedge clk);
            trig_ch     <= 4'd5;
            trig_strobe <= 1'b1;
            @(posedge clk);
            trig_strobe <= 1'b0;
            @(negedge adc_convst_a_n);
            @(negedge clk);
            adc_busy_a = 1'b1;
            repeat (5) @(posedge clk);
            @(negedge clk);
            adc_busy_a = 1'b0;
            rd_idx = 0;
            while (rd_idx < 8) begin
                @(negedge adc_rd_n);
                adc_sd_db <= 16'hA000 + rd_idx[15:0];
                @(posedge adc_rd_n);
                rd_idx = rd_idx + 1;
            end
            @(posedge adc_valid);
            #1;
            if (adc_ch !== 4'd5 || tdm_bus !== 16'hA005 || adc_fault_o !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            repeat (4) @(posedge clk);
        end
    endtask

    task run_pwr_ok_latency_test;
        begin
            @(negedge clk);
            #1 pwr_ok = 1'b0;
            @(posedge clk);
            #1;
            if (dut.pwr_ok_s !== 1'b1 || adc_reset !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (dut.pwr_ok_s !== 1'b0 || adc_reset !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (adc_reset !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            @(negedge clk);
            #1 pwr_ok = 1'b1;
            @(posedge clk);
            #1;
            if (dut.pwr_ok_s !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (dut.pwr_ok_s !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (adc_reset !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    task run_pwr_ok_glitch_test;
        begin
            @(negedge clk);
            #5 pwr_ok = 1'b0;
            #10 pwr_ok = 1'b1;
            repeat (4) @(posedge clk);
            #1;
            if (dut.pwr_ok_s !== 1'b1 || adc_reset !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    initial begin
        err_cnt       = 0;
        mon_en        = 1'b0;
        glitch_watch  = 1'b0;
        glitch_rose   = 1'b0;
        rst_n         = 1'b0;
        pwr_ok        = 1'b0;
        native_bypass = 1'b0;
        host_dac_drv  = 16'd0;
        tdm_ch        = 4'd0;
        dac_valid     = 1'b0;
        trig_ch       = 4'd0;
        trig_strobe   = 1'b0;
        adc_sd_db     = 16'd0;
        adc_busy_a    = 1'b0;
        adc_busy_b    = 1'b0;
        dac_busy_n    = 1'b1;

        repeat (4) @(posedge clk);
        rst_n = 1'b1;
        repeat (2) @(posedge clk);
        pwr_ok = 1'b1;
        repeat (4) @(posedge clk);
        #1;
        if (dut.pwr_ok_s !== 1'b1 || dut.dac_busy_n_s !== 1'b1 ||
            dut.adc_busy_a_s !== 1'b0 || dut.adc_busy_b_s !== 1'b0) begin
            err_cnt = err_cnt + 1;
        end
        mon_en = 1'b1;

        run_busy_a_latency_test;
        run_busy_a_glitch_test;
        run_dac_busy_latency_test;
        run_async_adc_conversion_test;
        run_pwr_ok_latency_test;
        run_pwr_ok_glitch_test;

        mon_en = 1'b0;
        if (err_cnt == 0) begin
            $display("PASS tb_u9_bridge_cdc");
        end else begin
            $display("FAIL tb_u9_bridge_cdc errors=%0d", err_cnt);
        end
        $finish;
    end
endmodule
