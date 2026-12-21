#include "gateway_board.h"

#define I2C_CR1_PE (1u << 0)
#define I2C_CR2_SADD_SHIFT 1u
#define I2C_CR2_RD_WRN (1u << 10)
#define I2C_CR2_START (1u << 13)
#define I2C_CR2_STOP (1u << 14)
#define I2C_CR2_NBYTES_SHIFT 16u
#define I2C_CR2_AUTOEND (1u << 25)
#define I2C_ISR_TXIS (1u << 1)
#define I2C_ISR_RXNE (1u << 2)
#define I2C_ISR_NACKF (1u << 4)
#define I2C_ISR_STOPF (1u << 5)
#define I2C_ISR_TC (1u << 6)
#define I2C_ICR_NACKCF (1u << 4)
#define I2C_ICR_STOPCF (1u << 5)

#define SPI_CR1_SPE (1u << 0)
#define SPI_CR1_CSTART (1u << 9)
#define SPI_SR_RXP (1u << 0)
#define SPI_SR_TXP (1u << 1)
#define SPI_SR_EOT (1u << 3)

#define USART_CR1_UE (1u << 0)
#define USART_CR1_RE (1u << 2)
#define USART_CR1_TE (1u << 3)
#define USART_ISR_TXE (1u << 7)
#define USART_ISR_TC (1u << 6)

static gw_status_t wait_bits(volatile uint32_t *reg, uint32_t mask)
{
    uint32_t i;
    for (i = 0; i < GW_LOOP_LIMIT; i++) {
        if ((*reg & mask) == mask) {
            return GW_OK;
        }
    }
    return GW_ERR_TIMEOUT;
}

void gw_gpio_af(gw_gpio_regs_t *port, uint32_t pin, uint32_t af, bool open_drain)
{
    uint32_t shift = pin * 2u;
    port->MODER = (port->MODER & ~(3u << shift)) | (2u << shift);
    if (open_drain) {
        port->OTYPER |= (1u << pin);
    } else {
        port->OTYPER &= ~(1u << pin);
    }
    port->OSPEEDR |= (3u << shift);
    port->PUPDR &= ~(3u << shift);
    if (pin < 8u) {
        port->AFR[0] = (port->AFR[0] & ~(0xFu << (pin * 4u))) | (af << (pin * 4u));
    } else {
        port->AFR[1] = (port->AFR[1] & ~(0xFu << ((pin - 8u) * 4u))) | (af << ((pin - 8u) * 4u));
    }
}

void gw_gpio_output(gw_gpio_regs_t *port, uint32_t pin, bool pull_down)
{
    uint32_t shift = pin * 2u;
    port->MODER = (port->MODER & ~(3u << shift)) | (1u << shift);
    port->OTYPER &= ~(1u << pin);
    port->PUPDR = (port->PUPDR & ~(3u << shift)) | ((pull_down ? 2u : 0u) << shift);
}

void gw_gpio_input(gw_gpio_regs_t *port, uint32_t pin, bool pull_up)
{
    uint32_t shift = pin * 2u;
    port->MODER &= ~(3u << shift);
    port->PUPDR = (port->PUPDR & ~(3u << shift)) | ((pull_up ? 1u : 0u) << shift);
}

void gw_gpio_write(gw_gpio_regs_t *port, uint32_t pin, bool level)
{
    port->BSRR = level ? (1u << pin) : (1u << (pin + 16u));
}

bool gw_gpio_read(const gw_gpio_regs_t *port, uint32_t pin)
{
    return (port->IDR & (1u << pin)) != 0u;
}

gw_status_t gw_i2c1_init(gw_i2c_regs_t *i2c, uint32_t timingr)
{
    if (i2c == NULL) {
        return GW_ERR_INVALID;
    }
    i2c->CR1 &= ~I2C_CR1_PE;
    i2c->TIMINGR = timingr;
    i2c->CR1 |= I2C_CR1_PE;
    return GW_OK;
}

