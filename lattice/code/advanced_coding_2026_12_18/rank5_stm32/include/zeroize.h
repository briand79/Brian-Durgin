#ifndef ZEROIZE_H
#define ZEROIZE_H

#include "firmware_types.h"

void fw_zeroize(void *ptr, size_t len);
bool fw_is_zeroized(const void *ptr, size_t len);
fw_status_t fw_zeroize_and_verify(void *ptr, size_t len);

#endif
