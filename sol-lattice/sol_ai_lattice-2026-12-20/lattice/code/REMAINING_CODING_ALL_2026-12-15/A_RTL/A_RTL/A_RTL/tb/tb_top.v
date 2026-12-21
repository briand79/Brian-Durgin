`timescale 1ns/1ps

module tb_top;
    integer checks, errors, i;
    reg clk;
    initial begin clk=0; forever #20 clk=~clk; end

    reg [15:0] host_drv;
    reg dac_valid;
    wire [15:0] tdm_bus;
    assign tdm_bus = dac_valid ? host_drv : 16'hZZZZ;

    reg [3:0] tdm_ch, trig_ch;
    reg trig_strobe, tok_sclk, tok_mosi, tok_cs_n;
    reg glitch_volt, glitch_clk, glitch_temp, mesh_ok, pwr_ok;
    reg native_bypass, rst_n_async, all_stop, zeroize_req;
    reg [8:0] act_in, law_viol_in;
    reg [3:0] action_law_in;
    reg sig_ok, congress_auth, critical_in, read_only_in, loopback_req_in;
    reg [10:0] votes, votes_n;
    reg votes_par;
    reg [15:0] adc_sd_db;
    reg adc_busy_a, adc_busy_b, dac_busy_n;
    wire adc_valid, tdm_oe, bus_contention_o, tok_miso;
    wire adc_fault_o, dac_overrun_o, alert_irq;
    wire [3:0] adc_ch;
    wire adc_convst_a_n, adc_convst_b_n, adc_cs_a_n, adc_cs_b_n;
    wire adc_rd_n, adc_reset;
    wire dac_sdi, dac_sclk, dac_sync_n, dac_ldac_n, dac_clr_n, dac_reset_n;
    wire route_allow_o, loopback_allow_o, quorum_ok_o, tamper_o;
    wire zeroize_active_o, zeroized_o, tok_frame_error_o;
    wire [3:0] deny_reason_o, top_viol_law_o;
    wire [2:0] band_o;
    wire [7:0] sec_state_o;

    sol_lattice_255_top dut (
        .clk_25mhz(clk), .tdm_bus(tdm_bus), .tdm_ch(tdm_ch),
        .dac_valid(dac_valid), .adc_valid(adc_valid), .tdm_oe(tdm_oe),
        .bus_contention_o(bus_contention_o), .tok_sclk(tok_sclk),
        .tok_mosi(tok_mosi), .tok_miso(tok_miso), .tok_cs_n(tok_cs_n),
        .glitch_volt(glitch_volt), .glitch_clk(glitch_clk),
        .glitch_temp(glitch_temp), .mesh_ok(mesh_ok), .pwr_ok(pwr_ok),
        .native_bypass(native_bypass), .trig_strobe(trig_strobe),
        .adc_fault_o(adc_fault_o), .dac_overrun_o(dac_overrun_o),
        .alert_irq(alert_irq), .adc_sd_db(adc_sd_db),
        .adc_busy_a(adc_busy_a), .adc_busy_b(adc_busy_b),
        .adc_ch(adc_ch), .adc_convst_a_n(adc_convst_a_n),
        .adc_convst_b_n(adc_convst_b_n), .adc_cs_a_n(adc_cs_a_n),
        .adc_cs_b_n(adc_cs_b_n), .adc_rd_n(adc_rd_n),
        .adc_reset(adc_reset), .dac_busy_n(dac_busy_n),
        .dac_sdi(dac_sdi), .dac_sclk(dac_sclk), .dac_sync_n(dac_sync_n),
        .dac_ldac_n(dac_ldac_n), .dac_clr_n(dac_clr_n),
        .dac_reset_n(dac_reset_n), .rst_n_async(rst_n_async),
        .all_stop(all_stop), .zeroize_req(zeroize_req),
        .act_in(act_in), .law_viol_in(law_viol_in),
        .action_law_in(action_law_in), .sig_ok(sig_ok),
        .congress_auth(congress_auth), .critical_in(critical_in),
        .read_only_in(read_only_in), .loopback_req_in(loopback_req_in),
        .votes(votes), .votes_n(votes_n), .votes_par(votes_par),
        .trig_ch(trig_ch), .route_allow_o(route_allow_o),
        .loopback_allow_o(loopback_allow_o),
        .deny_reason_o(deny_reason_o), .top_viol_law_o(top_viol_law_o),
        .band_o(band_o), .quorum_ok_o(quorum_ok_o), .tamper_o(tamper_o),
        .zeroize_active_o(zeroize_active_o), .zeroized_o(zeroized_o),
        .sec_state_o(sec_state_o), .tok_frame_error_o(tok_frame_error_o));

    task check1(input cond, input [255:0] what);
        begin
            checks=checks+1;
            if (!cond) begin
                errors=errors+1;
                $display("FAIL %0s (t=%0t)", what, $time);
            end
        end
    endtask

    task token_frame(input [31:0] mosi_word, output [31:0] miso_word);
        integer b;
        begin
            miso_word=32'd0;
            @(negedge clk); tok_cs_n=0;
            #200;
            for (b=31;b>=0;b=b-1) begin
                tok_mosi=mosi_word[b];
                #200; tok_sclk=1;
                #100; miso_word[b]=tok_miso;
                #100; tok_sclk=0;
            end
            #200; tok_cs_n=1; tok_mosi=0;
            repeat (6) @(posedge clk);
        end
    endtask

    reg [31:0] miso;
    integer rd_idx;
    initial begin
        checks=0; errors=0;
        host_drv=0; dac_valid=0; tdm_ch=0; trig_ch=0; trig_strobe=0;
        tok_sclk=0; tok_mosi=0; tok_cs_n=1;
        glitch_volt=0; glitch_clk=0; glitch_temp=0;
        mesh_ok=1; pwr_ok=1; native_bypass=0;
        rst_n_async=0; all_stop=0; zeroize_req=0;
        act_in=9'd0; law_viol_in=0; action_law_in=4'd2;
        sig_ok=1; congress_auth=0; critical_in=0;
        read_only_in=0; loopback_req_in=0;
        votes=11'd0; votes_n=11'h7FF; votes_par=0;
        adc_sd_db=0; adc_busy_a=0; adc_busy_b=0; dac_busy_n=1;

        repeat (5) @(posedge clk); rst_n_async=1;
        repeat (10) @(posedge clk); #1;

        check1(route_allow_o===1'b0 && deny_reason_o===4'd2, "Act0 Sol denied");
        check1(tdm_oe===1'b0, "bridge off while denied");

        act_in=9'd10; #1;
        check1(route_allow_o===1'b1 && band_o===3'd0, "Act10 allowed Command");

        law_viol_in=9'b000000010; #1;
        check1(route_allow_o===1'b0 && deny_reason_o===4'd5 &&
               top_viol_law_o===4'd1, "Law1 violation denies");
        law_viol_in=0; #1;
        check1(route_allow_o===1'b1, "allow restored");

        act_in=9'd255; all_stop=1;
        repeat (6) @(posedge clk); #1;
        check1(route_allow_o===1'b0 && deny_reason_o===4'd1, "ALL_STOP denies 255");
        all_stop=0; act_in=9'd10;
        repeat (6) @(posedge clk); #1;
        check1(route_allow_o===1'b1, "allow after ALL_STOP clears");

        trig_ch=4'd3;
        @(negedge clk); trig_strobe=1;
        @(negedge clk); trig_strobe=0;
        wait (adc_convst_a_n===1'b0);
        check1(adc_convst_b_n===1'b1, "CONVST A only");
        repeat (2) @(posedge clk); adc_busy_a=1;
        repeat (6) @(posedge clk); adc_busy_a=0;
        rd_idx=0;
        while (rd_idx<8) begin
            @(negedge adc_rd_n);
            adc_sd_db=16'hC000+rd_idx[15:0];
            @(posedge adc_rd_n);
            rd_idx=rd_idx+1;
        end
        wait (adc_valid===1'b1); #1;
        check1(adc_ch===4'd3 && tdm_oe===1'b1 && tdm_bus===16'hC003,
               "ADC word on TDM bus");
        repeat (6) @(posedge clk);

        tdm_ch=4'd9; host_drv=16'h1234;
        @(negedge clk); dac_valid=1;
        @(negedge clk); dac_valid=0;
        wait (dac_sync_n===1'b0);
        check1(1'b1, "DAC SYNC asserted");
        wait (dac_sync_n===1'b1);
        wait (dac_ldac_n===1'b0);
        check1(1'b1, "DAC LDAC pulsed");
        repeat (6) @(posedge clk);

        token_frame({8'h01, 9'd256, 4'd0, 1'b0, 1'b0, 1'b1, 8'd0}, miso);
        #1;
        check1(loopback_allow_o===1'b1 && route_allow_o===1'b0,
               "token loopback only, not routed");

        token_frame({8'h01, 9'd10, 4'd2, 1'b0, 1'b0, 1'b0, 8'd0}, miso);
        check1(miso[31:24]===8'hA5 && miso[22]===1'b1,
               "MISO status magic+loopback");
        #1;
        check1(route_allow_o===1'b1 && band_o===3'd0, "token Act10 allowed");

        token_frame({8'h01, 9'd0, 4'd2, 1'b0, 1'b0, 1'b0, 8'd0}, miso);
        #1;
        check1(route_allow_o===1'b0 && deny_reason_o===4'd2, "token Sol denied");

        @(negedge clk); tok_cs_n=0; #200;
        for (i=0;i<8;i=i+1) begin
            tok_mosi=1; #200; tok_sclk=1; #200; tok_sclk=0;
        end
        #200; tok_cs_n=1;
        begin : wait_err
            integer w;
            reg seen;
            seen=0;
            for (w=0;w<20;w=w+1) begin
                @(posedge clk); #1;
                if (tok_frame_error_o) seen=1;
            end
            check1(seen===1'b1, "short frame flagged");
        end
        check1(route_allow_o===1'b0, "short frame changed nothing");

        token_frame({8'h01, 9'd10, 4'd2, 1'b0, 1'b0, 1'b0, 8'd0}, miso);
        repeat (4) @(posedge clk);
        glitch_volt=1;
        repeat (8) @(posedge clk); #1;
        check1(alert_irq===1'b1 && tdm_oe===1'b0, "glitch alert, bridge off");
        wait (zeroized_o===1'b1);
        check1(tamper_o===1'b1, "glitch tamper latched, zeroized");
        glitch_volt=0;
        repeat (10) @(posedge clk);

        if (errors==0) $display("PASS tb_top checks=%0d errors=0", checks);
        else $display("FAIL tb_top checks=%0d errors=%0d", checks, errors);
        $finish;
    end

    initial begin
        #500000;
        $display("FAIL tb_top timeout checks=%0d errors=%0d", checks, errors+1);
        $finish;
    end
endmodule