static gw_status_t i2c_phase(gw_i2c_regs_t *i2c, uint8_t addr7, bool read_phase,
                             const uint8_t *tx, uint8_t *rx, size_t len, bool autoend)
{
    size_t i;
    gw_status_t st;
    if (i2c == NULL || len == 0u || len > 255u || addr7 > 0x7Fu) {
        return GW_ERR_INVALID;
    }
    if (!read_phase && tx == NULL) {
        return GW_ERR_INVALID;
    }
    if (read_phase && rx == NULL) {
        return GW_ERR_INVALID;
    }
    i2c->ICR = I2C_ICR_NACKCF | I2C_ICR_STOPCF;
    i2c->CR2 = ((uint32_t)addr7 << I2C_CR2_SADD_SHIFT)
             | (read_phase ? I2C_CR2_RD_WRN : 0u)
             | ((uint32_t)len << I2C_CR2_NBYTES_SHIFT)
             | (autoend ? I2C_CR2_AUTOEND : 0u)
             | I2C_CR2_START;
    for (i = 0; i < len; i++) {
        if ((i2c->ISR & I2C_ISR_NACKF) != 0u) {
            i2c->ICR = I2C_ICR_NACKCF;
            i2c->CR2 |= I2C_CR2_STOP;
            return GW_ERR_NACK;
        }
        if (read_phase) {
            st = wait_bits(&i2c->ISR, I2C_ISR_RXNE);
            if (st != GW_OK) {
                return st;
            }
            rx[i] = (uint8_t)(i2c->RXDR & 0xFFu);
        } else {
            st = wait_bits(&i2c->ISR, I2C_ISR_TXIS);
            if (st != GW_OK) {
                return st;
            }
            i2c->TXDR = tx[i];
        }
    }
    if ((i2c->ISR & I2C_ISR_NACKF) != 0u) {
        i2c->ICR = I2C_ICR_NACKCF;
        i2c->CR2 |= I2C_CR2_STOP;
        return GW_ERR_NACK;
    }
    if (autoend) {
        st = wait_bits(&i2c->ISR, I2C_ISR_STOPF);
        if (st != GW_OK) {
            return st;
        }
        i2c->ICR = I2C_ICR_STOPCF;
    } else {
        st = wait_bits(&i2c->ISR, I2C_ISR_TC);
        if (st != GW_OK) {
            return st;
        }
    }
    return GW_OK;
}

gw_status_t gw_i2c_write(gw_i2c_regs_t *i2c, uint8_t addr7, const uint8_t *data, size_t len)
{
    return i2c_phase(i2c, addr7, false, data, NULL, len, true);
}

gw_status_t gw_i2c_read(gw_i2c_regs_t *i2c, uint8_t addr7, uint8_t *data, size_t len)
{
    return i2c_phase(i2c, addr7, true, NULL, data, len, true);
}

gw_status_t gw_i2c_write_read(gw_i2c_regs_t *i2c, uint8_t addr7,
                              const uint8_t *tx, size_t tx_len,
                              uint8_t *rx, size_t rx_len)
{
    gw_status_t st = i2c_phase(i2c, addr7, false, tx, NULL, tx_len, false);
    if (st != GW_OK) {
        return st;
    }
    return i2c_phase(i2c, addr7, true, NULL, rx, rx_len, true);
}

gw_status_t gw_spi3_init(gw_spi_regs_t *spi)
{
    if (spi == NULL) {
        return GW_ERR_INVALID;
    }
    spi->CR1 &= ~SPI_CR1_SPE;
    spi->CFG1 = (7u << 0) | (5u << 28);
    spi->CFG2 = (1u << 22) | (1u << 26) | (1u << 29);
    spi->CR2 = 0u;
    spi->CR1 |= SPI_CR1_SPE;
    return GW_OK;
}

gw_status_t gw_spi_transfer(gw_spi_regs_t *spi, const uint8_t *tx, uint8_t *rx, size_t len)
{
    size_t i;
    gw_status_t st;
    if (spi == NULL || tx == NULL || len == 0u) {
        return GW_ERR_INVALID;
    }
    spi->CR2 = (uint32_t)len;
    spi->CR1 |= SPI_CR1_CSTART;
    for (i = 0; i < len; i++) {
        st = wait_bits(&spi->SR, SPI_SR_TXP);
        if (st != GW_OK) {
            return st;
        }
        spi->TXDR = tx[i];
        st = wait_bits(&spi->SR, SPI_SR_RXP);
        if (st != GW_OK) {
            return st;
        }
        if (rx != NULL) {
            rx[i] = (uint8_t)(spi->RXDR & 0xFFu);
        } else {
            (void)spi->RXDR;
        }
    }
    st = wait_bits(&spi->SR, SPI_SR_EOT);
    if (st != GW_OK) {
        return st;
    }
    spi->IFCR = SPI_SR_EOT;
    return GW_OK;
}

gw_status_t gw_usart3_init(gw_usart_regs_t *usart, uint32_t pclk_hz, uint32_t baud)
{
    if (usart == NULL || pclk_hz == 0u || baud == 0u) {
        return GW_ERR_INVALID;
    }
    usart->CR1 = 0u;
    usart->BRR = pclk_hz / baud;
    if (usart->BRR < 16u) {
        return GW_ERR_INVALID;
    }
    usart->CR1 = USART_CR1_TE | USART_CR1_RE | USART_CR1_UE;
    return GW_OK;
}

