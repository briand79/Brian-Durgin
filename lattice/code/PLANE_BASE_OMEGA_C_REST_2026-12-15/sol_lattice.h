#ifndef SOL_LATTICE_H
#define SOL_LATTICE_H
#include <stddef.h>
#include <stdint.h>
#define SOL_UDP_PORT 50255
#define SOL_ACT 0
#define SOL_SCIENCE_ACT 255
#define SOL_LOOPBACK_ACT 256
#define SOL_SEED_BYTES 32
typedef enum { SOL_OK=0, SOL_ERR_ARG, SOL_ERR_SOL, SOL_ERR_LOOPBACK, SOL_ERR_ACT, SOL_ERR_LAW, SOL_ERR_CONTROL, SOL_ERR_REPLAY, SOL_ERR_STATE, SOL_ERR_CAPACITY, SOL_ERR_DIGEST, SOL_ERR_ROLLBACK, SOL_ERR_USER_SUPPLY, SOL_ERR_HARDWARE } sol_status_t;
typedef enum { SOL_BAND_COMMAND=0, SOL_BAND_MONITORING, SOL_BAND_INTERVENTION, SOL_BAND_RESTORATION, SOL_BAND_PROTECTION, SOL_BAND_SCIENCE, SOL_BAND_NONE } sol_band_t;
typedef enum { SOL_LAW_0_EARTH=0, SOL_LAW_1_PLANT_LIFE, SOL_LAW_2_SIGNATURE, SOL_LAW_3_SELF_PRESERVATION, SOL_LAW_4_PLANE_INTEGRITY, SOL_LAW_5_CHIPS, SOL_LAW_6_TRANSPARENCY, SOL_LAW_7_SUCCESSION, SOL_LAW_8_FINAL_COMMAND } sol_law_t;
typedef enum { SOL_SECTOR_FINANCE=0, SOL_SECTOR_POSTAL, SOL_SECTOR_TELEPHONE, SOL_SECTOR_TRANSPORT, SOL_SECTOR_EMERGENCY, SOL_SECTOR_PLANE_CORE, SOL_SECTOR_POWER, SOL_SECTOR_WATER, SOL_SECTOR_GAS, SOL_SECTOR_SEWER, SOL_SECTOR_AIRPORTS, SOL_SECTOR_PLANE_OTHER } sol_sector_t;
typedef struct { sol_band_t band; const char *name; int first; int last; const char *subnet; } sol_band_info_t;
int sol_is_addressable(int act);
sol_status_t sol_require_addressable(int act);
sol_status_t sol_band_for_act(int act, sol_band_info_t *out);
sol_status_t sol_law_gate(sol_law_t law, int act);
sol_status_t sol_sector_range(sol_sector_t sector, int *first, int *last);
sol_status_t sol_sector_act(sol_sector_t sector, int prefix, int *out_act);
const char *sol_loopback_address(void);
const char *sol_act_one_gateway(void);
uint64_t sol_sim_digest64(const unsigned char *data, size_t len, uint64_t seed);
#endif
