// Sol Lattice G255 packet builder shared by envelope / top / campaign testbenches.
reg [7:0] pkt [0:1599];
integer pkt_len;
task build_pkt(input [31:0] magic, input [7:0] ver, input [7:0] flags, input [15:0] rsvd,
               input [7:0] src, input [7:0] dst, input [31:0] seq, input [31:0] nonce,
               input [15:0] ttl, input [31:0] issued, input [7:0] eff, input integer paylen,
               input integer len_adjust);
    integer j; reg [31:0] plen;
begin
    pkt_len = 29 + paylen;
    plen = pkt_len - 12 + len_adjust;
    pkt[0]=magic[31:24]; pkt[1]=magic[23:16]; pkt[2]=magic[15:8]; pkt[3]=magic[7:0];
    pkt[4]=ver; pkt[5]=flags; pkt[6]=rsvd[15:8]; pkt[7]=rsvd[7:0];
    pkt[8]=plen[31:24]; pkt[9]=plen[23:16]; pkt[10]=plen[15:8]; pkt[11]=plen[7:0];
    pkt[12]=src; pkt[13]=dst;
    pkt[14]=seq[31:24]; pkt[15]=seq[23:16]; pkt[16]=seq[15:8]; pkt[17]=seq[7:0];
    pkt[18]=nonce[31:24]; pkt[19]=nonce[23:16]; pkt[20]=nonce[15:8]; pkt[21]=nonce[7:0];
    pkt[22]=ttl[15:8]; pkt[23]=ttl[7:0];
    pkt[24]=issued[31:24]; pkt[25]=issued[23:16]; pkt[26]=issued[15:8]; pkt[27]=issued[7:0];
    pkt[28]=eff;
    for (j=0;j<paylen;j=j+1) pkt[29+j] = j[7:0] ^ 8'h5A;
end
endtask
