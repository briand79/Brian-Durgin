/* C Omega Simulator OS - operator command console.
   Design by Brian Joseph Durgin.
   This console drives the Plane Base Omega C implementation of record
   (sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/
   PLANE_BASE_OMEGA_C_REST_2026-12-15) through its own functions.
   It re-implements none of that logic. The C package is a read-only
   input: this file only calls its published interface.
   Simulation / dry-run only: no board, no real keys, nothing flashed. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sol_bottom_layers.h"
#include "sol_os_net_zero_barrier.h"
#include "sol_hw_trust.h"
#include "sol_plane_base_omega.h"

#define CONSOLE_ACT 1
#define MAX_PAYLOAD 240

static const char *const NODE_NAMES[16] = {
 "",
 "Ecology 1", "Ecology 2", "Ecology 3",
 "Engineering 1", "Engineering 2",
 "Indigenous Steward 1", "Indigenous Steward 2",
 "Agriculture 1", "Agriculture 2",
 "Ethics", "At-Large",
 "All-Stop Authority", "Ledger Anchor", "Cage Watch", "Succession Watch"
};
static const char *const LAW_NAMES[9] = {
 "Earth", "Plant Life", "Signature", "Self-Preservation",
 "Plane Integrity", "Chips", "Transparency", "Succession", "Final Command"
};
static const char *const SECTOR_NAMES[12] = {
 "finance", "postal", "telephone", "transport", "emergency", "plane core",
 "power", "water", "gas", "sewer", "airports", "plane other"
};
typedef struct {
 FILE *out;
 int trace;
 int booted;
 sol_plane_base_t base;
 sol_firmware_t fw;
 sol_ledger_t ledger;
 sol_driver_registry_t reg;
 sol_driver_t *net;
 sol_os_t os;
 sol_hw_trust_t trust;
 unsigned long next_nonce;
 int seal_tamper;   /* modeled AEAD channel state: 0 intact, 1 tampered */
 int sign_state;    /* modeled ML-DSA-87 verdict: 0 valid, 1 missing, 2 invalid */
 sol_envelope_t last_env;
 unsigned char last_payload[MAX_PAYLOAD];
 int have_last;
 int vote_open;
 char vote_topic[128];
 int votes[16];     /* nodes 1..15: -1 none, 0 no, 1 yes */
} console_t;

static const char *status_name(sol_status_t st){
 switch(st){
  case SOL_OK: return "SOL_OK";
  case SOL_ERR_ARG: return "SOL_ERR_ARG";
  case SOL_ERR_SOL: return "SOL_ERR_SOL";
  case SOL_ERR_LOOPBACK: return "SOL_ERR_LOOPBACK";
  case SOL_ERR_ACT: return "SOL_ERR_ACT";
  case SOL_ERR_LAW: return "SOL_ERR_LAW";
  case SOL_ERR_CONTROL: return "SOL_ERR_CONTROL";
  case SOL_ERR_REPLAY: return "SOL_ERR_REPLAY";
  case SOL_ERR_STATE: return "SOL_ERR_STATE";
  case SOL_ERR_CAPACITY: return "SOL_ERR_CAPACITY";
  case SOL_ERR_DIGEST: return "SOL_ERR_DIGEST";
  case SOL_ERR_ROLLBACK: return "SOL_ERR_ROLLBACK";
  case SOL_ERR_USER_SUPPLY: return "SOL_ERR_USER_SUPPLY";
  case SOL_ERR_HARDWARE: return "SOL_ERR_HARDWARE";
 }
 return "SOL_STATUS_UNKNOWN";
}
static const char *status_reason(sol_status_t st){
 switch(st){
  case SOL_OK: return "accepted";
  case SOL_ERR_ARG: return "bad or missing argument";
  case SOL_ERR_SOL: return "Act 0 is Sol, the anchor: never routable, never a destination";
  case SOL_ERR_LOOPBACK: return "Act 256 is the loopback: local self-test only, never routed";
  case SOL_ERR_ACT: return "act outside the addressable range 1-255";
  case SOL_ERR_LAW: return "the Eight Laws gate refused it (law does not cover this act or action)";
  case SOL_ERR_CONTROL: return "control or SCADA is not permitted on this path (observation only)";
  case SOL_ERR_REPLAY: return "replay protection: this nonce was already used";
  case SOL_ERR_STATE: return "the system is not in a state that allows this";
  case SOL_ERR_CAPACITY: return "capacity reached";
  case SOL_ERR_DIGEST: return "digest mismatch: the record does not verify";
  case SOL_ERR_ROLLBACK: return "version rollback refused";
  case SOL_ERR_USER_SUPPLY: return "keys are user-supply (hardware-born on the operator's own key): none exist in simulation";
  case SOL_ERR_HARDWARE: return "needs real hardware, which simulation does not have";
 }
 return "unknown refusal";
}
static void trc(console_t *c, const char *fn, sol_status_t st){
 if(c->trace) fprintf(c->out, "  [c] %s -> %s\n", fn, status_name(st));
}
static void trc_val(console_t *c, const char *fn, const char *val){
 if(c->trace) fprintf(c->out, "  [c] %s -> %s\n", fn, val);
}
static void refused(console_t *c, const char *what, sol_status_t st){
 fprintf(c->out, "REFUSED %s: %s (%s)\n", what, status_reason(st), status_name(st));
}