gw_status_t gw_usart_write(gw_usart_regs_t *usart, const uint8_t *data, size_t len)
{
    size_t i;
    gw_status_t st;
    if (usart == NULL || data == NULL) {
        return GW_ERR_INVALID;
    }
    for (i = 0; i < len; i++) {
        st = wait_bits(&usart->ISR, USART_ISR_TXE);
        if (st != GW_OK) {
            return st;
        }
        usart->TDR = data[i];
    }
    return wait_bits(&usart->ISR, USART_ISR_TC);
}

gw_status_t gw_se050_init(gw_se050_t *dev, gw_i2c_regs_t *i2c,
                          gw_gpio_regs_t *ena_port, uint32_t ena_pin)
{
    if (dev == NULL || i2c == NULL || ena_port == NULL || ena_pin > 15u) {
        return GW_ERR_INVALID;
    }
    memset(dev, 0, sizeof(*dev));
    dev->i2c = i2c;
    dev->ena_port = ena_port;
    dev->ena_pin = ena_pin;
    gw_gpio_output(ena_port, ena_pin, true);
    gw_gpio_write(ena_port, ena_pin, false);
    dev->enabled = false;
    dev->present = false;
    return GW_OK;
}

gw_status_t gw_se050_enable(gw_se050_t *dev, bool on)
{
    uint8_t probe = 0u;
    gw_status_t st;
    if (dev == NULL || dev->i2c == NULL) {
        return GW_ERR_INVALID;
    }
    gw_gpio_write(dev->ena_port, dev->ena_pin, on);
    dev->enabled = on;
    if (!on) {
        dev->present = false;
        return GW_OK;
    }
    st = gw_i2c_read(dev->i2c, GW_SE050_I2C_ADDR, &probe, 1u);
    dev->present = (st == GW_OK);
    if (!dev->present) {
        gw_gpio_write(dev->ena_port, dev->ena_pin, false);
        dev->enabled = false;
        return GW_ERR_STATE;
    }
    return GW_OK;
}

gw_status_t gw_se050_apdu(gw_se050_t *dev, const uint8_t *apdu, size_t apdu_len,
                          uint8_t *resp, size_t resp_cap, size_t *resp_len)
{
    gw_status_t st;
    if (dev == NULL || apdu == NULL || resp == NULL || resp_len == NULL) {
        return GW_ERR_INVALID;
    }
    if (!dev->enabled || !dev->present) {
        return GW_ERR_DENIED;
    }
    if (apdu_len < 4u || apdu_len > 255u || resp_cap < 2u || resp_cap > 255u) {
        return GW_ERR_INVALID;
    }
    st = gw_i2c_write(dev->i2c, GW_SE050_I2C_ADDR, apdu, apdu_len);
    if (st != GW_OK) {
        return st;
    }
    st = gw_i2c_read(dev->i2c, GW_SE050_I2C_ADDR, resp, resp_cap);
    if (st != GW_OK) {
        return st;
    }
    *resp_len = resp_cap;
    return GW_OK;
}

gw_status_t gw_se050_status_word(const uint8_t *resp, size_t resp_len, uint16_t *sw)
{
    if (resp == NULL || sw == NULL || resp_len < 2u) {
        return GW_ERR_INVALID;
    }
    *sw = (uint16_t)(((uint16_t)resp[resp_len - 2u] << 8) | resp[resp_len - 1u]);
    return (*sw == 0x9000u) ? GW_OK : GW_ERR_STATE;
}

gw_status_t gw_supervisor_gate(const gw_gate_inputs_t *in, bool critical_act)
{
    if (in == NULL) {
        return GW_ERR_INVALID;
    }
    if (in->tamper || in->all_stop || in->glitch || in->bus_contention) {
        return GW_ERR_DENIED;
    }
    if (!in->pwr_ok || !in->mesh_ok || !in->se050_present) {
        return GW_ERR_DENIED;
    }
    if (!in->wireguard_enrolled || !in->keys_user_supply_resolved) {
        return GW_ERR_USER_SUPPLY;
    }
    if (critical_act && in->nitrokey_approvals < GW_QUORUM_REQUIRED) {
        return GW_ERR_DENIED;
    }
    if (in->nitrokey_approvals > GW_QUORUM_TOTAL) {
        return GW_ERR_INVALID;
    }
    return GW_OK;
}

void gw_zeroize(void *ptr, size_t len)
{
    volatile uint8_t *p = (volatile uint8_t *)ptr;
    size_t i;
    if (ptr == NULL) {
        return;
    }
    for (i = 0; i < len; i++) {
        p[i] = 0u;
    }
}
