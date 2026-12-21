#ifndef GATEWAY_BOARD_H
#define GATEWAY_BOARD_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

typedef enum {
    GW_OK = 0,
    GW_ERR_INVALID = -1,
    GW_ERR_TIMEOUT = -2,
    GW_ERR_NACK = -3,
    GW_ERR_STATE = -4,
    GW_ERR_DENIED = -5,
    GW_ERR_USER_SUPPLY = -6
} gw_status_t;

#define GW_SE050_I2C_ADDR 0x48u
#define GW_QUORUM_REQUIRED 7u
#define GW_QUORUM_TOTAL 11u
#define GW_LOOP_LIMIT 100000u

typedef struct {
    volatile uint32_t MODER;
    volatile uint32_t OTYPER;
    volatile uint32_t OSPEEDR;
    volatile uint32_t PUPDR;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
    volatile uint32_t BSRR;
    volatile uint32_t LCKR;
    volatile uint32_t AFR[2];
} gw_gpio_regs_t;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    volatile uint32_t OAR1;
    volatile uint32_t OAR2;
    volatile uint32_t TIMINGR;
    volatile uint32_t TIMEOUTR;
    volatile uint32_t ISR;
    volatile uint32_t ICR;
    volatile uint32_t PECR;
    volatile uint32_t RXDR;
    volatile uint32_t TXDR;
} gw_i2c_regs_t;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    volatile uint32_t CFG1;
    volatile uint32_t CFG2;
    volatile uint32_t IER;
    volatile uint32_t SR;
    volatile uint32_t IFCR;
    volatile uint32_t reserved0;
    volatile uint32_t TXDR;
    volatile uint32_t reserved1[3];
    volatile uint32_t RXDR;
} gw_spi_regs_t;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    volatile uint32_t CR3;
    volatile uint32_t BRR;
    volatile uint32_t GTPR;
    volatile uint32_t RTOR;
    volatile uint32_t RQR;
    volatile uint32_t ISR;
    volatile uint32_t ICR;
    volatile uint32_t RDR;
    volatile uint32_t TDR;
} gw_usart_regs_t;

#ifndef GW_HOST_TEST
#define GW_GPIOA ((gw_gpio_regs_t *)0x58020000u)
#define GW_GPIOB ((gw_gpio_regs_t *)0x58020400u)
#define GW_GPIOE ((gw_gpio_regs_t *)0x58021000u)
#define GW_I2C1 ((gw_i2c_regs_t *)0x40005400u)
#define GW_SPI3 ((gw_spi_regs_t *)0x40003C00u)
#define GW_USART3 ((gw_usart_regs_t *)0x40004800u)
#define GW_RCC_AHB4ENR (*(volatile uint32_t *)0x580244E0u)
#define GW_RCC_APB1LENR (*(volatile uint32_t *)0x580244E8u)
#define GW_RCC_APB1HENR (*(volatile uint32_t *)0x580244ECu)
#endif

void gw_gpio_af(gw_gpio_regs_t *port, uint32_t pin, uint32_t af, bool open_drain);
void gw_gpio_output(gw_gpio_regs_t *port, uint32_t pin, bool pull_down);
void gw_gpio_input(gw_gpio_regs_t *port, uint32_t pin, bool pull_up);
void gw_gpio_write(gw_gpio_regs_t *port, uint32_t pin, bool level);
bool gw_gpio_read(const gw_gpio_regs_t *port, uint32_t pin);

gw_status_t gw_i2c1_init(gw_i2c_regs_t *i2c, uint32_t timingr);
gw_status_t gw_i2c_write(gw_i2c_regs_t *i2c, uint8_t addr7, const uint8_t *data, size_t len);
gw_status_t gw_i2c_read(gw_i2c_regs_t *i2c, uint8_t addr7, uint8_t *data, size_t len);
gw_status_t gw_i2c_write_read(gw_i2c_regs_t *i2c, uint8_t addr7,
                              const uint8_t *tx, size_t tx_len,
                              uint8_t *rx, size_t rx_len);

gw_status_t gw_spi3_init(gw_spi_regs_t *spi);
gw_status_t gw_spi_transfer(gw_spi_regs_t *spi, const uint8_t *tx, uint8_t *rx, size_t len);

gw_status_t gw_usart3_init(gw_usart_regs_t *usart, uint32_t pclk_hz, uint32_t baud);
gw_status_t gw_usart_write(gw_usart_regs_t *usart, const uint8_t *data, size_t len);

typedef struct {
    gw_i2c_regs_t *i2c;
    gw_gpio_regs_t *ena_port;
    uint32_t ena_pin;
    bool present;
    bool enabled;
} gw_se050_t;

gw_status_t gw_se050_init(gw_se050_t *dev, gw_i2c_regs_t *i2c,
                          gw_gpio_regs_t *ena_port, uint32_t ena_pin);
gw_status_t gw_se050_enable(gw_se050_t *dev, bool on);
gw_status_t gw_se050_apdu(gw_se050_t *dev, const uint8_t *apdu, size_t apdu_len,
                          uint8_t *resp, size_t resp_cap, size_t *resp_len);
gw_status_t gw_se050_status_word(const uint8_t *resp, size_t resp_len, uint16_t *sw);

typedef struct {
    bool se050_present;
    bool pwr_ok;
    bool mesh_ok;
    bool tamper;
    bool all_stop;
    bool glitch;
    bool bus_contention;
    bool wireguard_enrolled;
    bool keys_user_supply_resolved;
    uint32_t nitrokey_approvals;
} gw_gate_inputs_t;

gw_status_t gw_supervisor_gate(const gw_gate_inputs_t *in, bool critical_act);
void gw_zeroize(void *ptr, size_t len);

#endif