static int boot_core(console_t *c){
 sol_boot_image_t img;
 sol_bootloader_t bl;
 sol_status_t st;
 const unsigned char img_payload[] = "plane-omega-prime-c-omega-simulator-os";
 memset(&bl, 0, sizeof(bl));
 memset(&c->reg, 0, sizeof(c->reg));
 c->net = NULL;
 fprintf(c->out, "boot: making boot image (sol_boot_image_make)\n");
 st = sol_boot_image_make(&img, "comega-simulator-os", 1, CONSOLE_ACT, img_payload, sizeof(img_payload) - 1);
 trc(c, "sol_boot_image_make", st);
 if(st != SOL_OK){ refused(c, "boot image", st); return 0; }
 st = sol_bootloader_verify_real(&bl, &img);
 trc(c, "sol_bootloader_verify_real", st);
 fprintf(c->out, "boot: real boot path refuses in simulation: %s (the boot signature is user-supply; no hardware-born key exists here)\n", status_name(st));
 st = sol_bootloader_boot_simulation(&bl, &img);
 trc(c, "sol_bootloader_boot_simulation", st);
 if(st != SOL_OK){ refused(c, "simulation boot", st); return 0; }
 fprintf(c->out, "boot: booted version %d at act %d (simulation boot)\n", bl.booted_version, bl.booted_act);
 st = sol_ledger_init(&c->ledger, SOL_MAX_LEDGER);
 trc(c, "sol_ledger_init", st);
 if(st != SOL_OK){ refused(c, "ledger init", st); return 0; }
 st = sol_driver_registry_add(&c->reg, "udp50255", SOL_DRIVER_NETWORK_UDP, CONSOLE_ACT, &c->net);
 trc(c, "sol_driver_registry_add", st);
 if(st != SOL_OK){ refused(c, "network driver", st); return 0; }
 st = sol_os_init(&c->os, CONSOLE_ACT, &c->ledger, c->net);
 trc(c, "sol_os_init", st);
 if(st != SOL_OK){ refused(c, "os init", st); return 0; }
 st = sol_firmware_init(&c->fw, CONSOLE_ACT);
 trc(c, "sol_firmware_init", st);
 if(st != SOL_OK){ refused(c, "firmware init", st); return 0; }
 st = sol_firmware_start(&c->fw);
 trc(c, "sol_firmware_start", st);
 if(st != SOL_OK){ refused(c, "firmware start", st); return 0; }
 st = sol_plane_base_init(&c->base);
 trc(c, "sol_plane_base_init", st);
 if(st != SOL_OK){ refused(c, "plane base init", st); return 0; }
 sol_hw_trust_init_user_supply(&c->trust);
 trc_val(c, "sol_hw_trust_init_user_supply", "key_user_supply=1 (no real keys in simulation)");
 st = sol_os_register_task(&c->os, "operator-console", 1, SOL_LAW_6_TRANSPARENCY);
 trc(c, "sol_os_register_task(operator-console@1)", st);
 st = sol_os_register_task(&c->os, "all-stop-authority", 12, SOL_LAW_8_FINAL_COMMAND);
 trc(c, "sol_os_register_task(all-stop-authority@12)", st);
 st = sol_os_register_task(&c->os, "ledger-anchor", 13, SOL_LAW_6_TRANSPARENCY);
 trc(c, "sol_os_register_task(ledger-anchor@13)", st);
 c->next_nonce = 1;
 c->seal_tamper = 0;
 c->sign_state = 0;
 c->have_last = 0;
 c->vote_open = 0;
 c->booted = 1;
 fprintf(c->out, "boot: core running at act %d (gateway %s), UDP port %d, firmware RUNNING\n",
         CONSOLE_ACT, sol_act_one_gateway(), SOL_UDP_PORT);
 trc_val(c, "sol_act_one_gateway", sol_act_one_gateway());
 return 1;
}

static void print_banner(console_t *c){
 fprintf(c->out, "================================================================\n");
 fprintf(c->out, " C OMEGA SIMULATOR OS - Plane Omega Prime\n");
 fprintf(c->out, " Operator command console for the SOL Lattice (C implementation)\n");
 fprintf(c->out, " SIMULATION MODE: host-side simulation / dry-run only.\n");
 fprintf(c->out, " No board, no real keys, nothing flashed. This program runs on\n");
 fprintf(c->out, " top of Windows, Mac or Linux and operates the simulated\n");
 fprintf(c->out, " lattice; it is not a bootable replacement for the computer's\n");
 fprintf(c->out, " own OS, and it commands the model, not hardware.\n");
 fprintf(c->out, "================================================================\n");
}

static void cmd_help(console_t *c){
 fprintf(c->out,
 "commands:\n"
 "  help                      this list\n"
 "  status                    plane base, firmware, ledger and driver state\n"
 "  bands                     the six act bands with ranges and subnets\n"
 "  nodes                     Command band nodes 1-15, named\n"
 "  sectors                   the C implementation's sector table with act ranges\n"
 "  laws                      the Eight Laws as the C implementation names them\n"
 "  gate <law 0-8> <act>      run the Eight Laws gate on an act\n"
 "  send <act> <law> [nonce=N] <text>\n"
 "                            compose and dispatch a datagram (both-required:\n"
 "                            AEAD seal verdict AND ML-DSA-87 verdict, both modeled)\n"
 "  seal ok|tampered          set the modeled AEAD channel state\n"
 "  sign valid|missing|invalid  set the modeled ML-DSA-87 verdict\n"
 "  channel                   show the modeled channel state\n"
 "  verify                    verify the ledger chain and the last datagram tag\n"
 "  vote open <topic>         open a 7-of-11 quorum vote\n"
 "  vote cast <node 1-15> yes|no   record a seat's vote (12-15 do not vote)\n"
 "  vote close                tally through sol_hw_quorum_check and record it\n"
 "  vote status               show the open vote\n"
 "  ledger [n]                read back the hash-chained ledger\n"
 "  keys                      key state: what the real signing path says\n"
 "  succession <approvals>    run the Law 7 succession gate\n"
 "  allstop                   all-stop the plane base and the firmware\n"
 "  zeroize                   zeroize the firmware\n"
 "  boot                      reboot the simulated core (ledger resets)\n"
 "  simulators                the bundled simulator pages and how to open them\n"
 "  trace on|off              show or hide the [c] C-function trace\n"
 "  selftest                  run the built-in scripted self-test\n"
 "  quit                      leave the console\n");
}

