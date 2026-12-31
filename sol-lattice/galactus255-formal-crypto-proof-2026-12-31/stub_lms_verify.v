module lms_verify (
    input  wire         clk,
    input  wire         rst,
    input  wire         start,
    input  wire [12:0]  pk_off,
    input  wire [12:0]  sig_off,
    input  wire [12:0]  sig_len,
    input  wire [12:0]  msg_off,
    input  wire [12:0]  msg_len,
    output wire [12:0]  ram_addr,
    input  wire [7:0]   ram_rdata,
    output wire         busy,
    output wire         done,
    output wire         ok,
    output wire [3:0]   err
);
    assign ram_addr = $anyseq;
    assign busy = $anyseq;
    assign done = $anyseq;
    assign ok = $anyseq;
    assign err = $anyseq;
endmodule
