from machine import Pin
import dht
import time

# ---------- PIN SETUP ----------
dht_pin = Pin(15)
relay = Pin(17, Pin.OUT)      # Relay controls fan
fan1 = Pin(18, Pin.OUT)      # LED indicator
fan2 = Pin(19, Pin.OUT)      # LED indicator

sensor = dht.DHT22(dht_pin)

# ---------- TEMPERATURE LIMITS ----------
TEMP_HIGH = 30
TEMP_LOW = 22

# ---------- INITIAL STATE ----------
relay.value(1)   # Relay OFF
fan1.value(1)    # LED OFF
fan2.value(1)    # LED OFF

print("Temperature Control Started")

# ---------- MAIN LOOP ----------
while True:
    try:
        sensor.measure()
        temp = sensor.temperature()

        print("Temp:", temp, "°C")

        if temp > TEMP_HIGH:
            relay.value(0)   # Fan ON
            fan1.value(1)    # LED ON
            fan2.value(1)
            print("Fan ON (High Temperature)")

        elif temp < TEMP_LOW:
            relay.value(1)   # Fan OFF
            fan1.value(0)    # LED OFF
            fan2.value(0)
            print("Fan OFF (Low Temperature)")

        else:
            relay.value(1)   # Fan OFF
            fan1.value(0)
            fan2.value(0)
            print("Fan OFF (Safe Temp)")

    except Exception as e:
        print("DHT Error:", e)

    time.sleep(2)
