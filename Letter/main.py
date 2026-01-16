from machine import Pin, SPI
import max7219
import time

spi = SPI(
    0,
    baudrate=10_000_000,
    polarity=1,
    phase=0,
    sck=Pin(2),
    mosi=Pin(3)
)

cs = Pin(5, Pin.OUT)

display = max7219.Matrix8x8(spi, cs, 8)
display.brightness(12)

message = "Janvi Ashara"

CHAR_WIDTH = 6
text_width = len(message) * CHAR_WIDTH
display_width = 64

display.fill(0)
display.show()
time.sleep(1)

while True:
    for x in range(display_width, -text_width, -1):
        display.fill(0)
        display.text(message, x, 0, 1)
        display.show()
        time.sleep(0.05)
