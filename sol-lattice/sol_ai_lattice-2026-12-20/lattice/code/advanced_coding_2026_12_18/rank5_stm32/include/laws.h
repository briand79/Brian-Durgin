#ifndef LAWS_H
#define LAWS_H

#include "firmware_types.h"

#define FW_LAW_FLAG_HARM_EARTH_OR_HUMANS (1u << 0)
#define FW_LAW_FLAG_HARM_PLANT_ANIMAL_ENV (1u << 1)
#define FW_LAW_FLAG_UNSIGNED_ORDER (1u << 2)
#define FW_LAW_FLAG_SELF_PRESERVATION_OVERRIDE (1u << 3)
#define FW_LAW_FLAG_INFORMATION_TAMPER (1u << 4)
#define FW_LAW_FLAG_HIDDEN_ACTION (1u << 5)

fw_status_t fw_laws_evaluate(uint32_t action_flags);

#endif
