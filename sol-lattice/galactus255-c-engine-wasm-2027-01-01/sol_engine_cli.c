/*
 * sol_engine_cli.c - native command driver for sol_engine_bridge.c.
 * Reads one command per line on stdin, prints one result line per command.
 * Used by equivalence_test.js to run the identical case list against the
 * native build and the WebAssembly build and diff every verdict.
 *
 * Commands:
 *   init <act>                                   -> status
 *   addr <act>                                   -> status
 *   law <law> <act>                              -> status
 *   band <act>                                   -> status band first last
 *   quorum <mask>                                -> status count
 *   qcheck <approvals> <total>                   -> status
 *   law7 <congress> <approvals> <total> <usb>     -> status
 *   admit <dst> <law> <nonce> <aead> <mldsa> <payload>
 *                                                -> status index taghex16
 *   count                                        -> n
 *   verify                                       -> 0|1
 *   head                                         -> hex16
 *   entry <i>                                    -> src dst law prevhex16 digesthex16
 *   tamper <i>                                   -> rc
 *   digest <seedhex16> <payload>                 -> hex16
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

int soleng_init(int node_act);
int soleng_require_addressable(int act);
int soleng_law_gate(int law,int act);
int soleng_band_for_act(int act);
int soleng_band(void);
int soleng_band_first(void);
int soleng_band_last(void);
int soleng_quorum_count(unsigned int mask);
int soleng_quorum_mask(unsigned int mask);
int soleng_quorum_check(int approvals,int total);
int soleng_law7_succession(int c,int a,int t,int u);
int soleng_envelope_admit(int dst,int law,unsigned long nonce,int aead,int mldsa,int payload_len);
long soleng_last_index(void);
uint64_t soleng_last_tag(void);
int soleng_ledger_count(void);
uint64_t soleng_ledger_head(void);
int soleng_ledger_verify(void);
int soleng_entry_src(int i);
int soleng_entry_dst(int i);
int soleng_entry_law(int i);
uint64_t soleng_entry_prev(int i);
uint64_t soleng_entry_digest(int i);
int soleng_ledger_tamper(int i);
uint64_t soleng_digest64(int len,unsigned int lo,unsigned int hi);
unsigned char *soleng_scratch(void);
int soleng_scratch_cap(void);

static void hex16(uint64_t v,char *out){ snprintf(out,17,"%016llx",(unsigned long long)v); }

int main(void){
 char line[2048]; char cmd[32];
 while(fgets(line,sizeof(line),stdin)!=NULL){
  if(sscanf(line,"%31s",cmd)!=1){ continue; }
  if(strcmp(cmd,"init")==0){ int a; sscanf(line,"%*s %d",&a); printf("%d\n",soleng_init(a)); }
  else if(strcmp(cmd,"addr")==0){ int a; sscanf(line,"%*s %d",&a); printf("%d\n",soleng_require_addressable(a)); }
  else if(strcmp(cmd,"law")==0){ int l,a; sscanf(line,"%*s %d %d",&l,&a); printf("%d\n",soleng_law_gate(l,a)); }
  else if(strcmp(cmd,"band")==0){ int a,st; sscanf(line,"%*s %d",&a); st=soleng_band_for_act(a); printf("%d %d %d %d\n",st,soleng_band(),soleng_band_first(),soleng_band_last()); }
  else if(strcmp(cmd,"quorum")==0){ unsigned m; sscanf(line,"%*s %u",&m); printf("%d %d\n",soleng_quorum_mask(m),soleng_quorum_count(m)); }
  else if(strcmp(cmd,"qcheck")==0){ int a,t; sscanf(line,"%*s %d %d",&a,&t); printf("%d\n",soleng_quorum_check(a,t)); }
  else if(strcmp(cmd,"law7")==0){ int c,a,t,u; sscanf(line,"%*s %d %d %d %d",&c,&a,&t,&u); printf("%d\n",soleng_law7_succession(c,a,t,u)); }
  else if(strcmp(cmd,"admit")==0){
   int dst,law,aead,mldsa; unsigned long nonce; char payload[512]; char tag[17]; int st;
   sscanf(line,"%*s %d %d %lu %d %d %511s",&dst,&law,&nonce,&aead,&mldsa,payload);
   { size_t n=strlen(payload); if((int)n>soleng_scratch_cap()) n=(size_t)soleng_scratch_cap();
     memcpy(soleng_scratch(),payload,n);
     st=soleng_envelope_admit(dst,law,nonce,aead,mldsa,(int)n); }
   hex16(soleng_last_tag(),tag);
   printf("%d %ld %s\n",st,soleng_last_index(),tag);
  }
  else if(strcmp(cmd,"count")==0){ printf("%d\n",soleng_ledger_count()); }
  else if(strcmp(cmd,"verify")==0){ printf("%d\n",soleng_ledger_verify()); }
  else if(strcmp(cmd,"head")==0){ char h[17]; hex16(soleng_ledger_head(),h); printf("%s\n",h); }
  else if(strcmp(cmd,"entry")==0){ int i; char p[17],d[17]; sscanf(line,"%*s %d",&i);
   hex16(soleng_entry_prev(i),p); hex16(soleng_entry_digest(i),d);
   printf("%d %d %d %s %s\n",soleng_entry_src(i),soleng_entry_dst(i),soleng_entry_law(i),p,d); }
  else if(strcmp(cmd,"tamper")==0){ int i; sscanf(line,"%*s %d",&i); printf("%d\n",soleng_ledger_tamper(i)); }
  else if(strcmp(cmd,"digest")==0){ char seedhex[32]; char payload[512]; char out[17]; uint64_t seed; size_t n;
   sscanf(line,"%*s %31s %511s",seedhex,payload); seed=strtoull(seedhex,NULL,16);
   n=strlen(payload); memcpy(soleng_scratch(),payload,n);
   hex16(soleng_digest64((int)n,(unsigned int)(seed&0xffffffffu),(unsigned int)(seed>>32)),out);
   printf("%s\n",out); }
  else { printf("BADCMD\n"); }
  fflush(stdout);
 }
 return 0;
}