static void cmd_status(console_t *c){
 static const char *const fw_names[] = { "OFF", "RUNNING", "STOPPED", "ZEROIZED" };
 sol_status_t st;
 fprintf(c->out, "plane base: all_stop=%d zeroized=%d calm_ticks=%lu\n",
         c->base.all_stop, c->base.zeroized, c->base.calm_ticks);
 fprintf(c->out, "firmware: act %d state %s slot %c watchdog_ticks=%lu all_stop=%d zeroized=%d\n",
         c->fw.act, fw_names[c->fw.state], c->fw.slot, c->fw.watchdog_ticks, c->fw.all_stop, c->fw.zeroized);
 fprintf(c->out, "os: act %d, tasks registered %lu, nonces seen %lu, next nonce %lu\n",
         c->os.act, (unsigned long)c->os.task_count, (unsigned long)c->os.seen_count, c->next_nonce);
 fprintf(c->out, "ledger: entries %lu of %lu, head 0x%016llx\n",
         (unsigned long)c->ledger.count, (unsigned long)c->ledger.capacity,
         (unsigned long long)c->ledger.head);
 fprintf(c->out, "network driver: %s port %d, datagrams sent (simulation) %lu\n",
         c->net ? c->net->name : "(none)", c->net ? c->net->port : 0,
         c->net ? c->net->sent_simulation : 0UL);
 fprintf(c->out, "channel (modeled): AEAD seal %s, ML-DSA-87 verdict %s\n",
         c->seal_tamper ? "TAMPERED" : "intact",
         c->sign_state == 0 ? "valid" : (c->sign_state == 1 ? "missing" : "invalid"));
 st = sol_hw_quorum_check(SOL_QUORUM_REQUIRED, SOL_QUORUM_TOTAL);
 trc(c, "sol_hw_quorum_check(7,11)", st);
 fprintf(c->out, "quorum rule: %d of %d required (sol_hw_quorum_check)\n", SOL_QUORUM_REQUIRED, SOL_QUORUM_TOTAL);
}

static void cmd_bands(console_t *c){
 static const int probe[6] = { 1, 16, 96, 166, 216, 246 };
 int i;
 for(i = 0; i < 6; i++){
  sol_band_info_t info;
  sol_status_t st = sol_band_for_act(probe[i], &info);
  trc(c, "sol_band_for_act", st);
  if(st == SOL_OK)
   fprintf(c->out, "band %-12s acts %3d-%3d subnet %s\n", info.name, info.first, info.last, info.subnet);
 }
 fprintf(c->out, "act 0: Sol, the anchor (never routable). act 256: loopback %s (local self-test only). act 1 gateway: %s\n",
         sol_loopback_address(), sol_act_one_gateway());
 trc_val(c, "sol_loopback_address", sol_loopback_address());
 trc_val(c, "sol_act_one_gateway", sol_act_one_gateway());
}

static void cmd_nodes(console_t *c){
 int n;
 fprintf(c->out, "Command band nodes 1-15 (band: command, subnet 192.168.8.0/24):\n");
 for(n = 1; n <= 15; n++){
  sol_band_info_t info;
  sol_status_t st = sol_band_for_act(n, &info);
  if(n == 1 || n == 15) trc(c, "sol_band_for_act", st);
  if(n <= 11)
   fprintf(c->out, "  node %2d  %-20s quorum seat %d of 11 (votes)\n", n, NODE_NAMES[n], n);
  else
   fprintf(c->out, "  node %2d  %-20s Command post (non-voting)\n", n, NODE_NAMES[n]);
 }
}

static void cmd_sectors(console_t *c){
 int s;
 fprintf(c->out, "sectors of the C implementation (sol_sector_range):\n");
 for(s = 0; s < 12; s++){
  int first = 0, last = 0;
  sol_status_t st = sol_sector_range((sol_sector_t)s, &first, &last);
  if(s == 0 || s == 11) trc(c, "sol_sector_range", st);
  if(st == SOL_OK){
   sol_band_info_t info;
   sol_status_t bst = sol_band_for_act(first, &info);
   fprintf(c->out, "  %-12s acts %3d-%3d (band %s)\n", SECTOR_NAMES[s], first, last,
           bst == SOL_OK ? info.name : "?");
  }
 }
 fprintf(c->out, "note: these are the sector ranges inside the C package's own sector\n"
                 "table; the simulator pages carry Brian's 15 named service sectors.\n");
}

static void cmd_laws(console_t *c){
 int l;
 for(l = 0; l <= 8; l++)
  fprintf(c->out, "  Law %d  %s\n", l, LAW_NAMES[l]);
 fprintf(c->out, "Law 8 path of record: 8 -> 255 (Science) -> 256 (Loopback) -> 0 (Sol).\n");
}

