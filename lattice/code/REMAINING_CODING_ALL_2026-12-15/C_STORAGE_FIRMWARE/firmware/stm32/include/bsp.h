

#ifndef PLANE_OMEGA_BSP_H
#define PLANE_OMEGA_BSP_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef enum { BSP_OK=0, BSP_ERR_ARG, BSP_ERR_HW_NOT_PRESENT,
               BSP_ERR_USER_SUPPLY, BSP_ERR_TIMEOUT, BSP_ERR_TAMPER,
               BSP_ERR_STATE } bsp_status_t;

typedef struct { uint32_t hse_hz, sysclk_hz, ahb_hz, apb1_hz, apb2_hz; } bsp_clocks_t;
bsp_status_t bsp_clock_init(const bsp_clocks_t *want, bsp_clocks_t *got);
bsp_status_t bsp_systick_init(uint32_t tick_hz);
uint32_t     bsp_millis(void);

bsp_status_t bsp_irq_enable(int irqn, int priority);
bsp_status_t bsp_irq_disable(int irqn);
uint32_t     bsp_critical_enter(void);
void         bsp_critical_exit(uint32_t prior);

typedef struct { int stream; int channel; int direction;
                 int circular; } bsp_dma_cfg_t;
bsp_status_t bsp_dma_start(const bsp_dma_cfg_t *cfg, const void *src, void *dst, size_t len);
bsp_status_t bsp_dma_stop(int stream);

bsp_status_t bsp_uart_init(int port, uint32_t baud);
bsp_status_t bsp_uart_write(int port, const uint8_t *buf, size_t len);
bsp_status_t bsp_uart_read(int port, uint8_t *buf, size_t len, uint32_t timeout_ms);

bsp_status_t bsp_i2c_init(int bus, uint32_t hz);
bsp_status_t bsp_i2c_write(int bus, uint8_t addr7, const uint8_t *buf, size_t len);
bsp_status_t bsp_i2c_read(int bus, uint8_t addr7, uint8_t *buf, size_t len);

bsp_status_t bsp_spi_init(int bus, uint32_t hz, int mode);
bsp_status_t bsp_spi_transfer(int bus, const uint8_t *tx, uint8_t *rx, size_t len);

typedef enum { BSP_GPIO_IN=0, BSP_GPIO_OUT, BSP_GPIO_ALT, BSP_GPIO_ANALOG } bsp_gpio_mode_t;
bsp_status_t bsp_gpio_config(int port, int pin, bsp_gpio_mode_t mode, int pull);
bsp_status_t bsp_gpio_write(int port, int pin, int level);
bsp_status_t bsp_gpio_read(int port, int pin, int *level);

bsp_status_t bsp_adc_read(int channel, uint16_t *counts);
bsp_status_t bsp_dac_write(int channel, uint16_t counts);

bsp_status_t se050_apdu(const uint8_t *apdu, size_t apdu_len,
                        uint8_t *resp, size_t *resp_len);
bsp_status_t se050_get_identity(uint8_t *pubkey, size_t *len);

bsp_status_t nitrokey_present(int *present);
bsp_status_t nitrokey_verify_operator(void);

bsp_status_t bsp_usb_device_init(void);
bsp_status_t bsp_usb_host_init(void);

bsp_status_t bsp_eth_init(const uint8_t mac[6]);
bsp_status_t bsp_eth_send(const uint8_t *frame, size_t len);
bsp_status_t bsp_eth_recv(uint8_t *frame, size_t *len, uint32_t timeout_ms);

bsp_status_t bsp_trng_read(uint8_t *buf, size_t len);

bsp_status_t bsp_watchdog_init(uint32_t timeout_ms);
bsp_status_t bsp_watchdog_feed(void);

typedef struct { int mesh_ok, glitch_volt, glitch_clk, glitch_temp, pwr_ok; } bsp_tamper_t;
bsp_status_t bsp_tamper_read(bsp_tamper_t *state);
bsp_status_t bsp_all_stop(void);
bsp_status_t bsp_zeroize(void);
int          bsp_all_stopped(void);
#ifdef __cplusplus
}
#endif
#endif
