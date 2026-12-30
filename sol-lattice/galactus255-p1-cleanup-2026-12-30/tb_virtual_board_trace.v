`timescale 1ns/1ps
module tb_virtual_board_trace;
 localparam integer CPB=12;
 reg clk=0, clock_run=1;
 always #10.416667 if(clock_run) clk=~clk;
 reg rst_n=0, uart_rx=1, tok_present=0, tok_miso=0;
 reg glitch_volt=0,glitch_clk=0,glitch_temp=0,mesh_ok=1;
 reg [7:0] rx_data=0;
 reg rx_valid=0,rx_last=0;
 reg [15:0] adc_bus=0;
 reg [3:0] adc_ch=0;
 reg adc_strobe=0;
 wire uart_tx,tok_sclk,tok_mosi,tok_cs_n,rx_busy,alert_irq,frozen_o,all_stop_o,zeroize_o;
 wire [7:0] led_n;
 galactus255_board #(.CORE_MHZ(48),.BAUD(4000000)) dut(
 .clk12(clk),.rst_n(rst_n),.uart_rx(uart_rx),.uart_tx(uart_tx),.led_n(led_n),
 .tok_sclk(tok_sclk),.tok_mosi(tok_mosi),.tok_miso(tok_miso),.tok_cs_n(tok_cs_n),.tok_present(tok_present),
 .glitch_volt(glitch_volt),.glitch_clk(glitch_clk),.glitch_temp(glitch_temp),.mesh_ok(mesh_ok),
 .rx_data(rx_data),.rx_valid(rx_valid),.rx_last(rx_last),.rx_busy(rx_busy),.alert_irq(alert_irq),
 .frozen_o(frozen_o),.all_stop_o(all_stop_o),.zeroize_o(zeroize_o),
 .dac_bus(),.dac_ch(),.dac_strobe(),.adc_bus(adc_bus),.adc_ch(adc_ch),.adc_strobe(adc_strobe),
 .trig_ch(),.trig_strobe());

 integer pass=0,fail=0,cycle=0,scenario=1,capture=0,fd;
 integer i,j,n,p;
 reg [8*1024-1:0] root;
 reg [7:0] keys[0:863];
 reg [7:0] sig[0:1295];
 reg [7:0] pkt[0:703];
 reg [7:0] ack;
 reg [8*1100-1:0] fn;
 reg spi_tail=0;
 integer before_replay;
 reg [31:0] word;
 integer sol_count=0,sol_errors=0,adc_count=0,zero_count=0;
 integer irq_count=0;
 reg [8:0] expected_sol[0:2047];
 integer expected_count=0,last_count=0;
 reg [7:0] token_byte;
 integer token_bits=0,spi_bits=0,spi_errors=0,token_sessions=0;
 reg [7:0] mosi_shift=0,first_mosi=0;
 real last_spi=-1,spi_delta=0;
 reg spi_enable=0;

 initial begin
 pkt[0]=8'h47;
 pkt[1]=8'h32;
 pkt[2]=8'h35;
 pkt[3]=8'h35;
 pkt[4]=8'h01;
 pkt[5]=8'h01;
 pkt[6]=8'h00;
 pkt[7]=8'h00;
 pkt[8]=8'h00;
 pkt[9]=8'h00;
 pkt[10]=8'h00;
 pkt[11]=8'h2d;
 pkt[12]=8'h00;
 pkt[13]=8'h00;
 pkt[14]=8'h00;
 pkt[15]=8'h00;
 pkt[16]=8'h00;
 pkt[17]=8'h00;
 pkt[18]=8'h00;
 pkt[19]=8'h00;
 pkt[20]=8'h00;
 pkt[21]=8'h00;
 pkt[22]=8'h00;
 pkt[23]=8'h01;
 pkt[24]=8'h14;
 pkt[25]=8'hd4;
 pkt[26]=8'h28;
 pkt[27]=8'hd9;
 pkt[28]=8'h97;
 pkt[29]=8'h5f;
 pkt[30]=8'hdd;
 pkt[31]=8'hfb;
 pkt[32]=8'he3;
 pkt[33]=8'h4d;
 pkt[34]=8'h4e;
 pkt[35]=8'h05;
 pkt[36]=8'h89;
 pkt[37]=8'hcf;
 pkt[38]=8'h70;
 pkt[39]=8'h6f;
 pkt[40]=8'hb7;
 pkt[41]=8'hd3;
 pkt[42]=8'hc7;
 pkt[43]=8'h6c;
 pkt[44]=8'h63;
 pkt[45]=8'he4;
 pkt[46]=8'h9d;
 pkt[47]=8'h19;
 pkt[48]=8'hdb;
 pkt[49]=8'h2c;
 pkt[50]=8'h0a;
 pkt[51]=8'hd3;
 pkt[52]=8'h9b;
 pkt[53]=8'h62;
 pkt[54]=8'h2e;
 pkt[55]=8'hfc;
 pkt[56]=8'hdc;
 pkt[57]=8'h00;
 pkt[58]=8'h00;
 pkt[59]=8'h00;
 pkt[60]=8'h00;
 pkt[61]=8'h00;
 pkt[62]=8'h00;
 pkt[63]=8'h00;
 pkt[64]=8'h47;
 pkt[65]=8'h32;
 pkt[66]=8'h35;
 pkt[67]=8'h35;
 pkt[68]=8'h01;
 pkt[69]=8'h01;
 pkt[70]=8'h00;
 pkt[71]=8'h00;
 pkt[72]=8'h00;
 pkt[73]=8'h00;
 pkt[74]=8'h00;
 pkt[75]=8'h2d;
 pkt[76]=8'h00;
 pkt[77]=8'h00;
 pkt[78]=8'h00;
 pkt[79]=8'h00;
 pkt[80]=8'h00;
 pkt[81]=8'h00;
 pkt[82]=8'h00;
 pkt[83]=8'h00;
 pkt[84]=8'h00;
 pkt[85]=8'h00;
 pkt[86]=8'h00;
 pkt[87]=8'h02;
 pkt[88]=8'hb0;
 pkt[89]=8'h17;
 pkt[90]=8'h4f;
 pkt[91]=8'h08;
 pkt[92]=8'h62;
 pkt[93]=8'h63;
 pkt[94]=8'h58;
 pkt[95]=8'haa;
 pkt[96]=8'h4b;
 pkt[97]=8'hb8;
 pkt[98]=8'h97;
 pkt[99]=8'h62;
 pkt[100]=8'h69;
 pkt[101]=8'he9;
 pkt[102]=8'h71;
 pkt[103]=8'heb;
 pkt[104]=8'h88;
 pkt[105]=8'h63;
 pkt[106]=8'hfd;
 pkt[107]=8'h4c;
 pkt[108]=8'h0f;
 pkt[109]=8'h36;
 pkt[110]=8'hb4;
 pkt[111]=8'h5a;
 pkt[112]=8'hbd;
 pkt[113]=8'hb7;
 pkt[114]=8'h3f;
 pkt[115]=8'h4b;
 pkt[116]=8'h4e;
 pkt[117]=8'hc2;
 pkt[118]=8'h9d;
 pkt[119]=8'h01;
 pkt[120]=8'h91;
 pkt[121]=8'h00;
 pkt[122]=8'h00;
 pkt[123]=8'h00;
 pkt[124]=8'h00;
 pkt[125]=8'h00;
 pkt[126]=8'h00;
 pkt[127]=8'h00;
 pkt[128]=8'h47;
 pkt[129]=8'h32;
 pkt[130]=8'h35;
 pkt[131]=8'h35;
 pkt[132]=8'h01;
 pkt[133]=8'h01;
 pkt[134]=8'h00;
 pkt[135]=8'h00;
 pkt[136]=8'h00;
 pkt[137]=8'h00;
 pkt[138]=8'h00;
 pkt[139]=8'h2d;
 pkt[140]=8'h00;
 pkt[141]=8'h00;
 pkt[142]=8'h00;
 pkt[143]=8'h00;
 pkt[144]=8'h00;
 pkt[145]=8'h00;
 pkt[146]=8'h00;
 pkt[147]=8'h00;
 pkt[148]=8'h00;
 pkt[149]=8'h00;
 pkt[150]=8'h00;
 pkt[151]=8'h03;
 pkt[152]=8'h85;
 pkt[153]=8'h7f;
 pkt[154]=8'h56;
 pkt[155]=8'hfa;
 pkt[156]=8'h75;
 pkt[157]=8'h3b;
 pkt[158]=8'h7b;
 pkt[159]=8'h57;
 pkt[160]=8'h5f;
 pkt[161]=8'hcb;
 pkt[162]=8'h55;
 pkt[163]=8'hf1;
 pkt[164]=8'h08;
 pkt[165]=8'hca;
 pkt[166]=8'h87;
 pkt[167]=8'hc7;
 pkt[168]=8'h9d;
 pkt[169]=8'hc5;
 pkt[170]=8'he3;
 pkt[171]=8'hd3;
 pkt[172]=8'h30;
 pkt[173]=8'h1c;
 pkt[174]=8'h0e;
 pkt[175]=8'h4e;
 pkt[176]=8'h8d;
 pkt[177]=8'h43;
 pkt[178]=8'hd2;
 pkt[179]=8'h42;
 pkt[180]=8'h7b;
 pkt[181]=8'h2d;
 pkt[182]=8'h52;
 pkt[183]=8'hd1;
 pkt[184]=8'h3d;
 pkt[185]=8'h00;
 pkt[186]=8'h00;
 pkt[187]=8'h00;
 pkt[188]=8'h00;
 pkt[189]=8'h00;
 pkt[190]=8'h00;
 pkt[191]=8'h00;
 pkt[192]=8'h47;
 pkt[193]=8'h32;
 pkt[194]=8'h35;
 pkt[195]=8'h35;
 pkt[196]=8'h01;
 pkt[197]=8'h01;
 pkt[198]=8'h00;
 pkt[199]=8'h00;
 pkt[200]=8'h00;
 pkt[201]=8'h00;
 pkt[202]=8'h00;
 pkt[203]=8'h2d;
 pkt[204]=8'h00;
 pkt[205]=8'h00;
 pkt[206]=8'h00;
 pkt[207]=8'h00;
 pkt[208]=8'h00;
 pkt[209]=8'h00;
 pkt[210]=8'h00;
 pkt[211]=8'h00;
 pkt[212]=8'h00;
 pkt[213]=8'h00;
 pkt[214]=8'h00;
 pkt[215]=8'h04;
 pkt[216]=8'h60;
 pkt[217]=8'h9d;
 pkt[218]=8'h58;
 pkt[219]=8'h57;
 pkt[220]=8'h9a;
 pkt[221]=8'hc2;
 pkt[222]=8'h7a;
 pkt[223]=8'hb9;
 pkt[224]=8'he3;
 pkt[225]=8'h44;
 pkt[226]=8'h71;
 pkt[227]=8'ha6;
 pkt[228]=8'h1f;
 pkt[229]=8'h64;
 pkt[230]=8'hf6;
 pkt[231]=8'h17;
 pkt[232]=8'h90;
 pkt[233]=8'h8b;
 pkt[234]=8'h80;
 pkt[235]=8'h85;
 pkt[236]=8'h6d;
 pkt[237]=8'h00;
 pkt[238]=8'h7f;
 pkt[239]=8'h90;
 pkt[240]=8'h04;
 pkt[241]=8'hb8;
 pkt[242]=8'h46;
 pkt[243]=8'h07;
 pkt[244]=8'hfe;
 pkt[245]=8'h2c;
 pkt[246]=8'h9d;
 pkt[247]=8'h19;
 pkt[248]=8'h99;
 pkt[249]=8'h00;
 pkt[250]=8'h00;
 pkt[251]=8'h00;
 pkt[252]=8'h00;
 pkt[253]=8'h00;
 pkt[254]=8'h00;
 pkt[255]=8'h00;
 pkt[256]=8'h47;
 pkt[257]=8'h32;
 pkt[258]=8'h35;
 pkt[259]=8'h35;
 pkt[260]=8'h01;
 pkt[261]=8'h01;
 pkt[262]=8'h00;
 pkt[263]=8'h00;
 pkt[264]=8'h00;
 pkt[265]=8'h00;
 pkt[266]=8'h00;
 pkt[267]=8'h2d;
 pkt[268]=8'h00;
 pkt[269]=8'h00;
 pkt[270]=8'h00;
 pkt[271]=8'h00;
 pkt[272]=8'h00;
 pkt[273]=8'h00;
 pkt[274]=8'h00;
 pkt[275]=8'h00;
 pkt[276]=8'h00;
 pkt[277]=8'h00;
 pkt[278]=8'h00;
 pkt[279]=8'h05;
 pkt[280]=8'h5e;
 pkt[281]=8'hee;
 pkt[282]=8'h54;
 pkt[283]=8'h25;
 pkt[284]=8'h30;
 pkt[285]=8'h3b;
 pkt[286]=8'hb9;
 pkt[287]=8'h05;
 pkt[288]=8'h22;
 pkt[289]=8'h3d;
 pkt[290]=8'h79;
 pkt[291]=8'h98;
 pkt[292]=8'h86;
 pkt[293]=8'h80;
 pkt[294]=8'h29;
 pkt[295]=8'hfe;
 pkt[296]=8'ha1;
 pkt[297]=8'h26;
 pkt[298]=8'h60;
 pkt[299]=8'h84;
 pkt[300]=8'hf9;
 pkt[301]=8'ha9;
 pkt[302]=8'hcb;
 pkt[303]=8'h43;
 pkt[304]=8'h00;
 pkt[305]=8'ha5;
 pkt[306]=8'h00;
 pkt[307]=8'hb5;
 pkt[308]=8'h9f;
 pkt[309]=8'hac;
 pkt[310]=8'h67;
 pkt[311]=8'h7d;
 pkt[312]=8'h3c;
 pkt[313]=8'h00;
 pkt[314]=8'h00;
 pkt[315]=8'h00;
 pkt[316]=8'h00;
 pkt[317]=8'h00;
 pkt[318]=8'h00;
 pkt[319]=8'h00;
 pkt[320]=8'h47;
 pkt[321]=8'h32;
 pkt[322]=8'h35;
 pkt[323]=8'h35;
 pkt[324]=8'h01;
 pkt[325]=8'h01;
 pkt[326]=8'h00;
 pkt[327]=8'h00;
 pkt[328]=8'h00;
 pkt[329]=8'h00;
 pkt[330]=8'h00;
 pkt[331]=8'h2d;
 pkt[332]=8'h00;
 pkt[333]=8'h00;
 pkt[334]=8'h00;
 pkt[335]=8'h00;
 pkt[336]=8'h00;
 pkt[337]=8'h00;
 pkt[338]=8'h00;
 pkt[339]=8'h00;
 pkt[340]=8'h00;
 pkt[341]=8'h00;
 pkt[342]=8'h00;
 pkt[343]=8'h06;
 pkt[344]=8'h06;
 pkt[345]=8'he3;
 pkt[346]=8'h2f;
 pkt[347]=8'hbf;
 pkt[348]=8'h58;
 pkt[349]=8'hcb;
 pkt[350]=8'h98;
 pkt[351]=8'h69;
 pkt[352]=8'h5d;
 pkt[353]=8'h47;
 pkt[354]=8'hd0;
 pkt[355]=8'h13;
 pkt[356]=8'h3c;
 pkt[357]=8'ha9;
 pkt[358]=8'h67;
 pkt[359]=8'h3f;
 pkt[360]=8'hee;
 pkt[361]=8'h72;
 pkt[362]=8'hd4;
 pkt[363]=8'he6;
 pkt[364]=8'he7;
 pkt[365]=8'hde;
 pkt[366]=8'h0d;
 pkt[367]=8'hcd;
 pkt[368]=8'hca;
 pkt[369]=8'h43;
 pkt[370]=8'hab;
 pkt[371]=8'h43;
 pkt[372]=8'h5a;
 pkt[373]=8'hc0;
 pkt[374]=8'hec;
 pkt[375]=8'he4;
 pkt[376]=8'h5c;
 pkt[377]=8'h00;
 pkt[378]=8'h00;
 pkt[379]=8'h00;
 pkt[380]=8'h00;
 pkt[381]=8'h00;
 pkt[382]=8'h00;
 pkt[383]=8'h00;
 pkt[384]=8'h47;
 pkt[385]=8'h32;
 pkt[386]=8'h35;
 pkt[387]=8'h35;
 pkt[388]=8'h01;
 pkt[389]=8'h00;
 pkt[390]=8'h00;
 pkt[391]=8'h00;
 pkt[392]=8'h00;
 pkt[393]=8'h00;
 pkt[394]=8'h00;
 pkt[395]=8'h11;
 pkt[396]=8'h14;
 pkt[397]=8'hfa;
 pkt[398]=8'h00;
 pkt[399]=8'h00;
 pkt[400]=8'h00;
 pkt[401]=8'h07;
 pkt[402]=8'h00;
 pkt[403]=8'h00;
 pkt[404]=8'h00;
 pkt[405]=8'h6a;
 pkt[406]=8'h00;
 pkt[407]=8'h1e;
 pkt[408]=8'h00;
 pkt[409]=8'h01;
 pkt[410]=8'h86;
 pkt[411]=8'ha0;
 pkt[412]=8'h80;
 pkt[413]=8'h00;
 pkt[414]=8'h00;
 pkt[415]=8'h00;
 pkt[416]=8'h00;
 pkt[417]=8'h00;
 pkt[418]=8'h00;
 pkt[419]=8'h00;
 pkt[420]=8'h00;
 pkt[421]=8'h00;
 pkt[422]=8'h00;
 pkt[423]=8'h00;
 pkt[424]=8'h00;
 pkt[425]=8'h00;
 pkt[426]=8'h00;
 pkt[427]=8'h00;
 pkt[428]=8'h00;
 pkt[429]=8'h00;
 pkt[430]=8'h00;
 pkt[431]=8'h00;
 pkt[432]=8'h00;
 pkt[433]=8'h00;
 pkt[434]=8'h00;
 pkt[435]=8'h00;
 pkt[436]=8'h00;
 pkt[437]=8'h00;
 pkt[438]=8'h00;
 pkt[439]=8'h00;
 pkt[440]=8'h00;
 pkt[441]=8'h00;
 pkt[442]=8'h00;
 pkt[443]=8'h00;
 pkt[444]=8'h00;
 pkt[445]=8'h00;
 pkt[446]=8'h00;
 pkt[447]=8'h00;
 pkt[448]=8'h47;
 pkt[449]=8'h32;
 pkt[450]=8'h35;
 pkt[451]=8'h35;
 pkt[452]=8'h01;
 pkt[453]=8'h01;
 pkt[454]=8'h00;
 pkt[455]=8'h00;
 pkt[456]=8'h00;
 pkt[457]=8'h00;
 pkt[458]=8'h00;
 pkt[459]=8'h2d;
 pkt[460]=8'h00;
 pkt[461]=8'h00;
 pkt[462]=8'h00;
 pkt[463]=8'h00;
 pkt[464]=8'h00;
 pkt[465]=8'h00;
 pkt[466]=8'h00;
 pkt[467]=8'h00;
 pkt[468]=8'h00;
 pkt[469]=8'h00;
 pkt[470]=8'h00;
 pkt[471]=8'h08;
 pkt[472]=8'h8d;
 pkt[473]=8'h05;
 pkt[474]=8'h43;
 pkt[475]=8'hdc;
 pkt[476]=8'h36;
 pkt[477]=8'h50;
 pkt[478]=8'h4e;
 pkt[479]=8'h03;
 pkt[480]=8'h73;
 pkt[481]=8'h7c;
 pkt[482]=8'h8f;
 pkt[483]=8'h6d;
 pkt[484]=8'ha9;
 pkt[485]=8'hfa;
 pkt[486]=8'hb8;
 pkt[487]=8'hdd;
 pkt[488]=8'ha1;
 pkt[489]=8'hd6;
 pkt[490]=8'h19;
 pkt[491]=8'h76;
 pkt[492]=8'h13;
 pkt[493]=8'h40;
 pkt[494]=8'h89;
 pkt[495]=8'h91;
 pkt[496]=8'h52;
 pkt[497]=8'hc7;
 pkt[498]=8'h95;
 pkt[499]=8'hef;
 pkt[500]=8'he4;
 pkt[501]=8'h16;
 pkt[502]=8'h62;
 pkt[503]=8'hef;
 pkt[504]=8'h91;
 pkt[505]=8'h00;
 pkt[506]=8'h00;
 pkt[507]=8'h00;
 pkt[508]=8'h00;
 pkt[509]=8'h00;
 pkt[510]=8'h00;
 pkt[511]=8'h00;
 pkt[512]=8'h47;
 pkt[513]=8'h32;
 pkt[514]=8'h35;
 pkt[515]=8'h35;
 pkt[516]=8'h01;
 pkt[517]=8'h01;
 pkt[518]=8'h00;
 pkt[519]=8'h00;
 pkt[520]=8'h00;
 pkt[521]=8'h00;
 pkt[522]=8'h00;
 pkt[523]=8'h2d;
 pkt[524]=8'h00;
 pkt[525]=8'h00;
 pkt[526]=8'h00;
 pkt[527]=8'h00;
 pkt[528]=8'h00;
 pkt[529]=8'h00;
 pkt[530]=8'h00;
 pkt[531]=8'h00;
 pkt[532]=8'h00;
 pkt[533]=8'h00;
 pkt[534]=8'h02;
 pkt[535]=8'hbc;
 pkt[536]=8'h19;
 pkt[537]=8'h0a;
 pkt[538]=8'hc5;
 pkt[539]=8'hd5;
 pkt[540]=8'hb5;
 pkt[541]=8'h12;
 pkt[542]=8'h21;
 pkt[543]=8'h4e;
 pkt[544]=8'hca;
 pkt[545]=8'h6c;
 pkt[546]=8'hea;
 pkt[547]=8'h96;
 pkt[548]=8'h61;
 pkt[549]=8'h0f;
 pkt[550]=8'h2d;
 pkt[551]=8'hc3;
 pkt[552]=8'h72;
 pkt[553]=8'h9b;
 pkt[554]=8'h4a;
 pkt[555]=8'h71;
 pkt[556]=8'hbf;
 pkt[557]=8'hc2;
 pkt[558]=8'h31;
 pkt[559]=8'he1;
 pkt[560]=8'h5d;
 pkt[561]=8'hce;
 pkt[562]=8'h73;
 pkt[563]=8'he7;
 pkt[564]=8'h58;
 pkt[565]=8'h0c;
 pkt[566]=8'hee;
 pkt[567]=8'h5a;
 pkt[568]=8'h6e;
 pkt[576]=8'h47;
 pkt[577]=8'h32;
 pkt[578]=8'h35;
 pkt[579]=8'h35;
 pkt[580]=8'h01;
 pkt[581]=8'h05;
 pkt[582]=8'h00;
 pkt[583]=8'h00;
 pkt[584]=8'h00;
 pkt[585]=8'h00;
 pkt[586]=8'h00;
 pkt[587]=8'h2d;
 pkt[588]=8'h00;
 pkt[589]=8'h00;
 pkt[590]=8'h00;
 pkt[591]=8'h00;
 pkt[592]=8'h00;
 pkt[593]=8'h00;
 pkt[594]=8'h00;
 pkt[595]=8'h00;
 pkt[596]=8'h00;
 pkt[597]=8'h00;
 pkt[598]=8'h03;
 pkt[599]=8'he8;
 pkt[600]=8'h33;
 pkt[601]=8'h29;
 pkt[602]=8'h83;
 pkt[603]=8'h7d;
 pkt[604]=8'h1c;
 pkt[605]=8'h2b;
 pkt[606]=8'h7a;
 pkt[607]=8'h3a;
 pkt[608]=8'h2a;
 pkt[609]=8'h4e;
 pkt[610]=8'he5;
 pkt[611]=8'h25;
 pkt[612]=8'h5e;
 pkt[613]=8'h7d;
 pkt[614]=8'hb6;
 pkt[615]=8'h3f;
 pkt[616]=8'ha2;
 pkt[617]=8'h05;
 pkt[618]=8'h1b;
 pkt[619]=8'h1e;
 pkt[620]=8'hf1;
 pkt[621]=8'hbb;
 pkt[622]=8'h21;
 pkt[623]=8'hd9;
 pkt[624]=8'ha1;
 pkt[625]=8'h99;
 pkt[626]=8'h07;
 pkt[627]=8'hb0;
 pkt[628]=8'h58;
 pkt[629]=8'h8f;
 pkt[630]=8'he4;
 pkt[631]=8'h14;
 pkt[632]=8'h6a;
 pkt[640]=8'h47;
 pkt[641]=8'h32;
 pkt[642]=8'h35;
 pkt[643]=8'h35;
 pkt[644]=8'h01;
 pkt[645]=8'h01;
 pkt[646]=8'h00;
 pkt[647]=8'h00;
 pkt[648]=8'h00;
 pkt[649]=8'h00;
 pkt[650]=8'h00;
 pkt[651]=8'h2d;
 pkt[652]=8'h00;
 pkt[653]=8'h00;
 pkt[654]=8'h00;
 pkt[655]=8'h00;
 pkt[656]=8'h00;
 pkt[657]=8'h00;
 pkt[658]=8'h00;
 pkt[659]=8'h00;
 pkt[660]=8'h00;
 pkt[661]=8'h00;
 pkt[662]=8'h03;
 pkt[663]=8'h84;
 pkt[664]=8'h58;
 pkt[665]=8'hb9;
 pkt[666]=8'h85;
 pkt[667]=8'h27;
 pkt[668]=8'h68;
 pkt[669]=8'h43;
 pkt[670]=8'hc5;
 pkt[671]=8'hb1;
 pkt[672]=8'he9;
 pkt[673]=8'h73;
 pkt[674]=8'h64;
 pkt[675]=8'ha1;
 pkt[676]=8'h5f;
 pkt[677]=8'h0e;
 pkt[678]=8'he4;
 pkt[679]=8'hfc;
 pkt[680]=8'hb1;
 pkt[681]=8'hd8;
 pkt[682]=8'h13;
 pkt[683]=8'h41;
 pkt[684]=8'hce;
 pkt[685]=8'hbe;
 pkt[686]=8'h0d;
 pkt[687]=8'hbf;
 pkt[688]=8'h8e;
 pkt[689]=8'h0a;
 pkt[690]=8'h64;
 pkt[691]=8'h87;
 pkt[692]=8'h79;
 pkt[693]=8'h07;
 pkt[694]=8'ha5;
 pkt[695]=8'hc6;
 pkt[696]=8'h56;
 end

 task dump;
 begin
   $fwrite(fd,"T %0d %0.3f %0d %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %b %0d %b %b %b %b %0d %b %b %0d %0d %b %b %b %0d %0d %b %0d %b %b %b %b %b %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d\n",cycle,$realtime,scenario,rst_n, dut.pll_lock, dut.u_reset.chain, dut.rst, uart_rx, dut.u_uart.u_rx_sync.chain, uart_tx, tok_present, dut.u_tp.chain, tok_miso, dut.u_miso.chain, tok_sclk, tok_cs_n, tok_mosi, glitch_volt, dut.u_gv.chain, glitch_clk, dut.u_gc.chain, glitch_temp, dut.u_gt.chain, mesh_ok, dut.u_mesh.chain, rx_data, rx_valid, rx_last, dut.u_sol_capture.g_sync3.u_sync.chain, dut.u_sol_capture.strobe_prev, dut.rxd_q, dut.rxl_q, dut.rxv_q, adc_bus, adc_ch, adc_strobe, dut.u_adc_capture.g_sync2.u_sync.chain, dut.u_adc_capture.strobe_prev, dut.adc_bus_q, dut.adc_ch_q, dut.adc_strobe_q, led_n, frozen_o, all_stop_o, zeroize_o, rx_busy, alert_irq, dut.u_top.rt_status, dut.u_top.rt_count, {dut.u_top.rt_sev,dut.u_top.rt_code}, dut.u_top.rt_glitch, dut.u_top.node_addr, dut.u_top.task_id, dut.u_top.task_eff, dut.u_top.now_s, dut.u_top.status, {dut.u_top.gate_pass,3'd0,dut.u_top.gate_qn,dut.u_top.gate_eff,dut.u_top.gate_task,dut.u_top.gate_code}, dut.u_top.gate_dn_cnt, {dut.u_top.env_eff,dut.u_top.env_dst,dut.u_top.env_src,dut.u_top.env_code}, dut.u_top.env_acc, dut.u_top.env_ref, dut.u_top.timebase[31:0], {31'd0,dut.s_tp}, dut.adc_data[5*16 +: 16], dut.adc_data[15*16 +: 16]);
 end endtask

 task mark(input [8*180-1:0] label_text);
 begin
   dump;
   $fwrite(fd,"M %0d %0d %0s\n",cycle,scenario,label_text);
 end endtask

 task chk(input condition,input [8*180-1:0] label_text);
 begin
  if(condition===1'b1) begin pass=pass+1; $fwrite(fd,"C %0d %0d PASS %0s\n",cycle,scenario,label_text); end
  else begin fail=fail+1; $fwrite(fd,"C %0d %0d FAIL %0s\n",cycle,scenario,label_text); $display("FAIL %0s cycle=%0d",label_text,cycle); end
  dump;
 end endtask


 integer env_events=0,aead_events=0;
 always @(posedge clk) begin
   if(dut.u_top.ax_evv) begin
     aead_events=aead_events+1;
     $fwrite(fd,"A %0d %0d %02h\n",cycle,scenario,dut.u_top.ax_evc);
   end
   if(dut.u_top.env_vv) begin
     env_events=env_events+1;
     $fwrite(fd,"E %0d %0d %02h %0d %0d %02h\n",cycle,scenario,dut.u_top.env_code,dut.u_top.env_src,dut.u_top.env_dst,dut.u_top.env_eff);
   end
 end
 task ticks(input integer count);
 begin repeat(count) @(negedge clk); #1; end endtask

 always @(posedge clk) begin
   cycle=cycle+1;
   if(!dut.rst && dut.rxv_q) begin
     sol_count=sol_count+1;
     if(sol_count>expected_count || {dut.rxl_q,dut.rxd_q} !== expected_sol[sol_count-1]) sol_errors=sol_errors+1;
     if(dut.rxl_q) last_count=last_count+1;
   end
   if(!dut.rst && dut.adc_strobe_q) adc_count=adc_count+1;
   #1;
   if(zeroize_o===1'b1) zero_count=zero_count+1;
   if(alert_irq===1'b1) irq_count=irq_count+1;
   #1;
   if(capture) dump;
 end

 reg [7:0] tok_sig[0:4095];
 reg use_sig=0;
 reg [63:0] tok_pin=64'h3230323631323133;
 function [7:0] token_reply(input integer index);
 begin
   if(!use_sig) begin
     if(index==37) token_reply=8'h5A;
     else if(index>=38 && index<=45) token_reply=8'h30+(index-38);
     else if(index==46) token_reply=8'h00;
     else if(index==47) token_reply=8'h01;
     else token_reply=8'h00;
   end else begin
     if(index<37) token_reply=8'h00;
     else if(index==37) token_reply=8'h5A;
     else if(index<=45) token_reply=tok_pin[8*(45-index) +: 8];
     else if(index==46) token_reply=8'h09;
     else if(index==47) token_reply=8'hD0;
     else token_reply=tok_sig[index-48];
   end
 end endfunction

 always @(negedge tok_cs_n) begin
   token_sessions=token_sessions+1;
   token_bits=0; tok_miso=0; last_spi=-1;
 end
 always @(posedge tok_sclk) if(!tok_cs_n) begin
   spi_bits=spi_bits+1;
   if(last_spi>=0 && token_bits%8!=0) begin
     spi_delta=$realtime-last_spi;
     if(spi_delta<249.9 || spi_delta>250.1) spi_errors=spi_errors+1;
   end
   last_spi=$realtime;
   mosi_shift={mosi_shift[6:0],tok_mosi};
   token_bits=token_bits+1;
   if(token_bits==8) first_mosi=mosi_shift;
 end
 always @(negedge tok_sclk) if(!tok_cs_n) begin
   token_byte=token_reply(token_bits/8);
   tok_miso=token_byte[7-(token_bits%8)];
 end
 integer received_token_bytes=0,token_read_errors=0;
 always @(posedge clk) if(!dut.rst && dut.u_top.u_crypto.st==dut.u_top.u_crypto.ST_XH &&
      dut.u_top.u_crypto.x_cnt==dut.u_top.u_crypto.XDIV && dut.u_top.u_crypto.x_bit==7) begin
   #1;
   if(dut.u_top.u_crypto.x_rx !== token_reply(received_token_bytes)) token_read_errors=token_read_errors+1;
   received_token_bytes=received_token_bytes+1;
   if(received_token_bytes>=37 && received_token_bytes<=47)
      $fwrite(fd,"S %0d %0d %02h\n",cycle,received_token_bytes-1,dut.u_top.u_crypto.x_rx);
 end

 task send_byte(input [7:0] b);
 integer z;
 begin
   @(negedge clk); uart_rx=0;
   repeat(CPB) @(negedge clk);
   for(z=0;z<8;z=z+1) begin uart_rx=b[z]; repeat(CPB) @(negedge clk); end
   uart_rx=1;
   repeat(CPB) @(negedge clk);
 end endtask

 task get_byte(output [7:0] b);
 integer z;
 begin
   @(negedge uart_tx);
   #((CPB+6)*20.833334);
   for(z=0;z<8;z=z+1) begin b[z]=uart_tx; #(CPB*20.833334); end
 end endtask

 task bus_write(input [7:0] a,input [31:0] d);
 begin
  fork
   begin send_byte(8'h57);send_byte(a);send_byte(d[31:24]);send_byte(d[23:16]);send_byte(d[15:8]);send_byte(d[7:0]);end
   get_byte(ack);
  join
  $fwrite(fd,"U %0d %0d W %02h %08h %02h\n",cycle,scenario,a,d,ack);
  chk(ack===8'h4B,"UART write acknowledged with K");
 end endtask

 task bus_read(input [7:0] a,output [31:0] d);
 begin
  fork
   begin send_byte(8'h52);send_byte(a);end
   begin get_byte(d[31:24]);get_byte(d[23:16]);get_byte(d[15:8]);get_byte(d[7:0]);end
  join
  $fwrite(fd,"U %0d %0d R %02h %08h 00\n",cycle,scenario,a,d);
 end endtask

 task wait_crypto;
 begin
  ticks(4);
  while(dut.crypto_busy===1'b1) ticks(32);
  ticks(4);
 end endtask

 task stop_clock;
 begin @(negedge clk); #1; clock_run=0; end endtask

 task release_reset;
 reg good;
 reg [3:0] expected;
 begin
  clock_run=1;
  good=1;
  for(n=1;n<=4;n=n+1) begin
    @(posedge clk); #4;
    case(n)
     1: expected=4'b1110;
     2: expected=4'b1100;
     3: expected=4'b1000;
     4: expected=4'b0000;
    endcase
    if(dut.u_reset.chain!==expected || dut.rst!==(n<4)) good=0;
  end
  chk(good,"Reset chain shifts 1111,1110,1100,1000,0000; releases on fourth edge");
  @(negedge clk); #1;
 end endtask

 task send_packet(input integer which,input integer length,input integer expected_code);
 integer x,before_count,before_last,before_env,before_aead,wait_count;
 begin
   before_count=sol_count; before_last=last_count; before_env=env_events; before_aead=aead_events;
   for(x=0;x<length;x=x+1) begin
     @(negedge clk); #1;
     capture=(which==0 && x<1)?1:0;
     rx_data=pkt[which*64+x]; rx_last=(x==length-1); rx_valid=1;
     expected_sol[expected_count]={rx_last,rx_data}; expected_count=expected_count+1;
     if(capture) dump;
     ticks(6);
     @(negedge clk); #1; rx_valid=0; rx_last=0;
     ticks(5);
   end
   capture=0;
   wait_count=0;
   while(env_events==before_env && aead_events==before_aead && wait_count<5000) begin ticks(1);wait_count=wait_count+1;end
   ticks(12);
   chk(wait_count<5000 && env_events==before_env+1,"Sol datagram produces a fresh envelope verdict");
   chk(sol_count-before_count==length && sol_errors==0 && last_count-before_last==1,"Sol datagram bytes and final-byte flag captured exactly once");
   chk(dut.u_top.env_code===expected_code[7:0],"Sol envelope verdict matches expected code");
 end endtask

 task send_adc(input [3:0] channel_id,input [15:0] sample);
 integer before_count;
 reg good;
 begin
   before_count=adc_count; good=1;
   @(negedge clk); #1;
   adc_ch=channel_id;adc_bus=sample;adc_strobe=0;
   ticks(3); capture=1; dump;
   @(negedge clk); #1; adc_strobe=1;
   for(n=1;n<=6;n=n+1) begin
      @(posedge clk); #4;
      if(dut.adc_strobe_q !== (n==3)) good=0;
      if(n==4 && (dut.adc_valid !== (16'd1<<channel_id) || dut.adc_data[channel_id*16 +:16]!==sample)) good=0;
   end
   chk(good && adc_count==before_count+1,"ADC captures on third edge and demultiplexes on fourth edge, once per strobe");
   @(negedge clk); #1; adc_strobe=0;
   ticks(5);capture=0;
 end endtask

 task submit_task(input [7:0] id,input [7:0] effects,input [7:0] expected_code,input [8*180-1:0] label_text);
 begin
   bus_write(8'h08,id);
   bus_write(8'h09,effects);
   bus_write(8'h0E,1);
   ticks(20);
   bus_read(8'h0F,word);
   chk(word[7:0]===expected_code && word[31]===0 && word[15:8]===id,label_text);
 end endtask

 initial begin
   fd=$fopen("build_sim/raw_trace.txt","w");
   if(!$value$plusargs("ROOT=%s",root)) root="..";
   force dut.pll_lock=1'b0;
   force dut.lfsr=128'h0123456789abcdef0011223344556677;
   #1; mark("Power applied with rst_n low and PLL unlocked");
   ticks(3);
   chk(dut.rst===1 && dut.u_reset.chain===4'hF,"Power-on reset holds rst_sync at 1111");
   capture=1;
   @(negedge clk); #1; rst_n=1;
   ticks(3);
   chk(dut.rst===1 && dut.u_reset.chain===4'hF,"Reset remains asserted while PLL is unlocked");
   stop_clock;
   release dut.pll_lock; #2;
   mark("PLL lock asserted while core clock is stopped");
   #40;
   chk(dut.rst===1 && dut.pll_lock===1,"PLL lock alone does not release reset without clock edges");
   release_reset;
   ticks(3);capture=0;
   stop_clock; #2; rst_n=0; #2;
   mark("Asynchronous rst_n assertion with stopped clock");
   chk(dut.rst===1 && dut.u_reset.chain===4'hF,"rst_n asserts reset asynchronously without a clock edge");
   #20;rst_n=1;#2;
   capture=1;
   release_reset;
   capture=0;
   ticks(4);
   stop_clock; #2;force dut.pll_lock=0;#2;
   mark("Asynchronous PLL loss");
   chk(dut.rst===1 && dut.u_reset.chain===4'hF,"PLL loss asserts reset asynchronously");
   #20;release dut.pll_lock;#2;
   capture=1;release_reset;capture=0;
   ticks(4);
   chk(tok_cs_n===1 && tok_sclk===0 && led_n[6:1]===6'h3F,"Idle SPI and inactive status LEDs 1-6 after reset");

   scenario=2;
   mark("Provisioning simulated board with public test-only provisioning fixtures");
   $sformat(fn,"%0s/tb/vec/op/keystore.hex",root);
   $readmemh(fn,keys);
   $sformat(fn,"%0s/tb/vec/op/prov_sig.hex",root);
   $readmemh(fn,sig);
   for(i=0;i<864;i=i+1) dut.u_top.u_crypto.cram[i]=keys[i];
   for(i=0;i<1296;i=i+1) dut.u_top.u_crypto.cram[13'h800+i]=sig[i];
   bus_write(8'h65,1296);
   bus_write(8'h60,1);
   wait_crypto;
   chk(dut.u_top.cr_result===0 && dut.sealed===1 && led_n[1]===0,"Signed test provisioning seals key store and turns on LED 1");
   $display("Sealed at cycle %0d",cycle);

   bus_write(8'h60,2);wait_crypto;
   chk(dut.u_top.cr_result===2 && token_sessions==0,"Operator session refused with no token inserted");
   @(negedge clk);#1;capture=1;tok_present=1;
   @(posedge clk);#4;chk(dut.u_tp.chain===3'b001 && !dut.s_tp,"Token insertion reaches FF1");
   @(posedge clk);#4;chk(dut.u_tp.chain===3'b011 && !dut.s_tp,"Token insertion reaches FF2");
   @(posedge clk);#4;chk(dut.u_tp.chain===3'b111 && dut.s_tp,"Token insertion reaches FF3");
   ticks(2);capture=0;
   bus_read(8'h05,word);chk(word[0]===1 && word[1]===1,"UART OPER reports inserted token and sealed key store");

   bus_write(8'h64,5);
   bus_write(8'h65,2);
   bus_write(8'h60,2);
   fork
     begin
       @(negedge tok_cs_n);
       repeat(38*8-1) @(posedge tok_sclk);
       #3;capture=1;mark("SPI mode-0 read of token status and following response");
       repeat(18) @(posedge tok_sclk);
       #3;capture=0;
     end
   join_none
   ticks(4);
   while(dut.crypto_busy===1'b1) begin
      if(received_token_bytes>=45) begin
         if(capture==0 && !spi_tail) begin spi_tail=1;capture=1;end
      end
      ticks(1);
   end
   capture=0;
   ticks(3);
   chk(token_sessions==1 && spi_bits==48*8,"UART-initiated operator session completes 48 SPI bytes");
   chk(first_mosi===8'hA5,"SPI MOSI starts with operator request byte A5");
   chk(spi_errors==0,"SPI rising edges within each byte are 250 ns apart (4 MHz)");
   chk(received_token_bytes==48 && token_read_errors==0,"All 48 SPI bytes received correctly through 3-FF MISO synchronizer");
   chk(dut.u_top.cr_result===7 && !dut.u_top.cfg_unlock,"Deliberate signature-length mismatch ends short token session without unlocking");
   chk(tok_cs_n===1 && tok_sclk===0,"SPI returns to mode-0 idle levels");

   scenario=3;
   mark("UART host register read and write");
   @(negedge clk);#1;
   rx_data=0;
   capture=1;
   uart_rx=0;
   @(posedge clk);#4;chk(dut.u_uart.u_rx_sync.chain===2'b10 && dut.uart_rx_sync===1,"UART falling edge reaches FF1 only");
   @(posedge clk);#4;chk(dut.u_uart.u_rx_sync.chain===2'b00 && dut.uart_rx_sync===0,"UART falling edge reaches FF2");
   ticks(2);
   @(negedge clk);uart_rx=1;ticks(5);capture=0;
   bus_read(8'h00,word);chk(word===32'h47323535,"UART read 0x00 ID = 0x47323535");
   bus_read(8'h01,word);chk(word===32'h00020000,"UART read 0x01 VERSION = 0x00020000");
   bus_write(8'h55,100000);
   bus_read(8'h55,word);chk(word===100000,"UART write and read back 0x55 NOW_S = 100000");
   bus_write(8'h08,32'h0000002A);
   bus_read(8'h08,word);chk(word===32'h2A,"UART write and read back 0x08 TASK_ID = 42");
   chk(led_n[7]===0,"LED 7 indicates UART activity");
   @(negedge clk);#1;dut.alive=24'h7FFFFE;
   ticks(3);
   chk(led_n[0]===0,"Heartbeat LED 0 turns on when alive bit 23 is set (counter advanced by test fixture)");
   mark("UART register transactions complete");

   scenario=4;
   mark("Sol Lattice datagram reception");
   @(negedge clk);#1;rx_data=8'hEE;rx_last=1;
   ticks(6);
   chk(sol_count==0 && dut.rxd_q===0,"Sol data without rx_valid is not captured");
   @(negedge clk);#1;rx_data=0;rx_last=0;
   send_packet(0,57,8'h00);
   mark("Authenticated Science-band datagram accepted");
   send_packet(1,57,8'h15);
   mark("Sol 0 source refused");
   send_packet(2,57,8'h16);
   mark("Sol 0 destination refused");
   send_packet(3,57,8'h1D);
   mark("Law 0 datagram refused");
   send_packet(4,57,8'h1D);
   mark("Law 1 datagram refused");
   send_packet(5,57,8'h20);
   mark("Datagram without Eight Laws declaration refused");
   send_packet(6,29,8'h14);
   mark("Plaintext datagram refused because AEAD is required");
   send_packet(7,57,8'h02);
   mark("Datagram for another node not delivered");
   @(negedge clk);#1;
   before_replay=dut.u_top.u_aead_rx.nonce_refused_cnt;

   bus_write(8'h02,0);
   bus_read(8'h02,word);chk(word===250,"NODE write of Sol 0 refused; node remains 250");
   bus_write(8'h02,256);
   bus_read(8'h02,word);chk(word===250 && dut.u_top.cfg_refused,"NODE write of Act 256 refused; node remains 250");

   submit_task(8'd1,8'h80,8'h09,"Declared observation task requires operator approval");
   submit_task(8'd3,8'h81,8'h01,"Eight Laws gate denies Law 0 task");
   submit_task(8'd3,8'h80,8'h03,"Eight Laws gate retains final denial");
   submit_task(8'd4,8'h82,8'h02,"Eight Laws gate denies Law 1 task");
   submit_task(8'd5,8'h00,8'h07,"Eight Laws gate denies undeclared task");
   bus_read(8'h51,word);chk(word===1,"Exactly one authenticated datagram accepted");
   chk(dut.u_top.gate_pc_cnt===0,"No unapproved task granted by Eight Laws gate");

   scenario=5;
   mark("ADC channel sampling");
   send_adc(4'd5,16'hBEEF);
   send_adc(4'd15,16'h1234);
   @(negedge clk);#1;adc_bus=16'hFFFF;adc_ch=5;adc_strobe=0;
   ticks(6);
   chk(adc_count==2 && dut.adc_data[5*16+:16]===16'hBEEF && dut.adc_data[15*16+:16]===16'h1234,"ADC channels retain samples when bus changes without strobe");
   mark("ADC samples stored on channels 5 and 15");


   scenario=7;
   mark("P1 UART timeout recovery");
   send_byte(8'h52);
   ticks(12*(32+12));
   chk(dut.u_uart.cs===3'd0,"Truncated UART read frame times out and parser returns to idle");
   bus_read(8'h00,word);chk(word===32'h47323535,"UART ID read succeeds after timeout recovery without reset");
   bus_write(8'h55,32'd100000);
   bus_read(8'h55,word);chk(word===32'd100000,"UART NOW_S write and read succeed after timeout recovery");

   scenario=8;
   mark("P1 result 6 mid-SPI operator token hot-pull abort");
   bus_read(8'h6A,word);
   $sformat(fn,"%0s/tb/vec/op/op_c%0d_m00000005.hex",root,word+1);
   $readmemh(fn,tok_sig,0,2511);
   use_sig=1;
   bus_write(8'h64,5);
   bus_write(8'h65,2512);
   bus_write(8'h60,2);
   @(negedge tok_cs_n);
   repeat(150) @(posedge tok_sclk);
   @(negedge clk); #1; capture=1; tok_present=0;
   mark("Operator token hot-pulled during SPI session");
   wait_crypto;
   ticks(8); capture=0;
   bus_read(8'h61,word);
   chk(word[0]===0 && word[7:4]===4'd6,"Hot-pulled operator session records result 6 abort");
   chk(dut.u_top.cfg_unlock===1'b0,"Hot-pulled operator session does not grant cfg_unlock");
   chk(tok_cs_n===1'b1 && tok_sclk===1'b0,"SPI released after hot-pull");
   @(negedge clk); #1; tok_present=1; ticks(8);
   bus_read(8'h6A,word);
   $sformat(fn,"%0s/tb/vec/op/op_c%0d_m00000005.hex",root,word+1);
   $readmemh(fn,tok_sig,0,2511);
   bus_write(8'h64,5);
   bus_write(8'h65,2512);
   bus_write(8'h60,2);
   wait_crypto;
   bus_read(8'h61,word);
   chk(word[7:4]===4'd0 && dut.u_top.cfg_unlock===1'b1,"Fresh signed operator session after reinsertion succeeds");

   scenario=9;
   mark("P1 Node 255 Science, Law 1 plant life, flag-bit-2 All-Stop");
   send_packet(8,57,8'h00);
   chk(dut.u_top.env_src===8'd255,"Node 255 Science source accepted as a normal node");
   submit_task(8'd40,8'hC0,8'h02,"Law 1 plant-life task denied final (E_PLANT_LIFE bit 6)");
   submit_task(8'd40,8'h80,8'h03,"Law 1 plant-life denial stays latched on clean retry");
   send_packet(10,57,8'h1D);
   mark("Law 1 plant-life datagram refused");
   send_packet(9,57,8'h01);
   chk(all_stop_o===1'b1,"Flag bit 2 All-Stop datagram asserts all_stop");
   @(negedge clk); #1; rst_n=0; tok_present=0; ticks(4);
   @(negedge clk); #1; rst_n=1;
   release_reset;
   chk(all_stop_o===1'b0 && dut.sealed===1'b0,"Reset clears All-Stop before reprovisioning");
   $sformat(fn,"%0s/tb/vec/op/keystore.hex",root);
   $readmemh(fn,keys);
   $sformat(fn,"%0s/tb/vec/op/prov_sig.hex",root);
   $readmemh(fn,sig);
   for(i=0;i<864;i=i+1) dut.u_top.u_crypto.cram[i]=keys[i];
   for(i=0;i<1296;i=i+1) dut.u_top.u_crypto.cram[13'h800+i]=sig[i];
   bus_write(8'h65,1296);
   bus_write(8'h60,1);
   wait_crypto;
   chk(dut.sealed===1'b1,"Reprovisioning after P1 scenarios seals key store again");
   bus_write(8'h55,100000);

   scenario=6;
   mark("Voltage glitch injection");
   @(negedge clk);#1;capture=1;glitch_volt=1;
   @(posedge clk);#4;chk(dut.u_gv.chain===3'b001 && !frozen_o,"Voltage glitch FF1; board not yet frozen");
   @(posedge clk);#4;chk(dut.u_gv.chain===3'b011 && !frozen_o,"Voltage glitch FF2; board not yet frozen");
   @(posedge clk);#4;chk(dut.u_gv.chain===3'b111 && !frozen_o,"Voltage glitch reaches FF3");
   @(posedge clk);#4;chk(frozen_o===1 && led_n[3]===0,"Voltage glitch freezes board and turns on LED 3");
   ticks(5);
   chk(dut.u_top.rt_status[1]===1 && dut.u_top.rt_count===1 && alert_irq===0 && irq_count>0,"Voltage alert recorded and alert interrupt pulsed");
   @(negedge clk);#1;glitch_volt=0;ticks(5);capture=0;
   chk(frozen_o===1 && led_n[3]===0 && !all_stop_o,"Freeze remains latched after voltage glitch clears");
   bus_write(8'h04,2);ticks(3);
   chk(frozen_o===1,"Host CTRL write cannot clear latched freeze");
   submit_task(8'd8,8'h80,8'h0B,"Frozen Eight Laws gate refuses task");

   @(negedge clk);#1;capture=1;glitch_clk=1;
   ticks(9);@(negedge clk);#1;glitch_clk=0;ticks(5);
   chk(dut.u_top.rt_status[2]===1,"Clock glitch recorded through 3-FF synchronizer");
   @(negedge clk);#1;glitch_temp=1;
   ticks(9);@(negedge clk);#1;glitch_temp=0;ticks(5);
   chk(dut.u_top.rt_status[3]===1 && dut.u_top.rt_glitch===3 && !all_stop_o,"Temperature glitch recorded; three glitches do not yet trigger all-stop");
   capture=0;

   @(negedge clk);#1;capture=1;mesh_ok=0;
   @(posedge clk);#4;chk(dut.u_mesh.chain===3'b110 && !all_stop_o,"Mesh drop reaches FF1");
   @(posedge clk);#4;chk(dut.u_mesh.chain===3'b100 && !all_stop_o,"Mesh drop reaches FF2");
   @(posedge clk);#4;chk(dut.u_mesh.chain===3'b000 && !all_stop_o,"Mesh drop reaches FF3");
   @(posedge clk);#4;chk(frozen_o && all_stop_o && zeroize_o && !led_n[3] && !led_n[4],"Mesh break triggers freeze, all-stop and zeroize");
   ticks(5);
   chk(led_n[5]===0 && dut.u_top.rt_status[4]===1 && zero_count==1,"Mesh alert recorded and zeroize LED 5 latched");
   @(negedge clk);#1;mesh_ok=1;ticks(5);capture=0;
   chk(all_stop_o && frozen_o && led_n[4]===0 && led_n[5]===0,"All-stop and zeroize indication remain latched after mesh restoration");
   wait_crypto;
   bus_read(8'h28,word);chk(word===32'h001E,"UART RT_STATUS contains voltage, clock, temperature and mesh alerts");
   chk(dut.u_top.cr_zv && dut.u_top.cr_zd && !dut.sealed,"Mesh break zeroizes key store and verifies the wipe");
   mark("Simulation complete");
   $fwrite(fd,"END %0d %0d %0d\n",cycle,pass,fail);
   $fclose(fd);
   $display("RESULT tb_virtual_board_trace pass=%0d fail=%0d cycles=%0d",pass,fail,cycle);
   $finish;
 end

 initial begin
   #200000000;
   $display("TIMEOUT result pass=%0d fail=%0d",pass,fail);
   $finish;
 end
endmodule
