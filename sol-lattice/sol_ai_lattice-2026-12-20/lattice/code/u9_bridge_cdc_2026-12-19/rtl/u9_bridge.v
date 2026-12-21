`timescale 1ns/1ps
module u9_bridge #(
    parameter integer CLK_HZ              = 25000000,
    parameter integer CONVST_PULSE_CLKS   = 2,
    parameter integer CONVST_TO_BUSY_CLKS = 3,
    parameter integer BUSY_TIMEOUT_CLKS   = 120,
    parameter integer RD_LOW_CLKS         = 2,
    parameter integer RD_HIGH_CLKS        = 2,
    parameter integer STROBE_HOLD_CLKS    = 2,
    parameter integer SPI_HALF_DIV        = 1,
    parameter integer SYNC_GAP_CLKS       = 2,
    parameter integer LDAC_LOW_CLKS       = 2
) (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        pwr_ok,
    input  wire        native_bypass,
    inout  wire [15:0] tdm_bus,
    input  wire [3:0]  tdm_ch,
    input  wire        dac_valid,
    output reg         adc_valid,
    output wire        tdm_oe,
    output reg         bus_contention_o,
    input  wire [3:0]  trig_ch,
    input  wire        trig_strobe,
    output reg  [3:0]  adc_ch,
    input  wire [15:0] adc_sd_db,
    input  wire        adc_busy_a,
    input  wire        adc_busy_b,
    output reg         adc_convst_a_n,
    output reg         adc_convst_b_n,
    output reg         adc_cs_a_n,
    output reg         adc_cs_b_n,
    output reg         adc_rd_n,
    output reg         adc_reset,
    input  wire        dac_busy_n,
    output reg         dac_sdi,
    output reg         dac_sclk,
    output reg         dac_sync_n,
    output reg         dac_ldac_n,
    output reg         dac_clr_n,
    output reg         dac_reset_n,
    output reg         adc_fault_o,
    output reg         dac_overrun_o
);

    reg pwr_ok_meta;
    reg pwr_ok_s;
    reg adc_busy_a_meta;
    reg adc_busy_a_s;
    reg adc_busy_b_meta;
    reg adc_busy_b_s;
    reg dac_busy_n_meta;
    reg dac_busy_n_s;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            pwr_ok_meta     <= 1'b0;
            pwr_ok_s        <= 1'b0;
            adc_busy_a_meta <= 1'b0;
            adc_busy_a_s    <= 1'b0;
            adc_busy_b_meta <= 1'b0;
            adc_busy_b_s    <= 1'b0;
            dac_busy_n_meta <= 1'b1;
            dac_busy_n_s    <= 1'b1;
        end else begin
            pwr_ok_meta     <= pwr_ok;
            pwr_ok_s        <= pwr_ok_meta;
            adc_busy_a_meta <= adc_busy_a;
            adc_busy_a_s    <= adc_busy_a_meta;
            adc_busy_b_meta <= adc_busy_b;
            adc_busy_b_s    <= adc_busy_b_meta;
            dac_busy_n_meta <= dac_busy_n;
            dac_busy_n_s    <= dac_busy_n_meta;
        end
    end

    reg [15:0] adc_bus_reg;
    wire       interlock_conflict = adc_valid && dac_valid;

    assign tdm_oe  = pwr_ok_s && !native_bypass && adc_valid && !dac_valid;
    assign tdm_bus = tdm_oe ? adc_bus_reg : 16'hZZZZ;

    localparam [2:0] ADC_IDLE      = 3'd0,
                     ADC_CONV_LOW  = 3'd1,
                     ADC_BUSY_RISE = 3'd2,
                     ADC_BUSY_WAIT = 3'd3,
                     ADC_RD_LOW    = 3'd4,
                     ADC_RD_HIGH   = 3'd5,
                     ADC_HOLD      = 3'd6;

    reg [2:0]  adc_state;
    reg [8:0]  adc_cnt;
    reg [3:0]  adc_word_idx;
    reg [3:0]  req_ch;
    reg        req_bank_b;
    reg [15:0] captured_word;

    wire       sel_busy   = req_bank_b ? adc_busy_b_s : adc_busy_a_s;
    wire [8:0] busy_rise_limit = CONVST_TO_BUSY_CLKS[8:0] + 9'd2;
    wire [8:0] busy_wait_limit = BUSY_TIMEOUT_CLKS[8:0] + 9'd2;
    wire [2:0] target_idx = req_ch[2:0];

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            adc_state        <= ADC_IDLE;
            adc_cnt          <= 9'd0;
            adc_word_idx     <= 4'd0;
            req_ch           <= 4'd0;
            req_bank_b       <= 1'b0;
            captured_word    <= 16'd0;
            adc_bus_reg      <= 16'd0;
            adc_ch           <= 4'd0;
            adc_valid        <= 1'b0;
            adc_convst_a_n   <= 1'b1;
            adc_convst_b_n   <= 1'b1;
            adc_cs_a_n       <= 1'b1;
            adc_cs_b_n       <= 1'b1;
            adc_rd_n         <= 1'b1;
            adc_reset        <= 1'b1;
            adc_fault_o      <= 1'b0;
            bus_contention_o <= 1'b0;
        end else if (!pwr_ok_s || native_bypass) begin
            adc_state      <= ADC_IDLE;
            adc_cnt        <= 9'd0;
            adc_word_idx   <= 4'd0;
            adc_valid      <= 1'b0;
            adc_convst_a_n <= 1'b1;
            adc_convst_b_n <= 1'b1;
            adc_cs_a_n     <= 1'b1;
            adc_cs_b_n     <= 1'b1;
            adc_rd_n       <= 1'b1;
            adc_reset      <= !pwr_ok_s;
        end else begin
            adc_reset <= 1'b0;
            if (interlock_conflict) begin
                bus_contention_o <= 1'b1;
            end
            case (adc_state)
                ADC_IDLE: begin
                    adc_valid      <= 1'b0;
                    adc_convst_a_n <= 1'b1;
                    adc_convst_b_n <= 1'b1;
                    adc_cs_a_n     <= 1'b1;
                    adc_cs_b_n     <= 1'b1;
                    adc_rd_n       <= 1'b1;
                    if (trig_strobe && !dac_valid) begin
                        req_ch         <= trig_ch;
                        req_bank_b     <= trig_ch[3];
                        adc_convst_a_n <= trig_ch[3];
                        adc_convst_b_n <= ~trig_ch[3];
                        adc_cnt        <= 9'd1;
                        adc_state      <= ADC_CONV_LOW;
                    end
                end
                ADC_CONV_LOW: begin
                    if (adc_cnt >= CONVST_PULSE_CLKS[8:0]) begin
                        adc_convst_a_n <= 1'b1;
                        adc_convst_b_n <= 1'b1;
                        adc_cnt        <= 9'd1;
                        adc_state      <= ADC_BUSY_RISE;
                    end else begin
                        adc_cnt <= adc_cnt + 9'd1;
                    end
                end
                ADC_BUSY_RISE: begin
                    if (sel_busy) begin
                        adc_cnt   <= 9'd1;
                        adc_state <= ADC_BUSY_WAIT;
                    end else if (adc_cnt >= busy_rise_limit) begin
                        adc_fault_o <= 1'b1;
                        adc_state   <= ADC_IDLE;
                    end else begin
                        adc_cnt <= adc_cnt + 9'd1;
                    end
                end
                ADC_BUSY_WAIT: begin
                    if (!sel_busy) begin
                        adc_cs_a_n   <= req_bank_b;
                        adc_cs_b_n   <= ~req_bank_b;
                        adc_rd_n     <= 1'b0;
                        adc_word_idx <= 4'd0;
                        adc_cnt      <= 9'd1;
                        adc_state    <= ADC_RD_LOW;
                    end else if (adc_cnt >= busy_wait_limit) begin
                        adc_fault_o <= 1'b1;
                        adc_state   <= ADC_IDLE;
                    end else begin
                        adc_cnt <= adc_cnt + 9'd1;
                    end
                end
                ADC_RD_LOW: begin
                    if (adc_cnt >= RD_LOW_CLKS[8:0]) begin
                        if (adc_word_idx[2:0] == target_idx) begin
                            captured_word <= adc_sd_db;
                        end
                        adc_rd_n  <= 1'b1;
                        adc_cnt   <= 9'd1;
                        adc_state <= ADC_RD_HIGH;
                    end else begin
                        adc_cnt <= adc_cnt + 9'd1;
                    end
                end
                ADC_RD_HIGH: begin
                    if (adc_cnt >= RD_HIGH_CLKS[8:0]) begin
                        if (adc_word_idx == 4'd7) begin
                            adc_cs_a_n  <= 1'b1;
                            adc_cs_b_n  <= 1'b1;
                            adc_bus_reg <= captured_word;
                            adc_ch      <= req_ch;
                            adc_valid   <= !dac_valid;
                            adc_cnt     <= 9'd1;
                            adc_state   <= ADC_HOLD;
                        end else begin
                            adc_word_idx <= adc_word_idx + 4'd1;
                            adc_rd_n     <= 1'b0;
                            adc_cnt      <= 9'd1;
                            adc_state    <= ADC_RD_LOW;
                        end
                    end else begin
                        adc_cnt <= adc_cnt + 9'd1;
                    end
                end
                ADC_HOLD: begin
                    if (dac_valid) begin
                        adc_valid <= 1'b0;
                        adc_state <= ADC_IDLE;
                    end else if (adc_cnt >= STROBE_HOLD_CLKS[8:0]) begin
                        adc_valid <= 1'b0;
                        adc_state <= ADC_IDLE;
                    end else begin
                        adc_cnt <= adc_cnt + 9'd1;
                    end
                end
                default: adc_state <= ADC_IDLE;
            endcase
        end
    end

    localparam [2:0] DAC_IDLE      = 3'd0,
                     DAC_SHIFT     = 3'd1,
                     DAC_SYNC_GAP  = 3'd2,
                     DAC_BUSY_WAIT = 3'd3,
                     DAC_LDAC_LOW  = 3'd4;

    reg [2:0]  dac_state;
    reg        pend_valid;
    reg [3:0]  pend_ch;
    reg [15:0] pend_data;
    reg [23:0] shift_reg;
    reg [4:0]  bit_cnt;
    reg [7:0]  spi_cnt;

    wire [5:0] ad5360_addr = 6'd8 + {2'b00, pend_ch};

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            dac_state     <= DAC_IDLE;
            pend_valid    <= 1'b0;
            pend_ch       <= 4'd0;
            pend_data     <= 16'd0;
            shift_reg     <= 24'd0;
            bit_cnt       <= 5'd0;
            spi_cnt       <= 8'd0;
            dac_sdi       <= 1'b0;
            dac_sclk      <= 1'b0;
            dac_sync_n    <= 1'b1;
            dac_ldac_n    <= 1'b1;
            dac_clr_n     <= 1'b0;
            dac_reset_n   <= 1'b0;
            dac_overrun_o <= 1'b0;
        end else if (!pwr_ok_s || native_bypass) begin
            dac_state   <= DAC_IDLE;
            pend_valid  <= 1'b0;
            dac_sdi     <= 1'b0;
            dac_sclk    <= 1'b0;
            dac_sync_n  <= 1'b1;
            dac_ldac_n  <= 1'b1;
            dac_clr_n   <= pwr_ok_s;
            dac_reset_n <= pwr_ok_s;
        end else begin
            dac_clr_n   <= 1'b1;
            dac_reset_n <= 1'b1;
            if (dac_valid && !tdm_oe) begin
                if (pend_valid && dac_state != DAC_IDLE) begin
                    dac_overrun_o <= 1'b1;
                end
                pend_valid <= 1'b1;
                pend_ch    <= tdm_ch;
                pend_data  <= tdm_bus;
            end
            case (dac_state)
                DAC_IDLE: begin
                    dac_sclk   <= 1'b0;
                    dac_sync_n <= 1'b1;
                    dac_ldac_n <= 1'b1;
                    if (pend_valid) begin
                        shift_reg  <= {2'b11, ad5360_addr, pend_data};
                        dac_sdi    <= 1'b1;
                        dac_sync_n <= 1'b0;
                        dac_sclk   <= 1'b1;
                        bit_cnt    <= 5'd23;
                        spi_cnt    <= 8'd1;
                        pend_valid <= (dac_valid && !tdm_oe);
                        dac_state  <= DAC_SHIFT;
                    end
                end
                DAC_SHIFT: begin
                    if (spi_cnt >= SPI_HALF_DIV[7:0]) begin
                        spi_cnt <= 8'd1;
                        if (dac_sclk) begin
                            dac_sclk <= 1'b0;
                        end else begin
                            if (bit_cnt == 5'd0) begin
                                dac_sync_n <= 1'b1;
                                dac_sdi    <= 1'b0;
                                dac_state  <= DAC_SYNC_GAP;
                            end else begin
                                shift_reg <= {shift_reg[22:0], 1'b0};
                                dac_sdi   <= shift_reg[22];
                                bit_cnt   <= bit_cnt - 5'd1;
                                dac_sclk  <= 1'b1;
                            end
                        end
                    end else begin
                        spi_cnt <= spi_cnt + 8'd1;
                    end
                end
                DAC_SYNC_GAP: begin
                    if (spi_cnt >= SYNC_GAP_CLKS[7:0]) begin
                        spi_cnt   <= 8'd1;
                        dac_state <= DAC_BUSY_WAIT;
                    end else begin
                        spi_cnt <= spi_cnt + 8'd1;
                    end
                end
                DAC_BUSY_WAIT: begin
                    if (dac_busy_n_s) begin
                        dac_ldac_n <= 1'b0;
                        spi_cnt    <= 8'd1;
                        dac_state  <= DAC_LDAC_LOW;
                    end
                end
                DAC_LDAC_LOW: begin
                    if (spi_cnt >= LDAC_LOW_CLKS[7:0]) begin
                        dac_ldac_n <= 1'b1;
                        spi_cnt    <= 8'd1;
                        dac_state  <= DAC_IDLE;
                    end else begin
                        spi_cnt <= spi_cnt + 8'd1;
                    end
                end
                default: dac_state <= DAC_IDLE;
            endcase
        end
    end
endmodule
