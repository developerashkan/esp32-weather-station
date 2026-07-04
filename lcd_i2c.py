"""
lcd_i2c.py — minimal driver for HD44780-based 16x2 / 20x4 character LCDs
wired through the common PCF8574 I2C backpack (the ubiquitous blue
"IIC/I2C LCD1602" module).

This is a small, self-contained implementation of the standard HD44780
4-bit initialization sequence from the datasheet — no external library or
download required, it just needs `machine.I2C` (or `SoftI2C`).

Usage:
    from machine import Pin, SoftI2C
    from lcd_i2c import LCD

    i2c = SoftI2C(sda=Pin(22), scl=Pin(21))
    lcd = LCD(i2c, addr=0x27, cols=16, rows=2)
    lcd.begin()
    lcd.set_cursor(0, 0)
    lcd.print("Hello world")
"""

import time

# PCF8574 -> HD44780 pin mapping used by virtually all I2C LCD backpacks
_RS = 0x01
_EN = 0x04
_BACKLIGHT = 0x08

# HD44780 command bytes
_CLEAR_DISPLAY = 0x01
_ENTRY_MODE_SET = 0x04 | 0x02   # increment cursor, no display shift
_DISPLAY_CONTROL = 0x08 | 0x04  # display on, cursor off, blink off
_FUNCTION_SET = 0x20 | 0x08     # 4-bit interface, 2 lines, 5x8 dots
_SET_DDRAM_ADDR = 0x80

_ROW_OFFSETS = (0x00, 0x40, 0x14, 0x54)


class LCD:
    def __init__(self, i2c, addr=0x27, cols=16, rows=2):
        self.i2c = i2c
        self.addr = addr
        self.cols = cols
        self.rows = rows

    def _write_byte(self, data):
        self.i2c.writeto(self.addr, bytes([data | _BACKLIGHT]))

    def _pulse(self, data):
        self._write_byte(data | _EN)
        time.sleep_us(1)
        self._write_byte(data & ~_EN)
        time.sleep_us(50)

    def _send_nibble(self, nibble, mode):
        data = (nibble & 0xF0) | mode
        self._write_byte(data)
        self._pulse(data)

    def _send_byte(self, byte, mode):
        self._send_nibble(byte, mode)
        self._send_nibble((byte << 4) & 0xF0, mode)

    def _command(self, cmd):
        self._send_byte(cmd, 0)

    def begin(self):
        """Run the standard HD44780 init sequence. Call once at startup."""
        time.sleep_ms(50)
        for _ in range(3):
            self._send_nibble(0x30, 0)
            time.sleep_ms(5)
        self._send_nibble(0x20, 0)  # switch to 4-bit mode

        self._command(_FUNCTION_SET)
        self._command(_DISPLAY_CONTROL)
        self.clear()
        self._command(_ENTRY_MODE_SET)

    def clear(self):
        self._command(_CLEAR_DISPLAY)
        time.sleep_ms(2)

    def set_cursor(self, col, row):
        row = min(row, self.rows - 1)
        self._command(_SET_DDRAM_ADDR | (col + _ROW_OFFSETS[row]))

    def print(self, text):
        for ch in str(text):
            self._send_byte(ord(ch), _RS)
