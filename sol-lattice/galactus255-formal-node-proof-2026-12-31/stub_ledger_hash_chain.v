module ledger_hash_chain #(
    parameter DEPTH_LOG2 = 8
) (
    input  wire                  clk,
    input  wire                  rst,
    input  wire                  ev_valid,
    output wire                  ev_ready,
    input  wire [7:0]            ev_type,
    input  wire [7:0]            ev_code,
    input  wire [31:0]           ev_data,
    input  wire [47:0]           ev_ts,
    output wire  [DEPTH_LOG2:0]   count,
    output wire                  full,
    output wire                   overflow,
    output wire  [15:0]           drops,
    output wire  [255:0]          tip_hash,
    input  wire [DEPTH_LOG2-1:0] rd_idx,
    output wire  [127:0]          rd_record,
    output wire  [255:0]          rd_hash,
    input  wire                  verify_start,
    output wire                  verify_busy,
    output wire                   verify_done,
    output wire                   verify_ok,
    output wire  [DEPTH_LOG2-1:0] verify_bad_idx
);
    assign ev_ready = $anyseq;
    assign count = $anyseq;
    assign full = $anyseq;
    assign overflow = $anyseq;
    assign drops = $anyseq;
    assign tip_hash = $anyseq;
    assign rd_record = $anyseq;
    assign rd_hash = $anyseq;
    assign verify_busy = $anyseq;
    assign verify_done = $anyseq;
    assign verify_ok = $anyseq;
    assign verify_bad_idx = $anyseq;
endmodule
