// PCF8574 I/O expander - Wokwi custom chip (Abed Mihilia, ESP P4 AI board)
// Pins in the real DIP-16 order: A0 A1 A2 P0-P3 GND P4-P7 INT SCL SDA VCC
// Address = 0x20 + A0 + 2*A1 + 4*A2, read again on every I2C start,
// so moving the DIP switch changes the address live - like the real chip.
// On the real board P0-P7 go through a 74HCT244 buffer to D0-D7 (5V, output only),
// so here P0-P7 are outputs. Power-up value = 0xFF (all HIGH), exactly like the real PCF8574.

#include "wokwi-api.h"
#include <stdio.h>
#include <stdlib.h>

typedef struct {
  pin_t p[8];
  pin_t a[3];
  uint8_t out;
} chip_t;

static uint32_t my_address(chip_t *c) {
  return 0x20 | (pin_read(c->a[0]) ? 1 : 0) | (pin_read(c->a[1]) ? 2 : 0) | (pin_read(c->a[2]) ? 4 : 0);
}

static void apply(chip_t *c) {
  for (int i = 0; i < 8; i++) pin_write(c->p[i], (c->out >> i) & 1);
}

static bool on_connect(void *user_data, uint32_t address, bool read) {
  chip_t *c = user_data;
  return address == my_address(c);          // answer only to our own address
}

static uint8_t on_read(void *user_data) {
  chip_t *c = user_data;
  return c->out;
}

static bool on_write(void *user_data, uint8_t data) {
  chip_t *c = user_data;
  c->out = data;
  apply(c);
  return true;                              // ACK
}

static void on_disconnect(void *user_data) {}

void chip_init(void) {
  chip_t *c = calloc(1, sizeof(chip_t));
  const char *pn[8] = {"P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7"};
  for (int i = 0; i < 8; i++) c->p[i] = pin_init(pn[i], OUTPUT);
  c->a[0] = pin_init("A0", INPUT_PULLDOWN);   // = the 10k pull-downs R1-R3 on the real board
  c->a[1] = pin_init("A1", INPUT_PULLDOWN);
  c->a[2] = pin_init("A2", INPUT_PULLDOWN);
  c->out = 0xFF;
  apply(c);

  const i2c_config_t cfg = {
    .user_data = c,
    .address = 0,                             // 0 = see every address, on_connect decides
    .scl = pin_init("SCL", INPUT),
    .sda = pin_init("SDA", INPUT),
    .connect = on_connect,
    .read = on_read,
    .write = on_write,
    .disconnect = on_disconnect,
  };
  i2c_init(&cfg);
  printf("PCF8574 ready\n");
}
