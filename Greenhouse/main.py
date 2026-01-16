from machine import Pin
import time
import dht

# GP15 → connected to DHT22 data (SDA)
# GP17 → connected to relay control pin
# GP16 → connected to LED (motor indicator)

dht_pin = Pin(15)
relay = Pin(17, Pin.OUT)
led = Pin(16, Pin.OUT)

# Enables reading temperature and humidity
sensor = dht.DHT22(dht_pin)

LOW_LIMIT = 50
HIGH_LIMIT = 60


# Relay is OFF initially
# LED is OFF
# Relay is active LOW, so 1 means OFF

relay.value(1)  # Relay OFF (active LOW)
led.off()

print("Greenhouse Humidity Control Started")

while True:
    try:
        sensor.measure()
        humidity = sensor.humidity()

        print("Humidity:", humidity, "%")

        if humidity < LOW_LIMIT:
            relay.value(0)  # Motor ON
            led.on()
            print("Motor ON (Low Humidity)")

        elif humidity >= HIGH_LIMIT:
            relay.value(1)  # Motor OFF
            led.off()
            print("Motor OFF (Humidity OK)")

    except Exception as e:
        print("DHT Error:", e)

    time.sleep(2)