static void cmd_gate(console_t *c, int law, int act){
 sol_status_t st = sol_law_gate((sol_law_t)law, act);
 trc(c, "sol_law_gate", st);
 if(st == SOL_OK)
  fprintf(c->out, "gate OPEN: Law %d (%s) covers act %d\n", law, LAW_NAMES[law], act);
 else
  refused(c, "gate", st);
}

static void cmd_send(console_t *c, int dst, int law, unsigned long nonce, const char *text){
 sol_envelope_t env;
 sol_status_t st;
 size_t len, idx = 0, i;
 unsigned char received[MAX_PAYLOAD];
 uint64_t retag;
 int aead_ok, mldsa_ok;
 if(c->base.all_stop){
  fprintf(c->out, "REFUSED send: all-stop is active on the plane base; reboot to run again\n");
  return;
 }
 if(c->fw.state != SOL_FW_RUNNING){
  fprintf(c->out, "REFUSED send: firmware is not RUNNING (all-stop or zeroize state); reboot to run again\n");
  return;
 }
 len = strlen(text);
 if(len == 0 || len >= MAX_PAYLOAD){
  fprintf(c->out, "REFUSED send: payload empty or too long\n");
  return;
 }
 st = sol_os_make_envelope_simulation(&c->os, dst, (sol_law_t)law,
                                      (const unsigned char *)text, len, nonce, &env);
 trc(c, "sol_os_make_envelope_simulation", st);
 if(st != SOL_OK){ refused(c, "send (envelope)", st); return; }
 fprintf(c->out, "envelope: act %d -> act %d, Law %d (%s), port %d, nonce %lu, simulation tag 0x%016llx, key user-supply: %s\n",
         env.source_act, env.destination_act, law, LAW_NAMES[law], env.port, env.nonce,
         (unsigned long long)env.simulation_tag, env.key_user_supply ? "yes" : "no");
 /* Modeled AEAD verdict: the seal is checked by recomputing the envelope
    tag with the C implementation's own digest over the received bytes.
    If the channel state is tampered, one received byte differs. */
 memcpy(received, text, len);
 if(c->seal_tamper && len > 0) received[0] = (unsigned char)(received[0] ^ 0xFF);
 retag = sol_sim_digest64(received, len,
                          (uint64_t)env.nonce ^ ((uint64_t)env.source_act << 8) ^ (uint64_t)env.destination_act);
 trc_val(c, "sol_sim_digest64 (AEAD seal check, modeled)", retag == env.simulation_tag ? "tag match" : "tag mismatch");
 aead_ok = (retag == env.simulation_tag);
 fprintf(c->out, "AEAD verdict (modeled simulation step): %s\n",
         aead_ok ? "PASS - seal verifies against the envelope tag" : "FAIL - seal does not verify (tampered in transit)");
 /* Modeled ML-DSA-87 verdict: no real ML-DSA-87 cryptography runs here;
    real signing refuses with SOL_ERR_USER_SUPPLY (see the keys command). */
 mldsa_ok = (c->sign_state == 0);
 fprintf(c->out, "ML-DSA-87 verdict (modeled simulation step, no real ML-DSA-87 cryptography): %s\n",
         c->sign_state == 0 ? "PASS - signature valid" :
         c->sign_state == 1 ? "FAIL - no signature presented" : "FAIL - signature did not verify");
 if(!aead_ok || !mldsa_ok){
  fprintf(c->out, "REFUSED send: both-required rule (Brian Durgin ruling, 2026-12-31): a datagram is admitted only if BOTH the AEAD seal AND the ML-DSA-87 signature verify; neither alone admits it. Failed: %s%s%s. The datagram was not dispatched and nothing was ledgered.\n",
          !aead_ok ? "AEAD" : "", (!aead_ok && !mldsa_ok) ? " and " : "", !mldsa_ok ? "ML-DSA-87" : "");
  return;
 }
 st = sol_os_dispatch_simulation(&c->os, &env, &idx);
 trc(c, "sol_os_dispatch_simulation", st);
 if(st != SOL_OK){ refused(c, "send (dispatch)", st); return; }
 memcpy(c->last_payload, text, len);
 c->last_payload[len] = 0;
 c->last_env = env;
 c->have_last = 1;
 fprintf(c->out, "delivered: ledger entry %lu, ledger head 0x%016llx\n",
         (unsigned long)idx, (unsigned long long)c->ledger.head);
 (void)i;
}

static void cmd_verify(console_t *c){
 int ok = sol_ledger_verify(&c->ledger);
 trc_val(c, "sol_ledger_verify", ok ? "1 (chain OK)" : "0 (chain BROKEN)");
 fprintf(c->out, "ledger chain verify: %s (%lu entries)\n", ok ? "OK" : "BROKEN", (unsigned long)c->ledger.count);
 if(c->have_last){
  uint64_t retag = sol_sim_digest64(c->last_payload, strlen((const char *)c->last_payload),
                                    (uint64_t)c->last_env.nonce ^ ((uint64_t)c->last_env.source_act << 8) ^ (uint64_t)c->last_env.destination_act);
  trc_val(c, "sol_sim_digest64 (last datagram tag)", retag == c->last_env.simulation_tag ? "tag match" : "tag mismatch");
  fprintf(c->out, "last datagram tag: %s (act %d -> act %d, nonce %lu)\n",
          retag == c->last_env.simulation_tag ? "match" : "MISMATCH",
          c->last_env.source_act, c->last_env.destination_act, c->last_env.nonce);
 } else {
  fprintf(c->out, "last datagram tag: none sent yet this boot\n");
 }
}

