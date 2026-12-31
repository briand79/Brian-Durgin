module qubit_pulse_sequencer (
    input  wire          clk,
    input  wire          rst,
    input  wire          imem_we,
    input  wire [7:0]    imem_addr,
    input  wire [31:0]   imem_wdata,
    output wire  [31:0]   imem_rdata,
    input  wire          wave_we,
    input  wire [3:0]    wave_ch,
    input  wire [7:0]    wave_addr,
    input  wire [15:0]   wave_wdata,
    output wire [15:0]   wave_rdata,
    input  wire          start,
    input  wire [7:0]    start_pc,
    input  wire [15:0]   ch_mask,
    input  wire          abort_req,
    input  wire          zeroize,
    output wire          busy,
    output wire           done,
    output wire           fault,
    output wire  [3:0]    fault_code,
    output wire  [7:0]    fault_pc,
    output wire           alert_unknown_opcode,
    output wire           alert_undeclared,
    output wire          zeroize_busy,
    output wire           zeroize_done,
    output wire  [31:0]   cycle_count,
    output wire  [7:0]    pc,
    output wire [255:0]  dac_data,
    output wire [15:0]   dac_valid,
    output wire  [15:0]   adc_trig,
    input  wire [255:0]  adc_data,
    input  wire [15:0]   adc_valid,
    input  wire          ro_pop,
    output wire          ro_empty,
    output wire [6:0]    ro_count,
    output wire [31:0]   ro_ts,
    output wire [3:0]    ro_ch,
    output wire [15:0]   ro_sample,
    output wire  [15:0]   ro_drops
);
    assign imem_rdata = $anyseq;
    assign wave_rdata = $anyseq;
    assign busy = $anyseq;
    assign done = $anyseq;
    assign fault = $anyseq;
    assign fault_code = $anyseq;
    assign fault_pc = $anyseq;
    assign alert_unknown_opcode = $anyseq;
    assign alert_undeclared = $anyseq;
    assign zeroize_busy = $anyseq;
    assign zeroize_done = $anyseq;
    assign cycle_count = $anyseq;
    assign pc = $anyseq;
    assign dac_data = $anyseq;
    assign dac_valid = $anyseq;
    assign adc_trig = $anyseq;
    assign ro_empty = $anyseq;
    assign ro_count = $anyseq;
    assign ro_ts = $anyseq;
    assign ro_ch = $anyseq;
    assign ro_sample = $anyseq;
    assign ro_drops = $anyseq;
endmodule
