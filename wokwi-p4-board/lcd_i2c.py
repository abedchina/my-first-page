# Minimal driver for a 16x2 LCD with the I2C backpack (PCF8574 at 0x27)
# backpack bits: P0=RS  P1=RW  P2=E  P3=backlight  P4-P7=D4-D7
import time


class LCD:
    def __init__(self, i2c, addr=0x27):
        self.i2c = i2c
        self.addr = addr
        self.bl = 0x08
        time.sleep_ms(50)
        for _ in range(3):
            self._nibble(0x30)
            time.sleep_ms(5)
        self._nibble(0x20)          # 4-bit mode
        self.cmd(0x28)              # 2 lines, 5x8
        self.cmd(0x0C)              # display on, no cursor
        self.cmd(0x06)              # move right
        self.clear()

    def _out(self, b):
        self.i2c.writeto(self.addr, bytes([b | self.bl]))

    def _nibble(self, b):
        self._out(b | 0x04)         # E high
        self._out(b & ~0x04)        # E low

    def _send(self, value, rs):
        self._nibble((value & 0xF0) | rs)
        self._nibble(((value << 4) & 0xF0) | rs)

    def cmd(self, c):
        self._send(c, 0)

    def clear(self):
        self.cmd(0x01)
        time.sleep_ms(2)

    def move(self, col, row):
        self.cmd(0x80 | (col + (0x40 if row else 0)))

    def text(self, s):
        for ch in s:
            self._send(ord(ch), 1)