static void cmd_ledger(console_t *c, long limit){
 size_t i, n = c->ledger.count;
 if(limit >= 0 && (size_t)limit < n) n = (size_t)limit;
 if(c->ledger.count == 0){ fprintf(c->out, "ledger is empty this boot\n"); return; }
 for(i = 0; i < n; i++){
  const sol_ledger_entry_t *e = &c->ledger.entries[i];
  fprintf(c->out, "  #%lu act %d -> act %d, Law %d (%s), port %d, prev 0x%016llx, digest 0x%016llx\n",
          (unsigned long)i, e->source_act, e->destination_act, e->law,
          (e->law >= 0 && e->law <= 8) ? LAW_NAMES[e->law] : "?", e->port,
          (unsigned long long)e->previous, (unsigned long long)e->digest);
 }
 if(n < c->ledger.count) fprintf(c->out, "  ... %lu more\n", (unsigned long)(c->ledger.count - n));
 cmd_verify(c);
}

static void cmd_keys(console_t *c){
 static const unsigned char msg[] = "comega-console-key-check";
 sol_status_t st;
 int ready = sol_hw_trust_key_ready(&c->trust);
 trc_val(c, "sol_hw_trust_key_ready", ready ? "1" : "0");
 fprintf(c->out, "keys: user-supply = %d, public key length = %lu (ML-DSA-87 needs %d bytes born on hardware)\n",
         c->trust.key_user_supply, (unsigned long)c->trust.public_key_len, SOL_ML_DSA_87_PUBLIC_KEY_BYTES);
 st = sol_hw_validate_seed((const unsigned char *)"0123456789abcdef0123456789abcdef", SOL_SEED_BYTES);
 trc(c, "sol_hw_validate_seed(32 bytes)", st);
 fprintf(c->out, "seed format check (32 bytes): %s - a seed of the right size is well-formed; real key material is hardware-born and user-supplied, never created here\n", status_name(st));
 st = sol_hw_sign_real(&c->trust, msg, sizeof(msg) - 1);
 trc(c, "sol_hw_sign_real", st);
 refused(c, "real ML-DSA-87 signing", st);
 st = sol_hw_seal_real(&c->trust, msg, sizeof(msg) - 1);
 trc(c, "sol_hw_seal_real", st);
 refused(c, "real AEAD sealing", st);
 fprintf(c->out, "that refusal is the honest boundary: in simulation the console uses the modeled verdicts (see the send command); real cryptography waits for hardware-born keys\n");
}

static void cmd_vote_open(console_t *c, const char *topic){
 int n;
 for(n = 0; n < 16; n++) c->votes[n] = -1;
 strncpy(c->vote_topic, topic, sizeof(c->vote_topic) - 1);
 c->vote_topic[sizeof(c->vote_topic) - 1] = 0;
 c->vote_open = 1;
 fprintf(c->out, "vote open: \"%s\" - 7 of 11 quorum seats must approve\n", c->vote_topic);
}
static void cmd_vote_cast(console_t *c, int node, int yes){
 if(!c->vote_open){ fprintf(c->out, "REFUSED vote cast: no vote is open (vote open <topic> first)\n"); return; }
 if(node < 1 || node > 15){ fprintf(c->out, "REFUSED vote cast: node %d is not a Command band node (1-15)\n", node); return; }
 if(node > 11){
  fprintf(c->out, "REFUSED vote cast: node %d (%s) is a non-voting Command post; only the 11 quorum seats vote\n", node, NODE_NAMES[node]);
  return;
 }
 c->votes[node] = yes;
 fprintf(c->out, "vote recorded: node %d (%s) = %s\n", node, NODE_NAMES[node], yes ? "yes" : "no");
}
static void cmd_vote_status(console_t *c){
 int n, yes = 0, cast = 0;
 if(!c->vote_open){ fprintf(c->out, "no vote is open\n"); return; }
 fprintf(c->out, "vote \"%s\":\n", c->vote_topic);
 for(n = 1; n <= 11; n++){
  if(c->votes[n] >= 0){ cast++; if(c->votes[n]) yes++; }
  fprintf(c->out, "  node %2d  %-20s %s\n", n, NODE_NAMES[n],
          c->votes[n] < 0 ? "not cast" : (c->votes[n] ? "yes" : "no"));
 }
 fprintf(c->out, "  approvals so far: %d of 11 (%d cast), 7 required\n", yes, cast);
}
static void cmd_vote_close(console_t *c){
 int n, yes = 0;
 sol_status_t st;
 size_t idx = 0;
 if(!c->vote_open){ fprintf(c->out, "REFUSED vote close: no vote is open\n"); return; }
 for(n = 1; n <= 11; n++) if(c->votes[n] == 1) yes++;
 st = sol_hw_quorum_check(yes, SOL_QUORUM_TOTAL);
 trc(c, "sol_hw_quorum_check", st);
 if(st == SOL_OK){
  fprintf(c->out, "vote CARRIED: %d of 11 approvals (7 required) - \"%s\"\n", yes, c->vote_topic);
 } else {
  fprintf(c->out, "vote REFUSED: %d of 11 approvals, 7 required - \"%s\" does not carry (%s)\n", yes, c->vote_topic, status_name(st));
 }
 st = sol_ledger_append(&c->ledger, c->os.act, 1, SOL_LAW_6_TRANSPARENCY, 0, 0, &idx);
 trc(c, "sol_ledger_append (vote record, Law 6 Transparency)", st);
 if(st == SOL_OK) fprintf(c->out, "recorded in the ledger at entry %lu (Law 6, Transparency)\n", (unsigned long)idx);
 c->vote_open = 0;
}

