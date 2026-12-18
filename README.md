# MerryMake Xmas Ring — a countdown, a Christmas Day celebration and a Boxing Day gift in one ring

A concentric ring of 37 WS2812 LEDs becomes a living Christmas decoration. 
The patterns are drawn as pictures, not just chases, because the LEDs form rings.
It is also a date-aware, driven by the XIAO ESP32C3's Wi-Fi clock, with a small state machine deciding what the ring shows. The XIAO ESP32C3 acts as the core controller which runs MicroPython firmware.


[![License: GPL v3](https://img.shields.io/badge/License-GPL_v3-blue.svg)](https://github.com/teamprof/ArduProf/blob/main/LICENSE)

<a href="https://www.buymeacoffee.com/teamprof" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 28px !important;width: 108px !important;" ></a>


It displays a blinking red "X" to indicate the RTC_UNSYNCED status until the clock synchronizes with NTP.
[![no-rtc](./assets/no-rtc.png)](https://github.com/teamprof/mpy-merrymake-xmas-ring/blob/main/assets/no-rtc.png)

It displays a blinking green cross to indicate the NOT_DECEMBER status during months other than December.
[![not-dec](./assets/not-dec.png)](https://github.com/teamprof/mpy-merrymake-xmas-ring/blob/main/assets/not-dec.png)

In December before Christmas it counts down like an advent calendar: a yellow arc of LEDs, one per day remaining, connected back to the centre LED, then the number of days left as large digits on the ring itself — tens digit in pink, ones digit in green, each shown for one second with a blank second between steps, and no leading zero under ten days.  

Each digit 0–9 is hand-mapped LED by LED to suit the ring geometry, rather than squeezed into a generic seven-segment font. 
[![digit0-9](./assets/digit0-9.png)](https://github.com/teamprof/mpy-merrymake-xmas-ring/blob/main/doc/assets/digit0-9.png)


In the final ten seconds before Christmas midnight it counts the seconds down in blue digits, then switches to Christmas Day mode.  

On Christmas Day (25 Dec) it runs a celebration loop — ringing bell, tree, wreath, candy cane and a fireworks finale, six seconds each. The bell's white clapper and three travelling outer LEDs start at 6 o'clock, sweep clockwise to 9 o'clock, back through the bottom to 3 o'clock, and return; counter-clockwise golden sparkles overlay only the tree and fireworks, leaving the bell, wreath and candy cane uncluttered.  

[![20s-before-xmas](./assets/20s-before-xmas.png)](https://youtube.com/shorts/-hT3vNei8_8)  


On Boxing Day (26 Dec) it switches to a calmer loop, seven seconds each, that opens with the gift box
- a single blue LED spiralling outward from the centre through the inner, middle and outer rings
- a gift-opening burst
- a white snowflake whose inner- and outer-ring LEDs rotate clockwise together
- a red wreath with its rotating green spoke and a warm amber centre pulse.
[![10s-before-boxing](./assets/10s-before-boxing.png)](https://youtube.com/shorts/uL3EQ7L3dLE)  



---
## Bill of materials (BOM)
1. [Seeed Studio XIAO ESP32C3](https://bit.ly/4zhsuZD)

2. Custom Ring WS2812 strip: We have built several ring strip units. Please contact us for procurement inquiries. 
[![led-strip](./assets/led-strip.png)](https://github.com/teamprof/mpy-merrymake-xmas-ring/blob/main/doc/assets/led-strip.png)


## Pin assignment
| Seeed Studio Xiao ESP32C3 pin | WS2812 ring strip module | remarks     |
| ---------------- | ---------- | ----------- |
| GPIO5            | IN         | WS2812 IN   |
| VUSB             | 5V         | 5V          |
| GND              | GND        | GND         |
| ---              | OUT        | WS2812 OUT  |



---
## Flash MicroPython firmware
- Download the pre-built MicroPython firmware for Seeed Studio XIAO ESP32C3
  - [Seeed Studio XIAO ESP32C3](https://micropython.org/download/SEEED_XIAO_ESP32C3/) 
    https://micropython.org/resources/firmware/SEEED_XIAO_ESP32C3-20260824-v1.29.0.bin

- Hold the **BOOT** button while connecting the device to your computer via USB, then release it once the device is in download mode.
- Flash the firmware by running the following command in your terminal:
```
esptool.py --chip esp32c3 --port /dev/ttyACM0 --baud 921600 write_flash 0x0 ./SEEED_XIAO_ESP32C3-20260824-v1.29.0.bin
```


---
## Clone the project repo
```
git clone https://github.com/teamprof/mpy-merrymake-xmas-ring.git
```
 
## Run the example  
- Install mpyProf by:  
```bash
cd mpy-merrymake-xmas-ring
mpremote mip install ./package.json
```
- Launch "Thonny IDE" and make sure it is connected to the device
- Upload the followings folders and files to the device  
 ```
  mpy-merrymake-xmas-ring/
  ├── peripherals/
  ├── threads/
  ├── utils/
  ├── ui/
  ├── app_context.py
  ├── app_event.py
  ├── app_ver.py
  ├── colors.py
  ├── main.py
  └── secrets.py
 ```

- Open the main.py file on root folder of the device
If everything goes smoothly, you should see the following screen.  
[![upload-esp32c3](./assets/upload-esp32c3.png)](https://github.com/teamprof/mpy-merrymake-xmas-ring/blob/main/assets/upload-esp32c3.png)

- Change the WiFi credentials according to your AP, by editing the secret.py file
 ```
 wifi = {
    "ssid": "<replace with WiFi SSID>",
    "password": "<replace with WiFi password>",
}
```
- Open the main.py file on Thonny
- Press F5 (Run current script)
[![run-esp32c3](./assets/run-esp32c3.png)](https://github.com/teamprof/mpy-merrymake-xmas-ring/blob/main/doc/assets/run-esp32c3.png)



**Inter-thread events communication**  
```mermaid
sequenceDiagram
    participant net as net
    participant app as app
    participant strip as strip

    net->>net: WiFi connected
    net->>net: Sync NTP

    net->>app: syncNTP
    app->>strip: timer1Hz, isSyncNTP

    strip->>strip: shows scenes and animation on LED strip
```

---

### Credits
- [MicroPython](https://micropython.org/download/SEEED_XIAO_ESP32C3/)
- [neopixel module](https://docs.micropython.org/en/latest/library/neopixel.html)
- [mpyprof package](https://pypi.org/project/mpyprof/)

---
### License
- The project is licensed under GNU GENERAL PUBLIC LICENSE Version 3
---

### Copyright
- Copyright 2026 teamprof.net@gmail.com. All rights reserved.
---


