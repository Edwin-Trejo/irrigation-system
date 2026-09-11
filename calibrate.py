"""
calibrate.py

Run this FIRST, before irrigation.py.

Every capacitive soil sensor reads slightly different raw numbers depending
on the specific sensor, wiring, and even the soil itself. This script just
prints the raw ADC value continuously so you can find:

  - DRY_VALUE: the raw number when the sensor is completely dry (in air)
  - WET_VALUE: the raw number when the sensor is fully submerged in water

You'll plug those two numbers into irrigation.py afterward.

Usage:
    python3 calibrate.py

Press Ctrl+C to stop.
"""

import spidev
import time

MCP3008_CHANNEL = 0  # sensor is wired into MCP3008 channel 0

spi = spidev.SpiDev()
spi.open(0, 0)          # bus 0, device (CE) 0
spi.max_speed_hz = 1350000


def read_channel(channel: int) -> int:
    """
    Reads a single-ended channel (0-7) from the MCP3008 and returns
    a raw value from 0 to 1023 (10-bit resolution).

    The three bytes sent/received follow the MCP3008 datasheet's
    SPI protocol for single-ended reads:
      byte 1: start bit (1)
      byte 2: single-ended mode + channel number, shifted into position
      byte 3: dummy byte to clock out the result
    """
    adc = spi.xfer2([1, (8 + channel) << 4, 0])
    value = ((adc[1] & 3) << 8) + adc[2]
    return value


if __name__ == "__main__":
    print("Reading MCP3008 channel", MCP3008_CHANNEL)
    print("Leave sensor dry in air first, note the stable value.")
    print("Then dip sensor in water (up to the marked line, not past it),")
    print("note that stable value too. Ctrl+C to stop.\n")

    try:
        while True:
            raw = read_channel(MCP3008_CHANNEL)
            print(f"Raw ADC value: {raw}")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped. Record your DRY_VALUE and WET_VALUE now.")
    finally:
        spi.close()