static void cmd_succession(console_t *c, int approvals){
 sol_status_t st = sol_law7_succession_gate(0, approvals, SOL_QUORUM_TOTAL, 0);
 trc(c, "sol_law7_succession_gate", st);
 refused(c, "Law 7 succession", st);
 fprintf(c->out, "succession needs Congress authorization and the USB steward present; neither exists in simulation, so the gate refuses before the quorum count is even reached\n");
}

static void cmd_allstop(console_t *c){
 sol_status_t st = sol_plane_all_stop(&c->base);
 trc(c, "sol_plane_all_stop", st);
 if(st != SOL_OK){ refused(c, "all-stop", st); return; }
 st = sol_firmware_all_stop(&c->fw);
 trc(c, "sol_firmware_all_stop", st);
 if(st != SOL_OK){ refused(c, "all-stop (firmware)", st); return; }
 fprintf(c->out, "ALL-STOP: plane base all_stop=%d zeroized=%d; firmware state STOPPED. Sends now refuse. Boot to run again.\n",
         c->base.all_stop, c->base.zeroized);
}
static void cmd_zeroize(console_t *c){
 sol_status_t st = sol_firmware_zeroize(&c->fw);
 trc(c, "sol_firmware_zeroize", st);
 if(st != SOL_OK){ refused(c, "zeroize", st); return; }
 fprintf(c->out, "ZEROIZED: firmware state ZEROIZED, zeroized=%d. Key material and state are wiped in the model; boot to run again.\n", c->fw.zeroized);
 st = sol_firmware_start(&c->fw);
 trc(c, "sol_firmware_start (after zeroize)", st);
 refused(c, "firmware restart after zeroize", st);
}

static void cmd_simulators(console_t *c){
 fprintf(c->out,
 "bundled simulator pages (in this package, simulators/ folder):\n"
 "  simulators/sol-lattice-offline-simulator.html   the SOL Lattice Offline Simulator (the operator simulator)\n"
 "  simulators/laptop-scenario.html                 the laptop scenario simulator\n"
 "  simulators/phone-simulator-omega-prime.html     the phone simulator (Sol Lattice AI Omega Prime Phone Simulator)\n"
 "open any file in a browser; they run offline from the downloaded\n"
 "files, no server and no install. Live copies:\n"
 "  https://briand79.github.io/Brian-Durgin/                              (SOL Lattice Offline Simulator)\n"
 "  https://briand79.github.io/Brian-Durgin/laptop-scenario.html           (laptop scenario simulator)\n"
 "  https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html  (phone simulator)\n");
}

/* ---------------- command dispatch ---------------- */

