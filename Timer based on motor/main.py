from machine import Pin
import time
import dht

print("Hello world")

# GP15 → connected to DHT22 data (SDA)
# GP17 → connected to relay control pin
# GP16 → connected to LED (motor indicator)


# Pin connections
dht_pin = Pin(15)
relay = Pin(17, Pin.OUT)   # Relay (Active LOW)
led = Pin(16, Pin.OUT)     # Motor indicator LED


# Enables reading temperature and humidity
sensor = dht.DHT22(dht_pin)

LOW_LIMIT = 50
HIGH_LIMIT = 60

# Timer settings (seconds)
MIST_ON_TIME = 10
COOLDOWN_TIME = 30


# Relay is OFF initially
# LED is OFF
# Relay is active LOW, so 1 means OFF

relay.value(1)  # Relay OFF
led.off()

mist_running = False
last_mist_time = 0
mist_start = 0

print("Greenhouse Humidity Control with Timer Started")

while True:
    try:
        sensor.measure()
        humidity = sensor.humidity()
        now = time.time()

        print("Humidity:", humidity, "%")

        # Start mist
        if humidity < LOW_LIMIT and not mist_running and (now - last_mist_time) > COOLDOWN_TIME:
            relay.value(0)   # ON
            led.on()
            mist_running = True
            mist_start = now
            print("Mist ON (Timer Started)")

        # Stop mist after ON time
        if mist_running and (now - mist_start) >= MIST_ON_TIME:
            relay.value(1)   # OFF
            led.off()
            mist_running = False
            last_mist_time = now
            print("Mist OFF (Timer Finished)")

        # Safety OFF if humidity too high
        if humidity >= HIGH_LIMIT:
            relay.value(1)
            led.off()
            mist_running = False

    except Exception as e:
        print("DHT Error:", e)

    time.sleep(2)
