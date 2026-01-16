from machine import Pin
import time
import dht

print("=== DIAGNOSTIC MODE - Finding Fan Logic Bug ===")

# Pin connections
dht_pin = Pin(15)
relay = Pin(17, Pin.OUT)
led = Pin(16, Pin.OUT)
fan_motor = Pin(18, Pin.OUT)
fan_led = Pin(19, Pin.OUT)

# Initialize DHT22
sensor = dht.DHT22(dht_pin)

# Thresholds
TEMP_HIGH = 30   # Fan ON above this
TEMP_LOW = 26    # Fan OFF below this
HUMIDITY_LOW = 50
HUMIDITY_HIGH = 60

# Initialize to OFF
print("Initializing outputs...")
relay.value(1)       # Relay OFF
fan_motor.value(1)   # Fan OFF
fan_led.value(1)     # LED OFF
led.off()

print(f"Initial fan_motor.value() = {fan_motor.value()}")
print(f"Initial fan_led.value() = {fan_led.value()}")

# Mist timer variables
mist_running = False
last_mist_time = 0
mist_start = 0

time.sleep(1)

print("\n=== Starting Main Loop ===")
print(f"Logic: Fan ON if temp >= {TEMP_HIGH}°C")
print(f"Logic: Fan OFF if temp <= {TEMP_LOW}°C")
print(f"Logic: Fan HOLD if {TEMP_LOW} < temp < {TEMP_HIGH}")
print("-" * 70)

iteration = 0
while True:
    try:
        iteration += 1
        sensor.measure()
        temp = sensor.temperature()
        humidity = sensor.humidity()
        now = time.time()

        print(f"\n[{iteration}] Temp={temp}°C | Humidity={humidity}%")

        # -------- TEMPERATURE CONTROL - DETAILED DEBUG --------
        print(f"  Checking: temp({temp}) >= TEMP_HIGH({TEMP_HIGH})? {temp >= TEMP_HIGH}")
        print(f"  Checking: temp({temp}) <= TEMP_LOW({TEMP_LOW})? {temp <= TEMP_LOW}")
        
        if temp >= TEMP_HIGH:
            print(f"  → Branch: temp >= {TEMP_HIGH} (TOO HOT)")
            fan_motor.value(0)  # Fan ON
            fan_led.value(0)
            print(f"  → Setting fan_motor = 0 (ON)")
            print(f"  → Fan Status: ON (Cooling)")
        
        elif temp <= TEMP_LOW:
            print(f"  → Branch: temp <= {TEMP_LOW} (TOO COLD)")
            fan_motor.value(1)  # Fan OFF
            fan_led.value(1)
            print(f"  → Setting fan_motor = 1 (OFF)")
            print(f"  → Fan Status: OFF (No cooling needed)")
        
        else:
            print(f"  → Branch: {TEMP_LOW} < temp < {TEMP_HIGH} (HYSTERESIS)")
            current_value = fan_motor.value()
            current_state = "ON" if current_value == 0 else "OFF"
            print(f"  → fan_motor.value() = {current_value}")
            print(f"  → Fan Status: HOLD ({current_state})")

        # Print actual pin state
        print(f"  → ACTUAL fan_motor pin: {fan_motor.value()} (0=ON, 1=OFF)")
        print(f"  → ACTUAL fan_led pin: {fan_led.value()} (0=ON, 1=OFF)")

        # -------- HUMIDITY CONTROL --------
        if humidity < HUMIDITY_LOW and not mist_running and (now - last_mist_time) > 30:
            relay.value(0)
            led.on()
            mist_running = True
            mist_start = now
            print(f"  → Mist: ON")
        
        elif mist_running and (now - mist_start) >= 10:
            relay.value(1)
            led.off()
            mist_running = False
            last_mist_time = now
            print(f"  → Mist: OFF (Timer)")
        
        elif humidity >= HUMIDITY_HIGH and mist_running:
            relay.value(1)
            led.off()
            mist_running = False
            last_mist_time = now
            print(f"  → Mist: OFF (High humidity)")
        else:
            if mist_running:
                remaining = 10 - (now - mist_start)
                print(f"  → Mist: ON ({remaining:.0f}s left)")
            else:
                print(f"  → Mist: Ready")

    except Exception as e:
        print(f"ERROR: {e}")
        relay.value(1)
        led.off()
        fan_motor.value(1)
        fan_led.value(1)

    time.sleep(3)  # Slower for easier reading