`timescale 1ns/1ps
module tb_control;
    reg clk=0, rst=0, imem_we=0, wave_we=0, start=0, abort_req=0, zeroize=0, ro_pop=0;
    reg [7:0] imem_addr=100, start_pc=0, wave_addr=100;
    reg [31:0] imem_wdata=0;
    reg [3:0] wave_ch=0;
    reg [15:0] wave_wdata=0, ch_mask=0;
    reg [255:0] adc_data=0;
    reg [15:0] adc_valid=0;
    wire [31:0] imem_rdata; wire [15:0] wave_rdata;
    wire busy, done, fault, alert_unknown_opcode, alert_undeclared, zeroize_busy, zeroize_done;
    wire [3:0] fault_code; wire [7:0] fault_pc, pc;
    wire [31:0] cycle_count;
    wire [255:0] dac_data; wire [15:0] dac_valid, adc_trig, ro_drops;
    wire ro_empty; wire [6:0] ro_count; wire [31:0] ro_ts; wire [3:0] ro_ch; wire [15:0] ro_sample;
    qubit_pulse_sequencer dut(.clk(clk),.rst(rst),.imem_we(imem_we),.imem_addr(imem_addr),
        .imem_wdata(imem_wdata),.imem_rdata(imem_rdata),.wave_we(wave_we),.wave_ch(wave_ch),
        .wave_addr(wave_addr),.wave_wdata(wave_wdata),.wave_rdata(wave_rdata),.start(start),
        .start_pc(start_pc),.ch_mask(ch_mask),.abort_req(abort_req),.zeroize(zeroize),
        .busy(busy),.done(done),.fault(fault),.fault_code(fault_code),.fault_pc(fault_pc),
        .alert_unknown_opcode(alert_unknown_opcode),.alert_undeclared(alert_undeclared),
        .zeroize_busy(zeroize_busy),.zeroize_done(zeroize_done),.cycle_count(cycle_count),
        .pc(pc),.dac_data(dac_data),.dac_valid(dac_valid),.adc_trig(adc_trig),
        .adc_data(adc_data),.adc_valid(adc_valid),.ro_pop(ro_pop),.ro_empty(ro_empty),
        .ro_count(ro_count),.ro_ts(ro_ts),.ro_ch(ro_ch),.ro_sample(ro_sample),.ro_drops(ro_drops));
    always #5 clk = ~clk;
    integer cyc = 0;
    // line 335 expression: assert (!f_swept || st == S_ZERO || st == S_IDLE)
    wire l335_ok = (!dut.f_swept) || (dut.st == 3'd6) || (dut.st == 3'd0);
    always @(posedge clk) begin
        #1;
        $display("after edge %0d: st=%0d zaddr=%0d f_zero_seen=%b f_swept=%b start=%b zeroize=%b L335_ok=%b",
            cyc, dut.st, dut.zaddr, dut.f_zero_seen, dut.f_swept, start, zeroize, l335_ok);
        if (!l335_ok) $display(">>> L335 VIOLATED after edge %0d (f_swept=1, st=%0d)", cyc, dut.st);
        cyc = cyc + 1;
    end
    initial begin
        // Deposit sat's initial state for the two state registers its
        // counterexample posits: st = S_ZERO (6), zaddr = 254.
        dut.st = 3'd6;
        dut.zaddr = 9'd254;
        // Edge 0 inputs (smtbmc no-assume trace, posedge samples): zeroize=1, start=1
        zeroize = 1'b1; start = 1'b0;
        @(posedge clk); #2;
        // Edge 1: zeroize=0, start=1
        zeroize = 1'b0; start = 1'b0;
        @(posedge clk); #2;
        // Edge 2: start=1 (the input the harness $assume forbids once f_zero_seen=1)
        start = 1'b0;
        @(posedge clk); #2;
        // Edge 3: start=1
        @(posedge clk); #2;
        $display("replay done");
        $finish;
    end
endmodule
