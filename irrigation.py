"""
irrigation.py

Phase 1: standalone automated irrigation loop.

Logic:
  1. Read soil moisture via the MCP3008 (over SPI).
  2. Convert the raw reading into a 0-100% moisture value using the
     DRY_VALUE / WET_VALUE calibration from calibrate.py.
  3. If moisture is below MOISTURE_THRESHOLD, turn the pump on (via the
     relay) for WATER_DURATION seconds, then turn it off.
  4. Wait CHECK_INTERVAL seconds, repeat.

Run with:
    python3 irrigation.py

Press Ctrl+C to stop safely (this also makes sure the relay is left OFF
and GPIO pins are released cleanly).
"""

import spidev
import RPi.GPIO as GPIO
import time

# ---------------------------------------------------------------------
# CONFIGURATION - adjust these values for your setup
# ---------------------------------------------------------------------

RELAY_PIN = 17            # BCM pin number connected to relay IN
MCP3008_CHANNEL = 0       # ADC channel the sensor is wired into

# Fill these in from calibrate.py's output.
# Note: for most capacitive sensors, LOWER raw value = WETTER soil,
# and HIGHER raw value = DRIER soil. If your readings behave the
# opposite way, just swap which number you call "dry" vs "wet" below.
DRY_VALUE = 850
WET_VALUE = 316

MOISTURE_THRESHOLD = 40   # water if moisture % drops below this
WATER_DURATION = 5        # seconds to run the pump per watering event
CHECK_INTERVAL = 30 * 60  # seconds between moisture checks (30 minutes)

# ---------------------------------------------------------------------
# SETUP
# ---------------------------------------------------------------------

spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAY_PIN, GPIO.OUT)
GPIO.output(RELAY_PIN, GPIO.LOW)  # make sure pump starts OFF


def read_channel(channel: int) -> int:
    """Read a raw 10-bit value (0-1023) from the given MCP3008 channel."""
    adc = spi.xfer2([1, (8 + channel) << 4, 0])
    value = ((adc[1] & 3) << 8) + adc[2]
    return value


def moisture_percent(raw: int) -> float:
    """
    Convert a raw ADC reading into an approximate 0-100% moisture value,
    using the DRY_VALUE/WET_VALUE calibration points.
    """
    percent = (DRY_VALUE - raw) / (DRY_VALUE - WET_VALUE) * 100
    # Clamp to 0-100 in case a reading falls outside the calibrated range
    return max(0.0, min(100.0, percent))


def water_plant(duration: int) -> None:
    """Turn the pump on for `duration` seconds, then turn it off."""
    print(f"  -> Moisture low. Watering for {duration}s...")
    GPIO.output(RELAY_PIN, GPIO.HIGH)
    time.sleep(duration)
    GPIO.output(RELAY_PIN, GPIO.LOW)
    print("  -> Done watering.")


def main() -> None:
    print("Irrigation system running. Press Ctrl+C to stop.\n")
    try:
        while True:
            raw = read_channel(MCP3008_CHANNEL)
            moisture = moisture_percent(raw)
            print(f"Raw: {raw:4d}  Moisture: {moisture:5.1f}%", end="  ")

            if moisture < MOISTURE_THRESHOLD:
                water_plant(WATER_DURATION)
            else:
                print("(sufficient, skipping watering)")

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\nStopping...")

    finally:
        GPIO.output(RELAY_PIN, GPIO.LOW)  # ensure pump is off
        GPIO.cleanup()
        spi.close()
        print("GPIO and SPI cleaned up. Safe to exit.")


if __name__ == "__main__":
    main()
