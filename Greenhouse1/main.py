from machine import Pin
import time
import dht

print("Greenhouse Controller Started")

# ---------- PIN SETUP ----------
dht_pin = Pin(15)
relay = Pin(17, Pin.OUT)      # Relay (Fan / Mist)
mist_led = Pin(16, Pin.OUT)  # Mist indicator LED

fan_led1 = Pin(18, Pin.OUT)  # Fan indicator LED
fan_led2 = Pin(19, Pin.OUT)

sensor = dht.DHT22(dht_pin)

# ---------- LIMITS ----------
TEMP_HIGH = 30
TEMP_LOW = 22

LOW_LIMIT = 50
HIGH_LIMIT = 60

MIST_ON_TIME = 10
COOLDOWN_TIME = 30

# ---------- INITIAL STATE ----------
relay.value(1)        # OFF (Active LOW)
mist_led.off()

fan_led1.value(0)
fan_led2.value(0)

mist_running = False
last_mist_time = 0
mist_start = 0

# ---------- MAIN LOOP ----------
while True:
    try:
        sensor.measure()
        temp = sensor.temperature()
        humidity = sensor.humidity()
        now = time.time()

        print("Temp:", temp, "°C | Humidity:", humidity, "%")

        # ========== FAN HAS PRIORITY ==========
        if temp > TEMP_HIGH:
            relay.value(0)        # Fan ON
            fan_led1.value(1)
            fan_led2.value(1)

            mist_led.off()
            mist_running = False

            print(" Fan ON (High Temperature)")

        else:
            # Fan OFF
            relay.value(1)
            fan_led1.value(0)
            fan_led2.value(0)

            # ========== HUMIDITY CONTROL ==========
            if humidity < LOW_LIMIT and not mist_running and (now - last_mist_time) > COOLDOWN_TIME:
                relay.value(0)     # Mist ON
                mist_led.on()
                mist_running = True
                mist_start = now
                print(" Mist ON (Timer Started)")

            if mist_running and (now - mist_start) >= MIST_ON_TIME:
                relay.value(1)     # Mist OFF
                mist_led.off()
                mist_running = False
                last_mist_time = now
                print(" Mist OFF (Timer Finished)")

            if humidity >= HIGH_LIMIT:
                relay.value(1)
                mist_led.off()
                mist_running = False
                print("Humidity High → Mist OFF")

    except Exception as e:
        print("DHT Error:", e)

    time.sleep(2)
