from machine import Pin
from time import sleep

LED = Pin( 1, Pin.OUT)

while True:
    LED.on()
    sleep(1)
    LED.off()
    sleep(1)