static int dispatch(console_t *c, char *line){
 char *p = line, *cmd, *rest;
 while(*p == ' ' || *p == '\t') p++;
 if(*p == 0) return 1;
 cmd = p;
 while(*p && *p != ' ' && *p != '\t' && *p != '\n' && *p != '\r') p++;
 if(*p){ *p = 0; rest = p + 1; } else rest = p;
 while(*rest == ' ' || *rest == '\t') rest++;
 { size_t L = strlen(rest); while(L && (rest[L-1] == '\n' || rest[L-1] == '\r')) rest[--L] = 0; }

 if(strcmp(cmd, "quit") == 0 || strcmp(cmd, "exit") == 0) return 0;
 if(strcmp(cmd, "help") == 0){ cmd_help(c); return 1; }
 if(strcmp(cmd, "status") == 0){ cmd_status(c); return 1; }
 if(strcmp(cmd, "bands") == 0){ cmd_bands(c); return 1; }
 if(strcmp(cmd, "nodes") == 0){ cmd_nodes(c); return 1; }
 if(strcmp(cmd, "sectors") == 0){ cmd_sectors(c); return 1; }
 if(strcmp(cmd, "laws") == 0){ cmd_laws(c); return 1; }
 if(strcmp(cmd, "ledger") == 0){ cmd_ledger(c, *rest ? atol(rest) : -1); return 1; }
 if(strcmp(cmd, "verify") == 0){ cmd_verify(c); return 1; }
 if(strcmp(cmd, "keys") == 0){ cmd_keys(c); return 1; }
 if(strcmp(cmd, "allstop") == 0){ cmd_allstop(c); return 1; }
 if(strcmp(cmd, "zeroize") == 0){ cmd_zeroize(c); return 1; }
 if(strcmp(cmd, "simulators") == 0){ cmd_simulators(c); return 1; }
 if(strcmp(cmd, "boot") == 0){ boot_core(c); return 1; }
 if(strcmp(cmd, "trace") == 0){
  c->trace = (strcmp(rest, "on") == 0);
  fprintf(c->out, "trace %s\n", c->trace ? "on" : "off");
  return 1;
 }
 if(strcmp(cmd, "seal") == 0){
  if(strcmp(rest, "tampered") == 0) c->seal_tamper = 1;
  else if(strcmp(rest, "ok") == 0) c->seal_tamper = 0;
  else { fprintf(c->out, "usage: seal ok|tampered\n"); return 1; }
  fprintf(c->out, "modeled AEAD channel state: seal %s\n", c->seal_tamper ? "TAMPERED" : "intact");
  return 1;
 }
 if(strcmp(cmd, "sign") == 0){
  if(strcmp(rest, "valid") == 0) c->sign_state = 0;
  else if(strcmp(rest, "missing") == 0) c->sign_state = 1;
  else if(strcmp(rest, "invalid") == 0) c->sign_state = 2;
  else { fprintf(c->out, "usage: sign valid|missing|invalid\n"); return 1; }
  fprintf(c->out, "modeled ML-DSA-87 verdict: %s\n", rest);
  return 1;
 }
 if(strcmp(cmd, "channel") == 0){
  fprintf(c->out, "channel (modeled): AEAD seal %s, ML-DSA-87 verdict %s\n",
          c->seal_tamper ? "TAMPERED" : "intact",
          c->sign_state == 0 ? "valid" : (c->sign_state == 1 ? "missing" : "invalid"));
  return 1;
 }
 if(strcmp(cmd, "gate") == 0){
  int law, act;
  if(sscanf(rest, "%d %d", &law, &act) == 2 && law >= 0 && law <= 8) cmd_gate(c, law, act);
  else fprintf(c->out, "usage: gate <law 0-8> <act>\n");
  return 1;
 }
 if(strcmp(cmd, "succession") == 0){
  int approvals;
  if(sscanf(rest, "%d", &approvals) == 1) cmd_succession(c, approvals);
  else fprintf(c->out, "usage: succession <approvals>\n");
  return 1;
 }
 if(strcmp(cmd, "send") == 0){
  int dst, law; char *q = rest, *tok;
  unsigned long nonce = 0;
  dst = (int)strtol(q, &tok, 10);
  if(tok == q){ fprintf(c->out, "usage: send <act> <law> [nonce=N] <text>\n"); return 1; }
  q = tok;
  law = (int)strtol(q, &tok, 10);
  if(tok == q){ fprintf(c->out, "usage: send <act> <law> [nonce=N] <text>\n"); return 1; }
  q = tok;
  while(*q == ' ' || *q == '\t') q++;
  if(strncmp(q, "nonce=", 6) == 0){
   nonce = strtoul(q + 6, &tok, 10);
   q = tok;
   while(*q == ' ' || *q == '\t') q++;
  } else {
   nonce = c->next_nonce++;
  }
  if(nonce == c->next_nonce) c->next_nonce = nonce + 1;
  if(*q == 0){ fprintf(c->out, "usage: send <act> <law> [nonce=N] <text>\n"); return 1; }
  cmd_send(c, dst, law, nonce, q);
  return 1;
 }
 if(strcmp(cmd, "vote") == 0){
  char sub[32]; int consumed = 0;
  if(sscanf(rest, "%31s %n", sub, &consumed) >= 1){
   char *args = rest + consumed;
   if(strcmp(sub, "open") == 0){ cmd_vote_open(c, args); return 1; }
   if(strcmp(sub, "status") == 0){ cmd_vote_status(c); return 1; }
   if(strcmp(sub, "close") == 0){ cmd_vote_close(c); return 1; }
   if(strcmp(sub, "cast") == 0){
    int node; char yn[8];
    if(sscanf(args, "%d %7s", &node, yn) == 2 && (strcmp(yn, "yes") == 0 || strcmp(yn, "no") == 0)){
     cmd_vote_cast(c, node, strcmp(yn, "yes") == 0);
     return 1;
    }
    fprintf(c->out, "usage: vote cast <node 1-15> yes|no\n");
    return 1;
   }
  }
  fprintf(c->out, "usage: vote open <topic> | vote cast <node> yes|no | vote close | vote status\n");
  return 1;
 }
 if(strcmp(cmd, "selftest") == 0){
  extern int run_selftest(console_t *c);
  return run_selftest(c);
 }
 fprintf(c->out, "unknown command \"%s\" - type help\n", cmd);
 return 1;
}

/* ---------------- scripted self-test ---------------- */

typedef struct { const char *command; const char *expect; } step_t;
static const step_t SELFTEST[] = {
 { "status", "firmware: act 1 state RUNNING" },
 { "bands", "band command      acts   1- 15" },
 { "bands", "act 256: loopback 127.0.0.1" },
 { "nodes", "Ecology 1" },
 { "nodes", "Indigenous Steward 2" },
 { "nodes", "Succession Watch" },
 { "nodes", "non-voting" },
 { "sectors", "power        acts 176-183" },
 { "laws", "Law 8  Final Command" },
 { "gate 2 100", "gate OPEN: Law 2 (Signature) covers act 100" },
 { "gate 2 0", "Act 0 is Sol" },
 { "gate 2 256", "loopback" },
 { "send 100 2 nonce=7 hello lattice", "delivered: ledger entry 0" },
 { "send 100 2 nonce=7 hello again", "SOL_ERR_REPLAY" },
 { "seal tampered", "seal TAMPERED" },
 { "send 100 2 nonce=8 aead only attempt", "REFUSED send: both-required rule" },
 { "send 100 2 nonce=9 aead only attempt", "ML-DSA-87 verdict (modeled simulation step, no real ML-DSA-87 cryptography): PASS" },
 { "seal ok", "seal intact" },
 { "sign missing", "verdict: missing" },
 { "send 100 2 nonce=10 signature only attempt", "REFUSED send: both-required rule" },
 { "sign invalid", "verdict: invalid" },
 { "send 100 2 nonce=11 bad signature attempt", "FAIL - signature did not verify" },
 { "sign valid", "verdict: valid" },
 { "send 0 2 nonce=12 to sol", "SOL_ERR_SOL" },
 { "send 256 2 nonce=13 to loopback", "SOL_ERR_LOOPBACK" },
 { "send 300 2 nonce=14 nowhere", "SOL_ERR_ACT" },
 { "vote open test motion one", "vote open" },
 { "vote cast 13 yes", "non-voting Command post" },
 { "vote cast 1 yes", "Ecology 1" },
 { "vote cast 2 yes", "yes" },
 { "vote cast 3 yes", "yes" },
 { "vote cast 4 yes", "yes" },
 { "vote cast 5 yes", "yes" },
 { "vote cast 6 yes", "yes" },
 { "vote close", "vote REFUSED: 6 of 11 approvals" },
 { "vote open test motion two", "vote open" },
 { "vote cast 1 yes", "yes" },
 { "vote cast 2 yes", "yes" },
 { "vote cast 3 yes", "yes" },
 { "vote cast 4 yes", "yes" },
 { "vote cast 5 yes", "yes" },
 { "vote cast 6 yes", "yes" },
 { "vote cast 7 yes", "Indigenous Steward 2" },
 { "vote close", "vote CARRIED: 7 of 11 approvals" },
 { "vote status", "recorded in the ledger at entry 2" },
 { "keys", "sol_hw_sign_real -> SOL_ERR_USER_SUPPLY" },
 { "succession 11", "sol_law7_succession_gate -> SOL_ERR_USER_SUPPLY" },
 { "ledger", "chain verify: OK" },
 { "verify", "last datagram tag: match" },
 { "send 100 2 nonce=15 after votes", "delivered" },
 { "allstop", "sol_plane_all_stop -> SOL_OK" },
 { "send 100 2 nonce=16 while stopped", "REFUSED send: all-stop is active" },
 { "zeroize", "sol_firmware_zeroize -> SOL_OK" },
 { "status", "state ZEROIZED" },
 { "boot", "firmware RUNNING" },
 { "send 100 2 nonce=1 fresh boot send", "delivered: ledger entry 0" },
 { "simulators", "phone-simulator-omega-prime.html" },
 { "channel", "ML-DSA-87 verdict valid" },
 { NULL, NULL }
};

