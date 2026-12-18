#include "laws.h"

fw_status_t fw_laws_evaluate(uint32_t action_flags)
{
    const uint32_t denied = FW_LAW_FLAG_HARM_EARTH_OR_HUMANS |
                            FW_LAW_FLAG_HARM_PLANT_ANIMAL_ENV |
                            FW_LAW_FLAG_UNSIGNED_ORDER |
                            FW_LAW_FLAG_SELF_PRESERVATION_OVERRIDE |
                            FW_LAW_FLAG_INFORMATION_TAMPER |
                            FW_LAW_FLAG_HIDDEN_ACTION;
    const uint32_t known = denied;

    if ((action_flags & ~known) != 0u) {
        return FW_ERR_INVALID;
    }
    if ((action_flags & denied) != 0u) {
        return FW_ERR_LAW;
    }
    return FW_OK;
}
