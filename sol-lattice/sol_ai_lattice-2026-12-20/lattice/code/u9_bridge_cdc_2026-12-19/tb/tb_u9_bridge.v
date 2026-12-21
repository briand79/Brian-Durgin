`timescale 1ns/1ps
module tb_u9_bridge;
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

    integer     err_cnt;
    integer     cycle_cnt;
    reg  [15:0] bank_a_words [0:7];
    reg  [15:0] bank_b_words [0:7];
    reg  [23:0] captured_dac_word;
    integer     dac_bit_idx;

    /* Host/ECP5 drives shared TDM bus strictly during dac_valid */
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

    /* 25.000 MHz clock (40 ns period) */
    initial begin
        clk = 1'b0;
        forever #20.0 clk = ~clk;
    end

    always @(posedge clk) begin
        if (!dac_sync_n && !dac_sclk && dac_bit_idx >= 0) begin
            captured_dac_word[dac_bit_idx] = dac_sdi;
            dac_bit_idx = dac_bit_idx - 1;
        end
    end

    task run_adc_bank_a_and_tristate_test;
        integer k;
        integer rd_idx;
        begin
            for (k = 0; k < 8; k = k + 1) begin
                bank_a_words[k] = 16'hA000 + k[15:0];
            end
            if (tdm_oe !== 1'b0 || tdm_bus !== 16'hZZZZ) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            trig_ch     <= 4'd3;
            trig_strobe <= 1'b1;
            @(posedge clk);
            trig_strobe <= 1'b0;
            cycle_cnt = 0;
            while (adc_convst_a_n !== 1'b0 && cycle_cnt < 10) begin
                @(posedge clk);
                cycle_cnt = cycle_cnt + 1;
            end
            if (adc_convst_a_n !== 1'b0 || adc_convst_b_n !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            @(posedge clk);
            adc_busy_a <= 1'b1;
            repeat (6) @(posedge clk);
            adc_busy_a <= 1'b0;
            rd_idx = 0;
            while (rd_idx < 8) begin
                @(negedge adc_rd_n);
                adc_sd_db <= bank_a_words[rd_idx];
                @(posedge adc_rd_n);
                rd_idx = rd_idx + 1;
            end
            @(posedge adc_valid);
            #1;
            if (adc_ch !== 4'd3 || tdm_oe !== 1'b1 || tdm_bus !== 16'hA003) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (adc_valid !== 1'b1 || tdm_oe !== 1'b1 || tdm_bus !== 16'hA003) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            #1;
            if (adc_valid !== 1'b0 || tdm_oe !== 1'b0 || tdm_bus !== 16'hZZZZ) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    task run_adc_bank_b_and_timeout_test;
        integer k;
        integer rd_idx;
        begin
            for (k = 0; k < 8; k = k + 1) begin
                bank_b_words[k] = 16'hB500 + k[15:0];
            end
            @(posedge clk);
            trig_ch     <= 4'd13;
            trig_strobe <= 1'b1;
            @(posedge clk);
            trig_strobe <= 1'b0;
            @(posedge clk);
            @(posedge clk);
            adc_busy_b <= 1'b1;
            repeat (5) @(posedge clk);
            adc_busy_b <= 1'b0;
            rd_idx = 0;
            while (rd_idx < 8) begin
                @(negedge adc_rd_n);
                adc_sd_db <= bank_b_words[rd_idx];
                @(posedge adc_rd_n);
                rd_idx = rd_idx + 1;
            end
            @(posedge adc_valid);
            #1;
            if (adc_ch !== 4'd13 || tdm_bus !== 16'hB505) begin
                err_cnt = err_cnt + 1;
            end
            repeat (5) @(posedge clk);
            @(posedge clk);
            trig_ch     <= 4'd1;
            trig_strobe <= 1'b1;
            @(posedge clk);
            trig_strobe <= 1'b0;
            @(posedge clk);
            @(posedge clk);
            adc_busy_a <= 1'b1;
            repeat (130) @(posedge clk);
            if (adc_fault_o !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            adc_busy_a <= 1'b0;
        end
    endtask

    task run_dac_spi_and_overrun_test;
        begin
            captured_dac_word = 24'd0;
            dac_bit_idx       = 23;
            dac_busy_n        <= 1'b1;
            @(posedge clk);
            tdm_ch       <= 4'd9;
            host_dac_drv <= 16'h1234;
            dac_valid    <= 1'b1;
            #1;
            if (tdm_oe !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            dac_valid <= 1'b0;

            /* Inject two rapid writes during DAC_SHIFT to verify dac_overrun_o */
            repeat (3) @(posedge clk);
            tdm_ch       <= 4'd2;
            host_dac_drv <= 16'h55AA;
            dac_valid    <= 1'b1;
            @(posedge clk);
            tdm_ch       <= 4'd4;
            host_dac_drv <= 16'h66BB;
            @(posedge clk);
            dac_valid <= 1'b0;

            @(posedge dac_sync_n);
            if (captured_dac_word !== 24'hD11234 || dac_overrun_o !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            dac_busy_n <= 1'b0;
            repeat (4) @(posedge clk);
            if (dac_ldac_n !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            dac_busy_n <= 1'b1;
            @(negedge dac_ldac_n);
            repeat (3) @(posedge clk);
            if (dac_ldac_n !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    task run_bypass_and_interlock_test;
        begin
            /* Verify native_bypass forces high-Z and aborts ADC conversion */
            @(posedge clk);
            trig_ch     <= 4'd2;
            trig_strobe <= 1'b1;
            @(posedge clk);
            trig_strobe   <= 1'b0;
            native_bypass <= 1'b1;
            repeat (3) @(posedge clk);
            #1;
            if (tdm_oe !== 1'b0 || tdm_bus !== 16'hZZZZ || adc_convst_a_n !== 1'b1) begin
                err_cnt = err_cnt + 1;
            end
            native_bypass <= 1'b0;
            repeat (2) @(posedge clk);

            /* Verify contention interlock: dac_valid preempts adc_valid and flags conflict */
            trig_ch     <= 4'd0;
            trig_strobe <= 1'b1;
            @(posedge clk);
            trig_strobe <= 1'b0;
            @(posedge clk);
            @(posedge clk);
            adc_busy_a <= 1'b1;
            repeat (4) @(posedge clk);
            adc_busy_a <= 1'b0;
            @(posedge adc_valid);
            host_dac_drv <= 16'h7788;
            dac_valid    <= 1'b1;
            #1;
            if (tdm_oe !== 1'b0 || tdm_bus !== 16'h7788) begin
                err_cnt = err_cnt + 1;
            end
            @(posedge clk);
            dac_valid <= 1'b0;
            #1;
            if (bus_contention_o !== 1'b1 || adc_valid !== 1'b0 || tdm_oe !== 1'b0) begin
                err_cnt = err_cnt + 1;
            end
        end
    endtask

    initial begin
        err_cnt           = 0;
        rst_n             = 1'b0;
        pwr_ok            = 1'b0;
        native_bypass     = 1'b0;
        host_dac_drv      = 16'd0;
        tdm_ch            = 4'd0;
        dac_valid         = 1'b0;
        trig_ch           = 4'd0;
        trig_strobe       = 1'b0;
        adc_sd_db         = 16'd0;
        adc_busy_a        = 1'b0;
        adc_busy_b        = 1'b0;
        dac_busy_n        = 1'b1;
        dac_bit_idx       = 23;
        captured_dac_word = 24'd0;

        repeat (4) @(posedge clk);
        if (adc_convst_a_n !== 1'b1 || adc_convst_b_n !== 1'b1 ||
            dac_sync_n !== 1'b1 || dac_ldac_n !== 1'b1 || tdm_oe !== 1'b0) begin
            err_cnt = err_cnt + 1;
        end
        rst_n = 1'b1;
        repeat (2) @(posedge clk);
        pwr_ok = 1'b1;
        repeat (2) @(posedge clk);

        run_adc_bank_a_and_tristate_test;
        repeat (5) @(posedge clk);
        run_adc_bank_b_and_timeout_test;
        repeat (5) @(posedge clk);
        run_dac_spi_and_overrun_test;
        repeat (5) @(posedge clk);
        run_bypass_and_interlock_test;
        repeat (5) @(posedge clk);

        if (err_cnt == 0) begin
            $display("PASS tb_u9_bridge");
        end else begin
            $display("FAIL tb_u9_bridge errors=%0d", err_cnt);
        end
        $finish;
    end
endmodule