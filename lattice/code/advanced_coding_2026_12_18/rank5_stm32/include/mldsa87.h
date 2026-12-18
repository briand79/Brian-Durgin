#ifndef MLDSA87_H
#define MLDSA87_H

#include "firmware_types.h"

#define FW_MLDSA87_PK_LEN 2592u
#define FW_MLDSA87_SIG_LEN 4627u
#define FW_MLDSA87_CTX_MAX_LEN 255u

fw_status_t fw_mldsa87_verify(const uint8_t *public_key, size_t public_key_len,
                              const uint8_t *message, size_t message_len,
                              const uint8_t *context, size_t context_len,
                              const uint8_t *signature, size_t signature_len);

#endif
