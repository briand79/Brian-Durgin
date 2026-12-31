// Galactus-255 / Sol Lattice — RMII Ethernet MAC receiver + IPv4/UDP-50255 core.
// Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
// Simulation + synthesis prototype only; no physical Ethernet PHY board has been flashed.
// Verilog-2001.
//
// Input: RMII 100BASE-TX receive (rmii_clk = 50 MHz reference, rmii_crs_dv, rmii_rxd[1:0]).
//   * di-bit (LSB first) to byte reassembly, preamble 0x55.. + SFD 0xD5 detection
//   * Ethernet II header: EtherType must be 0x0800 (IPv4)
//   * IEEE 802.3 CRC-32 (FCS) computed over the whole frame; bad-FCS frames are dropped
//   * IPv4: version 4, IHL = 5 (IPv4 options rejected), no fragmentation, protocol 17 (UDP), header checksum verified
//   * Sol Lattice 6-band validator on src_ip and dst_ip (declared /24, last octet = node id):
//       command 1..15 192.168.8.0/24, monitoring 16..95 192.168.16.0/24,
//       intervention 96..165 192.168.96.0/24, restoration 166..215 10.168.0.0/24,
//       protection 216..245 10.216.0.0/24, science 246..255 10.246.0.0/24
//     Node 255 (10.246.0.255) is Science and is accepted. Sol 0 (0.0.0.0, or any x.x.x.0)
//     is never routable and is dropped (rx_sol0_dropped).
//   * UDP: dst port 50255, payload length 29..1472
//   * The UDP payload (Sol Lattice envelope) is buffered and only replayed after the FCS,
//     header and address checks pass, so rejected frames never leak a byte.
// Output env_rx_* is in the rmii_clk domain, one byte per clock, env_rx_last on the final byte.
// ALL-STOP is envelope flag bit 2 (0x04) inside the payload and passes through untouched.
`timescale 1ns/1ps
`default_nettype none
module sol_lattice_eth_udp_rx (
    input  wire        rmii_clk,
    input  wire        rst,
    input  wire        rmii_crs_dv,
    input  wire [1:0]  rmii_rxd,
    output reg  [7:0]  env_rx_data,
    output reg         env_rx_valid,
    output reg         env_rx_last,
    output reg  [31:0] rx_frames_ok,
    output reg  [31:0] rx_frames_bad_crc,
    output reg  [31:0] rx_frames_bad_ip,
    output reg  [31:0] rx_frames_bad_port,
    output reg  [31:0] rx_sol0_dropped,
    output reg  [31:0] rx_frames_dropped_other,
    output reg  [31:0] rx_frames_overflow
);
    localparam [15:0] UDP_PORT = 16'd50255;
    localparam [10:0] MIN_ENV = 11'd29, MAX_ENV = 11'd1472;
    localparam [31:0] CRC_RESIDUE = 32'hDEBB20E3;

    function lattice_ok;
        input [31:0] ip;
        begin
            lattice_ok = ((ip[31:8] == 24'hC0A808) && (ip[7:0] >= 8'd1)   && (ip[7:0] <= 8'd15))  ||
                         ((ip[31:8] == 24'hC0A810) && (ip[7:0] >= 8'd16)  && (ip[7:0] <= 8'd95))  ||
                         ((ip[31:8] == 24'hC0A860) && (ip[7:0] >= 8'd96)  && (ip[7:0] <= 8'd165)) ||
                         ((ip[31:8] == 24'h0AA800) && (ip[7:0] >= 8'd166) && (ip[7:0] <= 8'd215)) ||
                         ((ip[31:8] == 24'h0AD800) && (ip[7:0] >= 8'd216) && (ip[7:0] <= 8'd245)) ||
                         ((ip[31:8] == 24'h0AF600) && (ip[7:0] >= 8'd246) && (ip[7:0] <= 8'd255));
        end
    endfunction

    function is_sol0;
        input [31:0] ip;
        begin
            is_sol0 = (ip[7:0] == 8'd0);
        end
    endfunction

    function [31:0] crc32_byte;
        input [31:0] c;
        input [7:0]  d;
        integer i;
        reg [31:0] x;
        begin
            x = c ^ {24'd0, d};
            for (i = 0; i < 8; i = i + 1)
                x = x[0] ? ((x >> 1) ^ 32'hEDB88320) : (x >> 1);
            crc32_byte = x;
        end
    endfunction

    // ---------------- RMII di-bit assembly ----------------
    reg        in_frame;
    reg        sfd_seen;
    reg [1:0]  dibit_cnt;
    reg [7:0]  sh;
    reg [10:0] fcnt;          // frame bytes after SFD (incl. FCS)
    reg        too_long;
    reg [31:0] crc;

    wire [7:0] nb = {rmii_rxd, sh[7:2]};
    wire       byte_done = in_frame && rmii_crs_dv && sfd_seen && (dibit_cnt == 2'd3);
    wire       frame_end = in_frame && !rmii_crs_dv;
    wire       partial   = (dibit_cnt != 2'd0);

    // ---------------- header capture ----------------
    reg [15:0] ethertype;
    reg [7:0]  ip_vihl, ip_proto;
    reg [15:0] ip_totlen, ip_flags;
    reg [31:0] ip_src, ip_dst;
    reg [15:0] udp_dport, udp_len;
    reg [19:0] csum_acc;
    reg [7:0]  csum_hi;
    reg [10:0] pay_cnt;

    wire [10:0] ip_hlen  = {5'd0, ip_vihl[3:0], 2'b00};
    wire [10:0] udp_off  = 11'd14 + ip_hlen;
    wire [10:0] pay_off  = udp_off + 11'd8;
    wire [11:0] env_len  = {1'b0, udp_len[10:0]} - 12'd8;
    wire [11:0] pay_end  = {1'b0, pay_off} + env_len;
    wire [10:0] ip_rel   = fcnt - 11'd14;
    wire        in_iphdr = (fcnt >= 11'd14) && ((fcnt == 11'd14) || (ip_rel < ip_hlen));
    wire [19:0] csum_add = csum_acc + {4'd0, csum_hi, nb};
    wire [19:0] csum_f1  = {4'd0, csum_acc[15:0]} + {16'd0, csum_acc[19:16]};
    wire [16:0] csum_f2  = {1'b0, csum_f1[15:0]} + {13'd0, csum_f1[19:16]};
    wire        csum_ok  = (csum_f2[15:0] == 16'hFFFF) && !csum_f2[16];

    // ---------------- payload buffers (store-and-forward, double buffered) ----------------
    reg [7:0]  buf0 [0:1471];
    reg [7:0]  buf1 [0:1471];
    reg        wr_bank;
    reg [10:0] blen0, blen1;
    reg        bfull0, bfull1;

    wire wr_busy_bank = wr_bank ? bfull1 : bfull0;
wire pay_byte = byte_done && (fcnt >= pay_off) && ({1'b0, fcnt} < pay_end) && (pay_cnt < MAX_ENV) && !wr_busy_bank;

    // ---------------- end-of-frame checks ----------------
    wire crc_ok   = (crc == CRC_RESIDUE);
    wire len_ok   = sfd_seen && !partial && !too_long && (fcnt >= 11'd18);
    wire et_ok    = (ethertype == 16'h0800);
    wire ip_hdr_ok = (ip_vihl[7:4] == 4'd4) && (ip_vihl[3:0] == 4'd5) && (ip_proto == 8'd17) &&
                     (ip_flags[13:0] == 14'd0) && csum_ok &&
                     ({5'd0, ip_totlen} >= (ip_hlen + 11'd8)) &&
                     ({1'b0, ip_totlen} + 17'd14 + 17'd4 <= {6'd0, fcnt}) &&
                     (udp_len >= 16'd8) && ({1'b0, udp_len} + {6'd0, ip_hlen} <= {1'b0, ip_totlen});
    wire sol0     = is_sol0(ip_src) || is_sol0(ip_dst);
    wire addr_ok  = lattice_ok(ip_src) && lattice_ok(ip_dst);
    wire port_ok  = (udp_dport == UDP_PORT);
wire plen_ok  = ((udp_len - 16'd8) >= {5'd0, MIN_ENV}) && ((udp_len - 16'd8) <= {5'd0, MAX_ENV}) &&
                    ({1'b0, pay_cnt} == env_len) && (pay_end + 12'd4 <= {1'b0, fcnt});
    wire accept   = frame_end && len_ok && crc_ok && et_ok && ip_hdr_ok && !sol0 && addr_ok && port_ok && plen_ok && !wr_busy_bank;

    // ---------------- replay ----------------
    reg        rd_active;
    reg        rd_bank;
    reg [10:0] rd_idx;
    reg [10:0] rd_len;
    wire       start0 = !rd_active && bfull0;
    wire       start1 = !rd_active && !bfull0 && bfull1;

    always @(posedge rmii_clk) begin
        env_rx_valid <= 1'b0;
        env_rx_last  <= 1'b0;
        if (rst) begin
            in_frame <= 1'b0; sfd_seen <= 1'b0; dibit_cnt <= 2'd0; sh <= 8'd0;
            fcnt <= 11'd0; too_long <= 1'b0; crc <= 32'hFFFFFFFF;
            ethertype <= 16'd0; ip_vihl <= 8'd0; ip_proto <= 8'd0; ip_totlen <= 16'd0;
            ip_flags <= 16'd0; ip_src <= 32'd0; ip_dst <= 32'd0;
            udp_dport <= 16'd0; udp_len <= 16'd0; csum_acc <= 20'd0; csum_hi <= 8'd0; pay_cnt <= 11'd0;
            wr_bank <= 1'b0; blen0 <= 11'd0; blen1 <= 11'd0; bfull0 <= 1'b0; bfull1 <= 1'b0;
            rd_active <= 1'b0; rd_bank <= 1'b0; rd_idx <= 11'd0; rd_len <= 11'd0;
            env_rx_data <= 8'd0;
            rx_frames_ok <= 32'd0; rx_frames_bad_crc <= 32'd0; rx_frames_bad_ip <= 32'd0;
            rx_frames_bad_port <= 32'd0; rx_sol0_dropped <= 32'd0; rx_frames_dropped_other <= 32'd0;
            rx_frames_overflow <= 32'd0;
        end else begin
            // ---- receive path ----
            if (!in_frame) begin
                if (rmii_crs_dv) begin
                    in_frame  <= 1'b1;
                    sfd_seen  <= 1'b0;
                    dibit_cnt <= 2'd1;
                    sh        <= {rmii_rxd, 6'd0};
                    fcnt      <= 11'd0;
                    too_long  <= 1'b0;
                    crc       <= 32'hFFFFFFFF;
                    pay_cnt   <= 11'd0;
                    ethertype <= 16'd0; ip_vihl <= 8'd0; ip_proto <= 8'd0; ip_totlen <= 16'd0;
                    ip_flags  <= 16'd0; udp_dport <= 16'd0; udp_len <= 16'd0;
                    ip_src    <= 32'd0; ip_dst <= 32'd0; csum_acc <= 20'd0;
                end
            end else if (rmii_crs_dv) begin
                sh <= nb;
                if (!sfd_seen) begin
                    if (dibit_cnt == 2'd3) begin
                        dibit_cnt <= 2'd0;
                        if (nb == 8'hD5) sfd_seen <= 1'b1;
                    end else dibit_cnt <= dibit_cnt + 2'd1;
                end else begin
                    dibit_cnt <= dibit_cnt + 2'd1;
                    if (dibit_cnt == 2'd3) begin
                        if (fcnt != 11'h7FF) fcnt <= fcnt + 11'd1;
                        if (fcnt >= 11'd1522) too_long <= 1'b1;
                        crc <= crc32_byte(crc, nb);
                        case (fcnt)
                            11'd12: ethertype[15:8] <= nb;
                            11'd13: ethertype[7:0]  <= nb;
                            11'd14: ip_vihl <= nb;
                            11'd16: ip_totlen[15:8] <= nb;
                            11'd17: ip_totlen[7:0]  <= nb;
                            11'd20: ip_flags[15:8] <= nb;
                            11'd21: ip_flags[7:0]  <= nb;
                            11'd23: ip_proto <= nb;
                            11'd26: ip_src[31:24] <= nb;
                            11'd27: ip_src[23:16] <= nb;
                            11'd28: ip_src[15:8]  <= nb;
                            11'd29: ip_src[7:0]   <= nb;
                            11'd30: ip_dst[31:24] <= nb;
                            11'd31: ip_dst[23:16] <= nb;
                            11'd32: ip_dst[15:8]  <= nb;
                            11'd33: ip_dst[7:0]   <= nb;
                            default: ;
                        endcase
                        if (in_iphdr) begin
                            if (!ip_rel[0]) csum_hi <= nb;
                            else csum_acc <= csum_add;
                        end
                        if (fcnt == udp_off + 11'd2) udp_dport[15:8] <= nb;
                        if (fcnt == udp_off + 11'd3) udp_dport[7:0]  <= nb;
                        if (fcnt == udp_off + 11'd4) udp_len[15:8] <= nb;
                        if (fcnt == udp_off + 11'd5) udp_len[7:0]  <= nb;
                        if ((fcnt >= pay_off) && ({1'b0, fcnt} < pay_end)) begin
                            if (pay_cnt != 11'h7FF) pay_cnt <= pay_cnt + 11'd1;
                            if (pay_byte) begin
                                if (wr_bank) buf1[pay_cnt] <= nb; else buf0[pay_cnt] <= nb;
                            end
                        end
                    end
                end
            end else begin
                // end of carrier: evaluate frame
                in_frame <= 1'b0;
                if (!len_ok) begin
                    rx_frames_dropped_other <= rx_frames_dropped_other + 32'd1;
                end else if (!crc_ok) begin
                    rx_frames_bad_crc <= rx_frames_bad_crc + 32'd1;
                end else if (!et_ok) begin
                    rx_frames_dropped_other <= rx_frames_dropped_other + 32'd1;
                end else if (!ip_hdr_ok) begin
                    rx_frames_bad_ip <= rx_frames_bad_ip + 32'd1;
                end else if (sol0) begin
                    rx_sol0_dropped <= rx_sol0_dropped + 32'd1;
                end else if (!addr_ok) begin
                    rx_frames_bad_ip <= rx_frames_bad_ip + 32'd1;
                end else if (!port_ok) begin
                    rx_frames_bad_port <= rx_frames_bad_port + 32'd1;
                end else if (!plen_ok) begin
                    rx_frames_dropped_other <= rx_frames_dropped_other + 32'd1;
                end else if (wr_busy_bank) begin
                    rx_frames_overflow <= rx_frames_overflow + 32'd1;
                end else begin
                    rx_frames_ok <= rx_frames_ok + 32'd1;
                    if (wr_bank) begin bfull1 <= 1'b1; blen1 <= pay_cnt; end
                    else begin bfull0 <= 1'b1; blen0 <= pay_cnt; end
                    wr_bank <= ~wr_bank;
                end
            end

            // ---- replay path ----
            if (!rd_active) begin
                if (start0) begin rd_active <= 1'b1; rd_bank <= 1'b0; rd_idx <= 11'd0; rd_len <= blen0; end
                else if (start1) begin rd_active <= 1'b1; rd_bank <= 1'b1; rd_idx <= 11'd0; rd_len <= blen1; end
            end else begin
                env_rx_data  <= rd_bank ? buf1[rd_idx] : buf0[rd_idx];
                env_rx_valid <= 1'b1;
                if (rd_idx == rd_len - 11'd1) begin
                    env_rx_last <= 1'b1;
                    rd_active <= 1'b0;
                    if (rd_bank) bfull1 <= 1'b0; else bfull0 <= 1'b0;
                end else rd_idx <= rd_idx + 11'd1;
            end
        end
    end
endmodule
`default_nettype wire
