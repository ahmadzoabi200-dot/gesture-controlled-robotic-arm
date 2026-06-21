# Gesture-Controlled Robotic Hand

> Final engineering project — *פרויקט גמר, תכן הנדסי: זרוע רובוטית*
> A wearable glove drives a servo-actuated robotic hand in real time: bend a finger, and the matching finger on the robotic hand bends with it.

![The complete build: robotic hand on its stand (left) and the sensor glove (right)](docs/images/build-overview.jpg)

The glove carries one flex sensor per finger. As you bend your fingers, those analog readings are digitized, streamed over Wi-Fi to a second controller, and turned into servo motion on a physical robotic hand. The whole system is battery-powered and was built and tested end to end.

---

## How it works

The system is split across **two Raspberry Pi controllers** connected over Wi-Fi:

```mermaid
flowchart LR
    G["Flex sensors<br/>(one per finger)"] -->|"analog 0–5 V"| ADC["MCP3008<br/>10-bit ADC"]
    ADC -->|SPI| Z["Raspberry Pi Zero W<br/>data acquisition"]
    Z -->|"TCP/IP over Wi-Fi"| P["Raspberry Pi 3B+<br/>processing"]
    P -->|PWM| S["MG90s servos<br/>robotic hand"]
    PB["Power bank"] -. power .-> S
```

1. **Acquisition (Raspberry Pi Zero W, glove side).** The flex sensors are analog, so their voltages are read through an **MCP3008** ADC over SPI. The Pi Zero W collects the four channel voltages and sends them as a comma-separated string over a **TCP socket**.
2. **Processing (Raspberry Pi 3B+, hand side).** A TCP server receives the voltages, maps each one to a discrete bend level, and drives the corresponding servo. All four servos are updated concurrently.

The two flowcharts below come straight from the project documentation:

| Acquisition (Pi Zero W) | Processing (Pi 3B+) |
| --- | --- |
| ![Acquisition flowchart](docs/images/flowchart-acquisition.png) | ![Processing flowchart](docs/images/flowchart-processing.png) |

---

## Hardware

| Component | Qty | Role | Key specs |
| --- | --- | --- | --- |
| Flex sensor | 4 | Sense finger bend | ~25 kΩ flat, 45–125 kΩ bent, 0–5 V |
| MCP3008 | 1 | Analog-to-digital converter | 10-bit SAR, 8 channels, SPI, 3.3 V, 200 ksps |
| Raspberry Pi Zero W | 1 | Data acquisition (TCP client) | Reads the ADC, transmits over Wi-Fi |
| Raspberry Pi 3B+ | 1 | Processing (TCP server) | Receives data, drives the servos |
| MG90s servo | 4 | Actuate the robotic fingers | Metal gears, 4.8–6 V, 0.1 s/60°, ~13.4 g |
| Power bank | 1 | External power | Supplies the servos / system |
| Sensor glove + 3D-printed hand | 1 | Mechanical structure | — |

### Wiring (from the source)

**MCP3008 → Raspberry Pi Zero W (SPI)**

| MCP3008 | Pi Zero W |
| --- | --- |
| Hardware SPI (CLK / MISO / MOSI) | `board.SCK` / `board.MISO` / `board.MOSI` |
| Chip select | `board.D5` (GPIO 5) |
| Channels `P0`–`P3` | Flex sensors 1–4 |

**Servos → Raspberry Pi 3B+ (PWM)**

| Servo | GPIO |
| --- | --- |
| 1 | GPIO 18 |
| 2 | GPIO 12 |
| 3 | GPIO 13 |
| 4 | GPIO 19 |

Servo pulse width range: `0.0006 s`–`0.0023 s`. Network link: **TCP port 12345**.

### Electrical schematic

![Electrical schematic](docs/images/schematic.png)

---

## Engineering challenges solved

These were the three core problems identified and solved during development:

1. **The controllers can't read analog signals.** Flex sensors are analog, so an **MCP3008 ADC** was added over SPI to convert the readings to digital before the Pi processes them.
2. **The servos draw more current than a Pi can supply.** The servos are powered from an **external power bank** rather than from the Pi's regulator.
3. **Each flex sensor rests at a different voltage.** Readings are mapped through a defined voltage window (`0.1–0.9 V`) and quantized into discrete bend states, so different sensors produce consistent finger motion.

---

## Repository layout

```
gesture-controlled-robotic-arm/
├── src/
│   ├── flex_sensors.py    # Pi Zero W — reads the MCP3008 and sends voltages over TCP (client)
│   └── servo_motors.py    # Pi 3B+   — receives voltages over TCP and drives the servos (server)
├── docs/images/           # Diagrams and build photos
├── LICENSE
└── README.md
```

> The two files in `src/` are the original project code, unmodified. `flex_sensors.py` runs on the glove-side Pi Zero W; `servo_motors.py` runs on the hand-side Pi 3B+.

---

## Running it

The two programs run on the two different Raspberry Pis.

**Dependencies**

- Pi Zero W (`flex_sensors.py`): [`adafruit-blinka`](https://pypi.org/project/Adafruit-Blinka/), [`adafruit-circuitpython-mcp3xxx`](https://pypi.org/project/adafruit-circuitpython-mcp3xxx/), `RPi.GPIO`
- Pi 3B+ (`servo_motors.py`): [`gpiozero`](https://gpiozero.readthedocs.io/), [`pigpio`](https://abyz.me.uk/rpi/pigpio/)

**1. On the Raspberry Pi 3B+ (robotic hand / server)**

`servo_motors.py` uses the pigpio pin factory, so the pigpio daemon must be running:

```bash
sudo pigpiod
python3 src/servo_motors.py
```

It listens on `0.0.0.0:12345` and waits for the glove to connect.

**2. On the Raspberry Pi Zero W (glove / client)**

Set `server_ip` in `src/flex_sensors.py` to the IP address of the Pi 3B+, then run:

```bash
python3 src/flex_sensors.py
```

It connects to the server and streams the four flex-sensor voltages. Bending a finger now moves the matching servo on the robotic hand.

---

## Gallery

| Reading the flex sensors | Hand, servos & power bank | Full system in action |
| --- | --- | --- |
| ![Glove flex-sensor readings](docs/images/glove-flex-readings.jpg) | ![Hand, servos and power bank](docs/images/hand-servos-power.jpg) | ![Glove driving the robotic hand](docs/images/system-in-action.jpg) |

---

## Datasheets

- [Servo MG90s](https://www.electronicoscaldas.com/datasheet/MG90S_Tower-Pro.pdf)
- [Flex Sensor](https://www.sparkfun.com/datasheets/Sensors/Flex/flex22.pdf)
- [Raspberry Pi Zero W](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf)
- [Raspberry Pi Model 3B+](https://datasheets.raspberrypi.com/rpi3/raspberry-pi-3-b-plus-product-brief.pdf)
- [MCP3008 (ADC)](https://cdn-shop.adafruit.com/datasheets/MCP3008.pdf)

---

## Author

**Ahmad Zoabi** — solo engineering final project, Braude College of Engineering.
Supervisor: Alejandro Golichov.
