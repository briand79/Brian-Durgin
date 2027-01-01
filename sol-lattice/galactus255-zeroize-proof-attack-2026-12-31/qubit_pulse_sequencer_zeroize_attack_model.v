// WS2 follow-through STRENGTHENED COPY of qubit_pulse_sequencer_zeroize_model.v
// (C7 package of record). Two changes, both marked inline: (1) the iaddr wire of
// the real design (qubit_pulse_sequencer.v) is restored — the filed model used
// iaddr without declaring it, so Yosys implicitly declared it as an undriven
// net and the read-port claims could not be discharged on it; (2) auxiliary
// assertions are added in the FORMAL section as induction scaffolding. The two
// filed claims are unchanged, verbatim.
// FORMAL MODEL for the zeroize claims: derived from qubit_pulse_sequencer.v by
// keeping, for the instruction memory and for each waveform bank, only the
// single word at an arbitrary solver-chosen probe address (anyconst); reads
// at any other address return free (anyseq) values, and the readout FIFO data
// is free. Writes at the probe address follow the real conditions exactly,
// and the zeroize sweep control is unchanged, so a proof on this model covers
// the real design at every address and channel. See README.md.
// Galactus-255 FPGA prototype — Brian Joseph Durgin (design, Eight Laws, architecture).
// Open source, MIT licence. Simulation + synthesis prototype only; not hardware-tested.
`timescale 1ns/1ps
// qubit_pulse_sequencer: 16-channel deterministic pulse sequencer for the GALACTUS-255
// 16-qubit first module (classical control side only).
// Instruction word (32 bit), opcode in [31:28]:
//   0x1 PLAY    [27:24] ch  [23:16] wave start addr  [15:8] length-1 (1..256 samples)
//   0x2 WAIT    [23:0]  N extra cycles
//   0x3 SYNC    [15:0]  channel mask barrier (waits until those players + capture windows idle)
//   0x4 MEASURE [27:24] ch  [15:0] capture window (cycles); pulses adc_trig[ch]
//   0x5 LOOP    [23:16] N more repetitions  [7:0] target pc  (4-deep loop stack)
//   0xF HALT    drains running players/windows, then done
//   any other opcode (0x0, 0x6..0xE) is REFUSED: halt, fault=1, alert_unknown_opcode.
// Channels used by PLAY/MEASURE must be declared in the task's channel mask, else REFUSED
// (fault=2, alert_undeclared). Timing (cycle-accurate, no stalls, no arbitration jitter):
//   every instruction = 2 cycles (fetch + execute); WAIT N = 2+N; SYNC = 2 + barrier cycles;
//   first DAC sample of a PLAY appears 2 cycles after its execute cycle; one sample/cycle.
// Per-channel waveform RAM banks (256 x 16 bit each) stream to the DAC ports. ADC samples
// inside a MEASURE window are captured into a 64-deep readout FIFO as {timestamp, ch, sample}.
// zeroize: wipes the instruction memory and all 16 waveform banks (256 cycles).
`default_nettype none
module qubit_pulse_sequencer (
    input  wire          clk,
    input  wire          rst,
    input  wire          imem_we,
    input  wire [7:0]    imem_addr,
    input  wire [31:0]   imem_wdata,
    output reg  [31:0]   imem_rdata,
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
    output reg           done,
    output reg           fault,
    output reg  [3:0]    fault_code,
    output reg  [7:0]    fault_pc,
    output reg           alert_unknown_opcode,
    output reg           alert_undeclared,
    output wire          zeroize_busy,
    output reg           zeroize_done,
    output reg  [31:0]   cycle_count,
    output reg  [7:0]    pc,
    output wire [255:0]  dac_data,
    output wire [15:0]   dac_valid,
    output reg  [15:0]   adc_trig,
    input  wire [255:0]  adc_data,
    input  wire [15:0]   adc_valid,
    input  wire          ro_pop,
    output wire          ro_empty,
    output wire [6:0]    ro_count,
    output wire [31:0]   ro_ts,
    output wire [3:0]    ro_ch,
    output wire [15:0]   ro_sample,
    output reg  [15:0]   ro_drops
);
    localparam OP_PLAY=4'h1, OP_WAIT=4'h2, OP_SYNC=4'h3, OP_MEAS=4'h4, OP_LOOP=4'h5, OP_HALT=4'hF;
    localparam F_NONE=4'd0, F_OPCODE=4'd1, F_UNDECL=4'd2, F_LOOPOVF=4'd3, F_ABORT=4'd4, F_ZERO=4'd5;
    localparam S_IDLE=3'd0, S_FETCH=3'd1, S_EXEC=3'd2, S_WAIT=3'd3, S_SYNC=3'd4, S_DRAIN=3'd5, S_ZERO=3'd6;

    reg [2:0]  st;
    wire [7:0] iaddr = zwe ? zaddr[7:0] : (busy ? pc : imem_addr);
    reg [31:0] ir;
    reg [23:0] wcnt;
    reg [15:0] mask_q, sync_mask;
    reg [8:0]  zaddr;
    assign busy = (st != S_IDLE) && (st != S_ZERO);
    assign zeroize_busy = (st == S_ZERO);
    wire zwe = (st == S_ZERO);

    // ---------------- instruction memory (single port, sync read) ----------------
    reg [31:0] imem_probe;
    wire [31:0] f_any_instr;
    assign f_any_instr = $anyseq;
    wire [7:0] f_probe_addr;
    wire [3:0] f_probe_ch;
    assign f_probe_addr = $anyconst;
    assign f_probe_ch = $anyconst;
    always @(posedge clk) begin
        if (zwe) begin
            if (zaddr[7:0] == f_probe_addr) imem_probe <= 32'd0;
        end else if (imem_we && !busy && imem_addr == f_probe_addr) begin
            imem_probe <= imem_wdata;
        end
        imem_rdata <= (iaddr == f_probe_addr) ? imem_probe : f_any_instr;
    end
    always @(*) ir = imem_rdata;

    // ---------------- decode ----------------
    wire [3:0]  op   = ir[31:28];
    wire [3:0]  ich  = ir[27:24];
    wire        exec = (st == S_EXEC);

    // ---------------- per-channel players + waveform banks ----------------
    reg  [15:0] p_act, m_act;
    reg  [15:0] play_start, meas_start;
    reg         stop_all;
    wire [255:0] bq;
    reg  [15:0] vq;
    genvar gch;
    generate for (gch = 0; gch < 16; gch = gch + 1) begin : g_ch
        reg [15:0] bank_probe;
        reg [7:0]  paddr;
        reg [8:0]  prem;
        reg [15:0] mrem;
        reg [15:0] dout;
        wire [15:0] f_any_wave;
        assign f_any_wave = $anyseq;
        wire [7:0] baddr = zwe ? zaddr[7:0] : (p_act[gch] ? paddr : wave_addr);
        always @(posedge clk) begin
            if (zwe) begin
                if (zaddr[7:0] == f_probe_addr) bank_probe <= 16'd0;
            end else if (wave_we && !busy && wave_ch == gch && wave_addr == f_probe_addr) begin
                bank_probe <= wave_wdata;
            end
            dout <= (baddr == f_probe_addr) ? bank_probe : f_any_wave;
        end
        assign bq[gch*16 +: 16] = dout;
        always @(posedge clk) begin
            if (rst) begin p_act[gch] <= 1'b0; m_act[gch] <= 1'b0; paddr <= 0; prem <= 0; mrem <= 0; vq[gch] <= 1'b0; end
            else begin
                vq[gch] <= p_act[gch] && !stop_all;
                if (stop_all) begin p_act[gch] <= 1'b0; m_act[gch] <= 1'b0; end
                else begin
                    if (play_start[gch]) begin
                        paddr <= ir[23:16]; prem <= {1'b0, ir[15:8]} + 9'd1; p_act[gch] <= 1'b1;
                    end else if (p_act[gch]) begin
                        paddr <= paddr + 8'd1; prem <= prem - 9'd1;
                        if (prem == 9'd1) p_act[gch] <= 1'b0;
                    end
                    if (meas_start[gch]) begin
                        mrem <= ir[15:0]; m_act[gch] <= (ir[15:0] != 16'd0);
                    end else if (m_act[gch]) begin
                        mrem <= mrem - 16'd1;
                        if (mrem == 16'd1) m_act[gch] <= 1'b0;
                    end
                end
            end
        end
        assign dac_data[gch*16 +: 16] = vq[gch] ? dout : 16'd0;
    end endgenerate
    assign dac_valid  = vq;
    assign wave_rdata = bq[wave_ch*16 +: 16];

    // ---------------- readout capture FIFO ----------------
    reg [6:0]  ro_wp, ro_rp;
    assign ro_empty = (ro_wp == ro_rp);
    assign ro_count = ro_wp - ro_rp;
    wire ro_full = (ro_count == 7'd64);
    assign {ro_ts, ro_ch, ro_sample} = $anyseq;
    wire [15:0] cap_req = m_act & adc_valid;
    reg [3:0] cap_ch; reg cap_any; reg [4:0] cap_n;
    integer c;
    always @(*) begin
        cap_ch = 4'd0; cap_any = 1'b0; cap_n = 5'd0;
        for (c = 15; c >= 0; c = c - 1) if (cap_req[c]) begin cap_ch = c[3:0]; cap_any = 1'b1; end
        for (c = 0; c < 16; c = c + 1) cap_n = cap_n + cap_req[c];
    end
    always @(posedge clk) begin
        if (rst || zwe) begin ro_wp <= 0; ro_rp <= 0; ro_drops <= 16'd0; end
        else begin
            if (cap_any && !ro_full) ro_wp <= ro_wp + 7'd1;
            if (cap_any) begin
                if (ro_full) ro_drops <= ro_drops + {11'd0, cap_n};
                else if (cap_n > 5'd1) ro_drops <= ro_drops + {11'd0, cap_n} - 16'd1;
            end
            if (ro_pop && !ro_empty) ro_rp <= ro_rp + 7'd1;
        end
    end

    // ---------------- loop stack ----------------
    reg [7:0] ls_pc  [0:3];
    reg [7:0] ls_cnt [0:3];
    reg [2:0] lsp;
    wire [1:0] top_i = lsp[1:0] - 2'd1;
    wire on_top = (lsp != 3'd0) && (ls_pc[top_i] == pc);

    // ---------------- combinational execute decisions ----------------
    wire ch_declared = mask_q[ich];
    always @(*) begin
        play_start = 16'd0; meas_start = 16'd0;
        if (exec && op == OP_PLAY && ch_declared) play_start[ich] = 1'b1;
        if (exec && op == OP_MEAS && ch_declared) meas_start[ich] = 1'b1;
    end
    wire known_op = (op == OP_PLAY) || (op == OP_WAIT) || (op == OP_SYNC) ||
                    (op == OP_MEAS) || (op == OP_LOOP) || (op == OP_HALT);
    wire refuse_op  = exec && !known_op;
    wire refuse_acc = exec && (op == OP_PLAY || op == OP_MEAS) && !ch_declared;
    wire refuse_lp  = exec && (op == OP_LOOP) && !on_top && (ir[23:16] != 8'd0) && (lsp == 3'd4);
    always @(*) stop_all = abort_req || zeroize || zwe || refuse_op || refuse_acc || refuse_lp;

    always @(posedge clk) begin
        done <= 1'b0; alert_unknown_opcode <= 1'b0; alert_undeclared <= 1'b0;
        zeroize_done <= 1'b0; adc_trig <= 16'd0;
        if (rst) begin
            st <= S_IDLE; pc <= 0; fault <= 1'b0; fault_code <= F_NONE; fault_pc <= 0;
            cycle_count <= 0; wcnt <= 0; mask_q <= 0; sync_mask <= 0; zaddr <= 0; lsp <= 0;
        end else if (zeroize && st != S_ZERO) begin
            st <= S_ZERO; zaddr <= 9'd0; fault <= 1'b1; fault_code <= F_ZERO; fault_pc <= pc; lsp <= 0;
        end else if (st == S_ZERO) begin
            zaddr <= zaddr + 9'd1;
            if (zaddr == 9'd255) begin st <= S_IDLE; zeroize_done <= 1'b1; pc <= 0; end
        end else if (abort_req && busy) begin
            st <= S_IDLE; fault <= 1'b1; fault_code <= F_ABORT; fault_pc <= pc; lsp <= 0;
        end else begin
            if (busy) cycle_count <= cycle_count + 32'd1;
            case (st)
            S_IDLE: if (start && !abort_req) begin
                pc <= start_pc; mask_q <= ch_mask; st <= S_FETCH; cycle_count <= 32'd0;
                fault <= 1'b0; fault_code <= F_NONE; lsp <= 0;
            end
            S_FETCH: st <= S_EXEC;
            S_EXEC: begin
                if (refuse_op) begin
                    st <= S_IDLE; fault <= 1'b1; fault_code <= F_OPCODE; fault_pc <= pc; alert_unknown_opcode <= 1'b1;
                end else if (refuse_acc) begin
                    st <= S_IDLE; fault <= 1'b1; fault_code <= F_UNDECL; fault_pc <= pc; alert_undeclared <= 1'b1;
                end else begin
                    case (op)
                    OP_PLAY: begin pc <= pc + 8'd1; st <= S_FETCH; end
                    OP_MEAS: begin adc_trig[ich] <= 1'b1; pc <= pc + 8'd1; st <= S_FETCH; end
                    OP_WAIT: begin
                        pc <= pc + 8'd1;
                        if (ir[23:0] == 24'd0) st <= S_FETCH;
                        else begin wcnt <= ir[23:0]; st <= S_WAIT; end
                    end
                    OP_SYNC: begin
                        pc <= pc + 8'd1;
                        if (((p_act | m_act) & ir[15:0]) == 16'd0) st <= S_FETCH;
                        else begin sync_mask <= ir[15:0]; st <= S_SYNC; end
                    end
                    OP_LOOP: begin
                        if (on_top) begin
                            if (ls_cnt[top_i] == 8'd0) begin lsp <= lsp - 3'd1; pc <= pc + 8'd1; end
                            else begin ls_cnt[top_i] <= ls_cnt[top_i] - 8'd1; pc <= ir[7:0]; end
                            st <= S_FETCH;
                        end else if (ir[23:16] == 8'd0) begin
                            pc <= pc + 8'd1; st <= S_FETCH;
                        end else if (lsp == 3'd4) begin
                            st <= S_IDLE; fault <= 1'b1; fault_code <= F_LOOPOVF; fault_pc <= pc;
                        end else begin
                            ls_pc[lsp[1:0]] <= pc; ls_cnt[lsp[1:0]] <= ir[23:16] - 8'd1;
                            lsp <= lsp + 3'd1; pc <= ir[7:0]; st <= S_FETCH;
                        end
                    end
                    OP_HALT: st <= S_DRAIN;
                    default: st <= S_IDLE;
                    endcase
                end
            end
            S_WAIT: begin
                wcnt <= wcnt - 24'd1;
                if (wcnt == 24'd1) st <= S_FETCH;
            end
            S_SYNC: if (((p_act | m_act) & sync_mask) == 16'd0) st <= S_FETCH;
            S_DRAIN: if ((p_act | m_act) == 16'd0) begin st <= S_IDLE; done <= 1'b1; end
            default: st <= S_IDLE;
            endcase
        end
    end
`ifdef FORMAL
    reg f_reset_done;
    reg f_zero_seen;
    reg f_swept;
    reg f_zero_done_seen;
    reg f_probe_passed;
    initial f_reset_done = 1'b0;
    initial f_zero_seen = 1'b0;
    initial f_swept = 1'b0;
    initial f_zero_done_seen = 1'b0;
    initial f_probe_passed = 1'b0;
    always @(posedge clk) begin
        if (rst) begin
            f_reset_done <= 1'b1;
            f_zero_seen <= 1'b0;
            f_swept <= 1'b0;
            f_zero_done_seen <= 1'b0;
            f_probe_passed <= 1'b0;
        end else begin
            if (zeroize) f_zero_seen <= 1'b1;
            if (zeroize && st != S_ZERO) f_probe_passed <= 1'b0;
            else if ((f_zero_seen || zeroize) && st == S_ZERO && zaddr[7:0] == f_probe_addr)
                f_probe_passed <= 1'b1;
            if (st == S_ZERO) begin
                f_swept <= (f_zero_seen && zaddr == 9'd255);
                f_zero_done_seen <= 1'b0;
            end else if (zeroize) begin
                f_zero_done_seen <= 1'b0;
            end else if (f_swept) begin
                f_zero_done_seen <= 1'b1;
            end
        end
    end
    always @(*) begin
        if (f_zero_seen) begin
            assume (!imem_we);
            assume (!wave_we);
            assume (!start);
            assume (imem_addr == f_probe_addr);
            assume (wave_addr == f_probe_addr);
            assume (wave_ch == f_probe_ch);
        end
        assert (!f_swept || f_zero_seen);
        assert (!f_zero_done_seen || f_swept);
        // attack-round auxiliary (scaffolding only, not a claim): the
        // sweep state is entered only via a zeroize request, which also
        // sets f_zero_seen; without this tie the induction start state
        // can park the design in S_ZERO with f_zero_seen clear, leaving
        // the host write ports un-gated by the assumptions below while
        // the sweep runs.
        assert (!f_reset_done || st != S_ZERO || f_zero_seen);
        // attack-round auxiliaries (scaffolding only, not claims):
        // C1: in the sweep state, once the sweep counter has passed the
        // probe address the probe write has happened (f_probe_passed);
        // without this tie the induction start state can park the sweep
        // past the probe with the probe word never written in the window.
        assert (!f_reset_done || st != S_ZERO ||
                zaddr <= {1'b0, f_probe_addr} || f_probe_passed);
        // C2: a completed sweep has passed the probe (the exception
        // covers a re-entered sweep before it reaches the probe again).
        assert (!f_reset_done || !f_swept || f_probe_passed ||
                st == S_ZERO);
        // WS2 follow-through auxiliary invariants (scaffolding, not claims):
        // after the sweep the players are stopped (the sweep asserts
        // stop_all throughout S_ZERO and no start is admitted afterwards),
        // the sequencer is back in S_IDLE or still in S_ZERO, and the probe
        // bookkeeping is consistent. Without these the induction step can
        // park a running player or a mid-run state next to f_swept and make
        // the read ports show free (anyseq) data.
        assert (!f_probe_passed || f_zero_seen);
        assert (!f_swept || p_act == 16'd0);
        assert (!f_swept || m_act == 16'd0);
        assert (!f_swept || st == S_ZERO || st == S_IDLE);
        if (f_zero_done_seen && f_reset_done && !rst) begin
            assert (imem_rdata == 32'd0);
            assert (wave_rdata == 16'd0);
        end
        if (f_reset_done && (f_probe_passed || f_swept)) begin
            assert (imem_probe == 32'd0);
            assert (g_ch[0].bank_probe == 16'd0);
            assert (g_ch[1].bank_probe == 16'd0);
            assert (g_ch[2].bank_probe == 16'd0);
            assert (g_ch[3].bank_probe == 16'd0);
            assert (g_ch[4].bank_probe == 16'd0);
            assert (g_ch[5].bank_probe == 16'd0);
            assert (g_ch[6].bank_probe == 16'd0);
            assert (g_ch[7].bank_probe == 16'd0);
            assert (g_ch[8].bank_probe == 16'd0);
            assert (g_ch[9].bank_probe == 16'd0);
            assert (g_ch[10].bank_probe == 16'd0);
            assert (g_ch[11].bank_probe == 16'd0);
            assert (g_ch[12].bank_probe == 16'd0);
            assert (g_ch[13].bank_probe == 16'd0);
            assert (g_ch[14].bank_probe == 16'd0);
            assert (g_ch[15].bank_probe == 16'd0);
        end
    end
`endif
endmodule
`default_nettype wire
