#include "zeroize.h"

void fw_zeroize(void *ptr, size_t len)
{
    volatile uint8_t *bytes = (volatile uint8_t *)ptr;
    size_t i;

    if (ptr == NULL) {
        return;
    }
    for (i = 0; i < len; i++) {
        bytes[i] = 0u;
    }
#if defined(__GNUC__)
    __asm__ volatile("" : : "r"(ptr) : "memory");
#endif
}

bool fw_is_zeroized(const void *ptr, size_t len)
{
    const volatile uint8_t *bytes = (const volatile uint8_t *)ptr;
    uint8_t accumulator = 0u;
    size_t i;

    if (ptr == NULL) {
        return len == 0u;
    }
    for (i = 0; i < len; i++) {
        accumulator = (uint8_t)(accumulator | bytes[i]);
    }
    return accumulator == 0u;
}

fw_status_t fw_zeroize_and_verify(void *ptr, size_t len)
{
    if (ptr == NULL && len > 0u) {
        return FW_ERR_INVALID;
    }
    fw_zeroize(ptr, len);
    if (!fw_is_zeroized(ptr, len)) {
        return FW_ERR_ZEROIZE;
    }
    return FW_OK;
}
