# Irrigation System - Setup Guide
 
This document covers everything from flashing the Raspberry Pi OS through installing the required software dependencies. It does not cover wiring, code, or how to run the project. Those are separate documents.
 
## Prerequisites
 
- Raspberry Pi Zero 2 W
- A microSD card (8GB or larger)
- A computer with an SD card reader
- Your home WiFi network name and password
## Step 1: Install Raspberry Pi Imager
 
1. Go to raspberrypi.com/software on your main computer.
2. Download and install Raspberry Pi Imager for your operating system.
3. Insert the microSD card into your computer.
## Step 2: Choose the operating system
 
1. Open Raspberry Pi Imager.
2. Click "Choose Device" and select Raspberry Pi Zero 2 W.
3. Click "Choose OS" and select Raspberry Pi OS (other) then Raspberry Pi OS Lite (64-bit).
4. Click "Choose Storage" and select your microSD card. Double check this is the correct drive before continuing, since it will be erased.
## Step 3: Configure settings before writing
 
This step is critical. Do not skip it, and do not skip any field inside it.
 
1. Click the gear icon, or "Edit Settings" if using a newer version of Imager.
2. Under the General tab:
   - Set a hostname. Example: irrigation-pi
   - Set a username and password. Write these down somewhere. Newer Raspberry Pi OS versions do not have a default "pi" user, so whatever you type here is your actual login going forward.
   - Configure your WiFi SSID and password.
   - Set your locale and timezone if prompted.
3. Under the Services tab:
   - Enable SSH.
   - Choose "Use password authentication" unless you already have an SSH key set up and know how to use it.
4. Save the settings.
## Step 4: Write the image
 
1. Click "Write" or "Save" to begin flashing.
2. Confirm any warning about erasing the card.
3. Wait for the process to finish and verify.
4. Once complete, safely eject the card from your computer.
## Step 5: Boot the Raspberry Pi
 
1. Insert the microSD card into the Raspberry Pi Zero 2 W.
2. Power on the Pi.
3. Wait two to three minutes for the first boot to complete. The first boot takes longer than normal because the system is expanding the filesystem and applying your settings.
## Step 6: Connect over SSH
 
1. On your main computer, open a terminal.
2. Run the following, replacing "yourusername" with the username you set in Step 3, and "irrigation-pi" with the hostname you set:
```
ssh yourusername@irrigation-pi.local
```
If you can't ssh to your raspberry pi try with the ip assigned to it:
```
ssh yourusername@<ip-address>
```
 
3. If this is the first connection, you may be asked to confirm the host key. Type yes and press enter.
4. Enter the password you set in Step 3 when prompted.
If this does not work, see the Troubleshooting section at the end of this document before moving forward.
 
## Step 7: Enable the SPI interface
 
The sensor communicates with the Pi using SPI, which is turned off by default.
 
1. Once connected over SSH, run:
```
sudo raspi-config
```
 
2. Navigate to Interface Options.
3. Select SPI.
4. Select Yes to enable it.
5. Exit raspi-config, saving changes when prompted.
6. Reboot the Pi:
```
sudo reboot
```
 
7. Wait a minute, then reconnect over SSH using the same command from Step 6.
## Step 8: Verify SPI is active
 
After reconnecting, run:
 
```
ls /dev/spi*
```
 
You should see output listing spidev0.0 and spidev0.1. If nothing is listed, SPI was not enabled correctly. Repeat Step 7.
 
## Step 9: Update the system
 
```
sudo apt update
sudo apt upgrade -y
```
 
This may take several minutes on a first boot. Let it finish completely.
 
## Step 10: Install Python tools
 
```
sudo apt install python3-pip python3-venv -y
```
 
## Step 11: Create a virtual environment
 
A virtual environment keeps this project's Python packages separate from anything else installed on the Pi later.
 
```
python3 -m venv ~/irrigation-env
```
 
## Step 12: Activate the virtual environment
 
```
source ~/irrigation-env/bin/activate
```
 
Your terminal prompt should now show "(irrigation-env)" at the start of the line. This confirms the environment is active. You will need to run this activation command again every time you reconnect and want to work on this project.
 
## Step 13: Install required Python packages
 
With the virtual environment active:
 
```
pip install spidev RPi.GPIO
```
 
## Setup complete
 
At this point the Raspberry Pi is flashed, connected to WiFi, reachable over SSH, has SPI enabled, and has the required Python packages installed. The next document covers copying the project files onto the Pi and running them.
 
---
 
## Troubleshooting
 
### ssh command returns "Permission denied"
 
This means the Pi was reached but the username or password was wrong.
 
- Confirm you are using the exact username you typed in Step 3, not "pi". Newer Raspberry Pi OS versions do not create a default "pi" user.
- Confirm you are typing the password correctly. Note that the terminal will not show any characters or dots while you type the password. This is normal.
- If you do not remember the username or password you set, the most reliable fix is re-flashing the SD card starting from Step 2, and writing down the credentials this time before writing the image.
### ssh command returns "Connection refused"
 
This means the Pi was reached but SSH is not running on it.
 
- This usually means SSH was not enabled in Step 3. Re-flash the card and make sure the "Enable SSH" option is checked under the Services tab before writing the image.
### ssh command returns "Connection timed out" or cannot resolve hostname
 
This means the Pi was not reached at all, even though you may be able to ping it by IP.
 
- Try connecting using the Pi's IP address directly instead of the hostname:
```
ssh yourusername@192.168.x.x
```
 
- Confirm the Pi and your computer are on the same network.
- Some networks or routers block the ".local" hostname resolution. Using the IP address directly works around this.
### "ls /dev/spi*" shows nothing after enabling SPI
 
- Confirm the reboot in Step 7 actually completed before checking again.
- Re-run raspi-config and confirm SPI shows as enabled under Interface Options.
