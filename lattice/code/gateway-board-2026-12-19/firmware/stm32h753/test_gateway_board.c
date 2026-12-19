#define GW_HOST_TEST 1
#include "gateway_board.h"
#include <assert.h>
#include <stdio.h>

static gw_gpio_regs_t gpio_e;
static gw_i2c_regs_t i2c1;
static gw_spi_regs_t spi3;
static gw_usart_regs_t usart3;

int main(void)
{
    gw_se050_t se;
    gw_gate_inputs_t in;
    uint8_t apdu[5] = {0x00, 0xA4, 0x04, 0x00, 0x00};
    uint8_t resp[4] = {0, 0, 0, 0};
    uint8_t tx[3] = {1, 2, 3};
    uint8_t rx[3] = {0, 0, 0};
    size_t resp_len = 0;
    uint16_t sw = 0;
    int checks = 0;

    memset(&gpio_e, 0, sizeof(gpio_e));
    gw_gpio_output(&gpio_e, 2, true);
    assert(((gpio_e.MODER >> 4) & 3u) == 1u);
    assert(((gpio_e.PUPDR >> 4) & 3u) == 2u);
    checks += 2;
    gw_gpio_write(&gpio_e, 2, true);
    assert(gpio_e.BSRR == (1u << 2));
    gw_gpio_write(&gpio_e, 2, false);
    assert(gpio_e.BSRR == (1u << 18));
    checks += 2;
    gpio_e.IDR = (1u << 4);
    assert(gw_gpio_read(&gpio_e, 4));
    assert(!gw_gpio_read(&gpio_e, 5));
    checks += 2;

    memset(&i2c1, 0, sizeof(i2c1));
    i2c1.ISR = (1u << 1) | (1u << 2) | (1u << 5) | (1u << 6);
    i2c1.RXDR = 0x5Au;
    assert(gw_i2c1_init(&i2c1, 0x10D18E7Fu) == GW_OK);
    assert((i2c1.CR1 & 1u) == 1u);
    checks += 2;
    assert(gw_i2c_write(&i2c1, 0x48, apdu, 5) == GW_OK);
    assert(((i2c1.CR2 >> 1) & 0x7Fu) == 0x48u);
    assert(((i2c1.CR2 >> 16) & 0xFFu) == 5u);
    checks += 3;
    assert(gw_i2c_write(&i2c1, 0x48, apdu, 0) == GW_ERR_INVALID);
    assert(gw_i2c_write(&i2c1, 0x80, apdu, 1) == GW_ERR_INVALID);
    checks += 2;

    memset(&spi3, 0, sizeof(spi3));
    spi3.SR = (1u << 0) | (1u << 1) | (1u << 3);
    spi3.RXDR = 0xA5u;
    assert(gw_spi3_init(&spi3) == GW_OK);
    assert(gw_spi_transfer(&spi3, tx, rx, 3) == GW_OK);
    assert(rx[0] == 0xA5u && rx[2] == 0xA5u);
    checks += 3;

    memset(&usart3, 0, sizeof(usart3));
    usart3.ISR = (1u << 7) | (1u << 6);
    assert(gw_usart3_init(&usart3, 100000000u, 115200u) == GW_OK);
    assert(usart3.BRR == 868u);
    assert(gw_usart_write(&usart3, tx, 3) == GW_OK);
    checks += 3;

    assert(gw_se050_init(&se, &i2c1, &gpio_e, 3) == GW_OK);
    assert(!se.enabled && !se.present);
    assert(gw_se050_apdu(&se, apdu, 5, resp, 4, &resp_len) == GW_ERR_DENIED);
    checks += 3;
    assert(gw_se050_enable(&se, true) == GW_OK);
    assert(se.enabled && se.present);
    checks += 2;
    i2c1.RXDR = 0x00u;
    assert(gw_se050_apdu(&se, apdu, 5, resp, 4, &resp_len) == GW_OK);
    assert(resp_len == 4u);
    checks += 2;
    resp[2] = 0x90; resp[3] = 0x00;
    assert(gw_se050_status_word(resp, 4, &sw) == GW_OK && sw == 0x9000u);
    resp[3] = 0x01;
    assert(gw_se050_status_word(resp, 4, &sw) == GW_ERR_STATE);
    checks += 2;
    assert(gw_se050_enable(&se, false) == GW_OK);
    assert(!se.enabled && !se.present);
    checks += 2;

    memset(&in, 0, sizeof(in));
    in.se050_present = true;
    in.pwr_ok = true;
    in.mesh_ok = true;
    in.wireguard_enrolled = true;
    in.keys_user_supply_resolved = true;
    in.nitrokey_approvals = 7;
    assert(gw_supervisor_gate(&in, true) == GW_OK);
    checks++;
    in.nitrokey_approvals = 6;
    assert(gw_supervisor_gate(&in, true) == GW_ERR_DENIED);
    assert(gw_supervisor_gate(&in, false) == GW_OK);
    checks += 2;
    in.nitrokey_approvals = 11;
    in.tamper = true;
    assert(gw_supervisor_gate(&in, false) == GW_ERR_DENIED);
    in.tamper = false;
    in.all_stop = true;
    assert(gw_supervisor_gate(&in, false) == GW_ERR_DENIED);
    in.all_stop = false;
    in.bus_contention = true;
    assert(gw_supervisor_gate(&in, false) == GW_ERR_DENIED);
    in.bus_contention = false;
    checks += 3;
    in.keys_user_supply_resolved = false;
    assert(gw_supervisor_gate(&in, false) == GW_ERR_USER_SUPPLY);
    in.keys_user_supply_resolved = true;
    in.wireguard_enrolled = false;
    assert(gw_supervisor_gate(&in, false) == GW_ERR_USER_SUPPLY);
    checks += 2;
    in.wireguard_enrolled = true;
    in.pwr_ok = false;
    assert(gw_supervisor_gate(&in, false) == GW_ERR_DENIED);
    checks++;

    gw_zeroize(resp, sizeof(resp));
    assert(resp[0] == 0 && resp[3] == 0);
    checks++;

    printf("gateway_board host tests: %d checks PASS\n", checks);
    return 0;
}
