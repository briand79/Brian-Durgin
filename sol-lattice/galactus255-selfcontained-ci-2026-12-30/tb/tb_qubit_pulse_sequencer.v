// Self-checking testbench: qubit_pulse_sequencer (16 ch, opcodes, cycle-accurate timing,
// ADC timestamped capture, unknown-opcode / undeclared refusal, abort, zeroize readback).
`timescale 1ns/1ps
module tb_qubit_pulse_sequencer;
`include "check.vh"
    reg clk=0, rst=1; always #5 clk=~clk;
    reg imem_we=0, wave_we=0, start=0, abort_req=0, zeroize=0, ro_pop=0;
    reg [7:0] imem_addr=0, wave_addr=0, start_pc=0; reg [31:0] imem_wdata=0; reg [3:0] wave_ch=0;
    reg [15:0] wave_wdata=0, ch_mask=16'hFFFF, adc_valid=0; reg [255:0] adc_data=0;
    wire [31:0] imem_rdata, cyc, ro_ts; wire [15:0] wave_rdata, dac_valid, adc_trig, ro_sample, ro_drops;
    wire [255:0] dac_data; wire busy, done, fault, unk, undecl, zbusy, zdone, ro_empty; wire [3:0] fcode, ro_ch;
    wire [7:0] fpc, pc; wire [6:0] ro_count;
    qubit_pulse_sequencer dut(.clk(clk),.rst(rst),.imem_we(imem_we),.imem_addr(imem_addr),.imem_wdata(imem_wdata),
        .imem_rdata(imem_rdata),.wave_we(wave_we),.wave_ch(wave_ch),.wave_addr(wave_addr),.wave_wdata(wave_wdata),
        .wave_rdata(wave_rdata),.start(start),.start_pc(start_pc),.ch_mask(ch_mask),.abort_req(abort_req),
        .zeroize(zeroize),.busy(busy),.done(done),.fault(fault),.fault_code(fcode),.fault_pc(fpc),
        .alert_unknown_opcode(unk),.alert_undeclared(undecl),.zeroize_busy(zbusy),.zeroize_done(zdone),
        .cycle_count(cyc),.pc(pc),.dac_data(dac_data),.dac_valid(dac_valid),.adc_trig(adc_trig),
        .adc_data(adc_data),.adc_valid(adc_valid),.ro_pop(ro_pop),.ro_empty(ro_empty),.ro_count(ro_count),
        .ro_ts(ro_ts),.ro_ch(ro_ch),.ro_sample(ro_sample),.ro_drops(ro_drops));
    function [31:0] PLAY(input [3:0] ch, input [7:0] a, input [8:0] n); PLAY = {4'h1, ch, a, n[7:0]-8'd1, 8'h00}; endfunction
    function [31:0] WAITI(input [23:0] n); WAITI = {4'h2, 4'h0, n}; endfunction
    function [31:0] SYNC(input [15:0] m); SYNC = {4'h3, 12'h0, m}; endfunction
    function [31:0] MEAS(input [3:0] ch, input [15:0] w); MEAS = {4'h4, ch, 8'h00, w}; endfunction
    function [31:0] LOOP(input [7:0] n, input [7:0] t); LOOP = {4'h5, 4'h0, n, 8'h00, t}; endfunction
    localparam [31:0] HALT = 32'hF000_0000;
    task wimem(input [7:0] a, input [31:0] d); begin @(negedge clk); imem_we=1; imem_addr=a; imem_wdata=d; @(negedge clk); imem_we=0; end endtask
    task wwave(input [3:0] ch, input [7:0] a, input [15:0] d); begin @(negedge clk); wave_we=1; wave_ch=ch; wave_addr=a; wave_wdata=d; @(negedge clk); wave_we=0; end endtask
    // trace capture
    integer first_valid [0:15]; integer nsamp [0:15]; reg [31:0] trace_sum; integer done_cyc, trig_cyc, sample_err;
    reg [15:0] expect_next [0:15];
    integer c;
    task clear_trace; begin for (c=0;c<16;c=c+1) begin first_valid[c]=-1; nsamp[c]=0; end trace_sum=0; done_cyc=-1; trig_cyc=-1; sample_err=0; end endtask
    always @(negedge clk) begin
        for (c=0;c<16;c=c+1) if (dac_valid[c]) begin
            if (first_valid[c] < 0) first_valid[c] = cyc;
            nsamp[c] = nsamp[c] + 1;
            trace_sum = {trace_sum[30:0], trace_sum[31]} ^ dac_data[c*16 +: 16] ^ (cyc << 4) ^ c;
        end else if (dac_data[c*16 +: 16] != 16'd0) sample_err = sample_err + 1;   // idle channels must output 0
        if (done) done_cyc = cyc;
        if (adc_trig[3] && trig_cyc < 0) trig_cyc = cyc;
    end
    // ADC model: channel 3 produces a sample every 3rd cycle; TB logs which would be captured
    integer adc_log_ts [0:63]; integer nadc = 0; reg adc_on = 0;
    always @(negedge clk) begin
        adc_valid = 16'd0;
        if (adc_on && (cyc % 3 == 0)) begin
            adc_valid[3] = 1'b1; adc_data[3*16 +: 16] = 16'hA000 + cyc[11:0];
            if (dut.m_act[3]) begin adc_log_ts[nadc] = cyc; nadc = nadc + 1; end
        end
    end
    integer i, ok, run1_sum, run1_done, n0;
    integer unk_pulses = 0, und_pulses = 0;
    always @(posedge clk) begin #1; if (unk) unk_pulses = unk_pulses + 1; if (undecl) und_pulses = und_pulses + 1; end
    task run(input [7:0] pc0, input [15:0] m);
    begin
        @(negedge clk); start=1; start_pc=pc0; ch_mask=m; @(negedge clk); start=0;
        while (busy) @(negedge clk);
        repeat(4) @(negedge clk);
    end
    endtask
    initial begin
        clear_trace;
        repeat(3) @(negedge clk); rst=0;
        for (i=0;i<8;i=i+1) wwave(0, i, 16'h1000+i);
        for (i=0;i<8;i=i+1) wwave(5, i, 16'h5000+i);
        for (i=0;i<4;i=i+1) wwave(15, 8'd200+i, 16'hF000+i);
        for (i=0;i<2;i=i+1) wwave(1, i, 16'h1100+i);
        // program A at pc 0
        wimem(0, PLAY(0, 0, 8));
        wimem(1, PLAY(5, 4, 4));
        wimem(2, WAITI(10));
        wimem(3, MEAS(3, 20));
        wimem(4, PLAY(15, 200, 4));
        wimem(5, SYNC(16'hFFFF));
        wimem(6, HALT);
        @(negedge clk) imem_addr=3; @(negedge clk); @(negedge clk);
        check(imem_rdata == MEAS(3,20), "instruction memory write/readback");
        @(negedge clk) wave_ch=5; wave_addr=6; @(negedge clk); @(negedge clk);
        check(wave_rdata == 16'h5006, "waveform RAM write/readback (ch5[6])");
        adc_on=1; clear_trace; run(0, 16'hFFFF);
        check(first_valid[0]==3 && nsamp[0]==8, "PLAY ch0: first DAC sample at cycle 3, 8 samples");
        check(first_valid[5]==5 && nsamp[5]==4, "PLAY ch5: first sample at cycle 5 (2-cycle instruction slot), 4 samples");
        check(trig_cyc==18, "MEASURE after WAIT 10: adc_trig at cycle 18 (exec 17 = 1+2*2+2+10)");
        check(first_valid[15]==21 && nsamp[15]==4, "PLAY ch15 after MEASURE: first sample at cycle 21");
        check(nadc>0 && ro_count==nadc, "ADC samples inside capture window all captured");
        ok=1; for (i=0;i<nadc;i=i+1) begin
            if (ro_empty || ro_ts != adc_log_ts[i] || ro_ch != 3 || ro_sample != (16'hA000 + adc_log_ts[i][11:0])) ok=0;
            @(negedge clk) ro_pop=1; @(negedge clk) ro_pop=0;
        end
        check(ok && ro_empty, "readout FIFO: exact timestamps, channel and sample values");
        check(nadc==7, "capture window of 20 cycles holds exactly 7 samples at 1-in-3 rate");
        check(done_cyc==42 && !fault, "SYNC barrier + HALT drain: done at deterministic cycle 42");
        check(sample_err==0, "idle DAC channels output 0");
        run1_sum = trace_sum; run1_done = done_cyc;
        clear_trace; nadc=0; run(0, 16'hFFFF);
        check(trace_sum==run1_sum && done_cyc==run1_done && first_valid[0]==3, "second run: bit-exact identical DAC trace and timing (deterministic)");
        while (!ro_empty) begin @(negedge clk) ro_pop=1; @(negedge clk) ro_pop=0; end
        adc_on=0;
        // check streamed ch0 sample values
        // LOOP: ch1 2-sample pulse, repeated 3 more times
        wimem(16, PLAY(1, 0, 2)); wimem(17, WAITI(2)); wimem(18, LOOP(3, 16)); wimem(19, HALT);
        clear_trace; run(16, 16'h0002);
        check(nsamp[1]==8 && !fault, "LOOP 3: body executed 4 times (8 samples)");
        // nested loops
        wimem(32, PLAY(1,0,1)); wimem(33, LOOP(1, 32)); wimem(34, LOOP(2, 32)); wimem(35, HALT);
        clear_trace; run(32, 16'h0002);
        check(nsamp[1]==6, "nested LOOP (inner x2, outer x3) = 6 pulses");
        // unknown opcode
        wimem(48, PLAY(0,0,2)); wimem(49, 32'h7000_0000); wimem(50, PLAY(5,0,8)); wimem(51, HALT);
        clear_trace; n0 = unk_pulses; run(48, 16'hFFFF);
        check(fault && fcode==1 && fpc==49 && unk_pulses==n0+1, "unknown opcode 0x7: REFUSED, fault 1 at pc 49, alert raised");
        check(nsamp[5]==0 && done_cyc<0, "nothing after the refused opcode runs; no done");
        wimem(52, 32'h0000_0000);
        n0 = unk_pulses; run(52, 16'hFFFF);
        check(fault && fcode==1 && unk_pulses==n0+1, "blank/zero opcode 0x0: REFUSED");
        wimem(53, 32'hE123_4567);
        n0 = unk_pulses; run(53, 16'hFFFF);
        check(fault && fcode==1 && unk_pulses==n0+1, "opcode 0xE: REFUSED");
        // undeclared channel access
        wimem(56, PLAY(0,0,2)); wimem(57, PLAY(2,0,4)); wimem(58, HALT);
        clear_trace; n0 = und_pulses; run(56, 16'h0001);
        check(fault && fcode==2 && fpc==57 && und_pulses==n0+1 && nsamp[2]==0, "PLAY on undeclared ch2: REFUSED, alert, no output");
        wimem(59, MEAS(9, 10)); wimem(60, HALT);
        n0 = und_pulses; run(59, 16'h0001);
        check(fault && fcode==2 && und_pulses==n0+1, "MEASURE on undeclared ch9: REFUSED");
        // loop stack overflow
        wimem(72, LOOP(1,73)); wimem(73, LOOP(1,74)); wimem(74, LOOP(1,75)); wimem(75, LOOP(1,76)); wimem(76, LOOP(1,77)); wimem(77, HALT);
        run(72, 16'h0);
        check(fault && fcode==3 && fpc==76, "5th nested LOOP: stack overflow refused (fault 3)");
        // writes while busy are ignored
        wimem(80, WAITI(50)); wimem(81, HALT);
        @(negedge clk); start=1; start_pc=80; @(negedge clk); start=0;
        repeat(5) @(negedge clk);
        @(negedge clk); imem_we=1; imem_addr=81; imem_wdata=32'h7777_7777; @(negedge clk); imem_we=0;
        @(negedge clk); wave_we=1; wave_ch=0; wave_addr=0; wave_wdata=16'hDEAD; @(negedge clk); wave_we=0;
        while (busy) @(negedge clk);
        @(negedge clk) imem_addr=81; @(negedge clk); @(negedge clk);
        check(imem_rdata==HALT && !fault, "program write while running ignored (imem unchanged)");
        @(negedge clk) wave_ch=0; wave_addr=0; @(negedge clk); @(negedge clk);
        check(wave_rdata==16'h1000, "waveform write while running ignored");
        // abort (all-stop)
        wimem(84, PLAY(0,0,8)); wimem(85, WAITI(100)); wimem(86, HALT);
        clear_trace;
        @(negedge clk); start=1; start_pc=84; ch_mask=16'hFFFF; @(negedge clk); start=0;
        repeat(5) @(negedge clk); abort_req=1; @(negedge clk); abort_req=0;
        repeat(3) @(negedge clk);
        $display("  dbg busy=%0d fault=%0d fcode=%0d dacv=%h nsamp0=%0d", busy, fault, fcode, dac_valid, nsamp[0]);
        check(!busy && fault && fcode==4 && dac_valid==0 && nsamp[0]<8, "all-stop abort: halted mid-pulse, DAC forced idle");
        // zeroize
        @(negedge clk); zeroize=1; @(negedge clk); zeroize=0;
        check(zbusy, "zeroize in progress");
        while (zbusy) @(negedge clk);
        repeat(2) @(negedge clk);
        ok=1;
        for (i=0;i<256;i=i+1) begin @(negedge clk) imem_addr=i; @(negedge clk); @(negedge clk); if (imem_rdata!==32'd0) ok=0; end
        check(ok, "zeroize: all 256 instruction words read back 0");
        ok=1;
        for (c=0;c<16;c=c+1) for (i=0;i<256;i=i+1) begin
            @(negedge clk) begin wave_ch=c; wave_addr=i; end @(negedge clk); @(negedge clk);
            if (wave_rdata!==16'd0) ok=0;
        end
        check(ok, "zeroize: all 16 x 256 waveform samples read back 0");
        check(ro_empty && fcode==5, "zeroize: readout FIFO cleared, fault code 5 recorded");
        $display("RESULT tb_qubit_pulse_sequencer pass=%0d fail=%0d", n_pass, n_fail);
        $finish;
    end
endmodule
