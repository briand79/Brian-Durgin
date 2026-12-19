#include "board_fixes.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
int main(void){uint8_t dst[6]={1,2,3,4,5,6},src[6]={6,5,4,3,2,1},out[1600];assert(bf_eth_build(out,sizeof out,dst,src,0x0800,(uint8_t*)"abc",3)==17);uint8_t a[4]={192,168,8,2},b[4]={192,168,8,1};int n=bf_ipv4_udp_build(out,sizeof out,a,b,50255,50255,(uint8_t*)"hello",5);assert(n==33);assert(bf_checksum(out,20)==0);uint8_t h[16];bf_wg_header(h,7,9);assert(h[0]==4&&h[4]==7&&h[8]==9);uint64_t high=0,win[32]={0};assert(bf_replay_accept(&high,win,0));assert(!bf_replay_accept(&high,win,0));assert(bf_replay_accept(&high,win,10));assert(bf_replay_accept(&high,win,5));assert(!bf_replay_accept(&high,win,5));assert(bf_ccid_build(out,sizeof out,0x6f,0,1,(uint8_t*)"apdu",4)==14);int m=bf_se050_frame(out,sizeof out,(uint8_t*)"cmd",3);const uint8_t*p;size_t pl;assert(bf_se050_parse(out,(size_t)m,&p,&pl)==0&&pl==3);out[2]^=1;assert(bf_se050_parse(out,(size_t)m,&p,&pl)<0);puts("BOARD_FIXES_C_PASS");return 0;}