int run_selftest(console_t *c){
 FILE *tmp = tmpfile();
 console_t t;
 char *buf;
 long size;
 int checks = 0, failures = 0;
 size_t i;
 const char *cursor;
 if(tmp == NULL){ fprintf(c->out, "SELFTEST FAIL: tmpfile unavailable\n"); return 1; }
 memset(&t, 0, sizeof(t));
 t.out = tmp;
 t.trace = 1;
 print_banner(&t);
 if(!boot_core(&t)){ fprintf(c->out, "SELFTEST FAIL: boot failed\n"); fclose(tmp); return 1; }
 for(i = 0; SELFTEST[i].command != NULL; i++){
  char line[512];
  strncpy(line, SELFTEST[i].command, sizeof(line) - 1);
  line[sizeof(line) - 1] = 0;
  fprintf(tmp, "comega> %s\n", SELFTEST[i].command);
  dispatch(&t, line);
 }
 fflush(tmp);
 size = ftell(tmp);
 rewind(tmp);
 buf = (char *)malloc((size_t)size + 1);
 if(buf == NULL){ fclose(tmp); fprintf(c->out, "SELFTEST FAIL: out of memory\n"); return 1; }
 if(size > 0 && fread(buf, 1, (size_t)size, tmp) != (size_t)size){ free(buf); fclose(tmp); fprintf(c->out, "SELFTEST FAIL: readback\n"); return 1; }
 buf[size] = 0;
 fclose(tmp);
 cursor = buf;
 for(i = 0; SELFTEST[i].command != NULL; i++){
  const char *hit;
  checks++;
  hit = strstr(cursor, SELFTEST[i].expect);
  if(hit == NULL){
   failures++;
   fprintf(c->out, "SELFTEST FAIL step %lu: command \"%s\" expected \"%s\"\n",
           (unsigned long)(i + 1), SELFTEST[i].command, SELFTEST[i].expect);
  } else {
   cursor = hit + strlen(SELFTEST[i].expect);
  }
 }
 /* the C entry points the run must have reached, by name */
 {
  static const char *const reached[] = {
   "sol_boot_image_make", "sol_bootloader_boot_simulation", "sol_ledger_init",
   "sol_os_init", "sol_firmware_start", "sol_plane_base_init",
   "sol_band_for_act", "sol_sector_range", "sol_law_gate",
   "sol_os_make_envelope_simulation", "sol_os_dispatch_simulation",
   "sol_sim_digest64", "sol_hw_quorum_check", "sol_ledger_append",
   "sol_ledger_verify", "sol_hw_sign_real", "sol_hw_seal_real",
   "sol_law7_succession_gate", "sol_plane_all_stop", "sol_firmware_all_stop",
   "sol_firmware_zeroize", NULL
  };
  int k;
  for(k = 0; reached[k] != NULL; k++){
   checks++;
   if(strstr(buf, reached[k]) == NULL){
    failures++;
    fprintf(c->out, "SELFTEST FAIL: C entry point never reached: %s\n", reached[k]);
   }
  }
 }
 free(buf);
 if(failures == 0) fprintf(c->out, "SELFTEST PASS checks=%d\n", checks);
 else fprintf(c->out, "SELFTEST FAIL checks=%d failures=%d\n", checks, failures);
 return failures == 0;
}

int main(int argc, char **argv){
 console_t c;
 char line[512];
 memset(&c, 0, sizeof(c));
 c.out = stdout;
 c.trace = 1;
 print_banner(&c);
 if(!boot_core(&c)){ fprintf(stderr, "boot failed\n"); return 1; }
 if(argc > 1 && strcmp(argv[1], "--selftest") == 0){
  int ok = run_selftest(&c);
  return ok ? 0 : 1;
 }
 fprintf(stdout, "type help for commands, quit to leave\n");
 for(;;){
  fprintf(stdout, "comega> ");
  fflush(stdout);
  if(fgets(line, sizeof(line), stdin) == NULL) break;
  if(!dispatch(&c, line)) break;
 }
 return 0;
}
