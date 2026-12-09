# ESP32 Focus Timer

A dedicated physical Pomodoro timer built with an ESP32 and MicroPython. It sits on your desk and uses LEDs to show your current session so you do not have to check a phone or computer screen.

## Features

- Standalone operation on boot via MicroPython
- Three LED indicators:
  - Red: Focus
  - Green: Short Break
  - Yellow: Long Break
- Single physical push button to start and pause the timer
- Automatic stage cycling (Long Break triggers after every 4th Focus session)
- Local web server on Port 80 to view status and customize session lengths from any device on the network

## Hardware

- ESP32 Development Board
- 3 LEDs (1 Red, 1 Green, 1 Yellow)
- 3x 220-ohm Resistors
- 1x Tactile Push Button
- Breadboard and Jumper Wires
- USB-C Cable

## Wiring

| Component | ESP32 Pin | Ground Connection |
| :--- | :--- | :--- |
| Red LED (Focus) | GPIO 25 | Through 220-ohm resistor to GND |
| Green LED (Short Break) | GPIO 26 | Through 220-ohm resistor to GND |
| Yellow LED (Long Break) | GPIO 27 | Through 220-ohm resistor to GND |
| Push Button (Start/Pause) | GPIO 32 | Directly to GND |

flowchart LR
    subgraph ESP32["ESP32 Dev Board"]
        P25["GPIO 25"]
        P26["GPIO 26"]
        P27["GPIO 27"]
        P32["GPIO 32 (Internal PULL_UP)"]
        GND["GND"]
    end

    ```mermaid
flowchart LR
    subgraph ESP32["ESP32 Dev Board"]
        P25["GPIO 25"]
        P26["GPIO 26"]
        P27["GPIO 27"]
        P32["GPIO 32 (Internal PULL_UP)"]
        GND["GND"]
    end

    R_LED(["Red LED (Focus)"])
    G_LED(["Green LED (Short Break)"])
    Y_LED(["Yellow LED (Long Break)"])

    R1["220Ω Resistor"]
    R2["220Ω Resistor"]
    R3["220Ω Resistor"]

    BTN{{"Push Button (Start/Pause)"}}
    GND_RAIL(("Common GND Rail"))

    P25 -->|Anode +| R_LED -->|Cathode -| R1 --> GND_RAIL
    P26 -->|Anode +| G_LED -->|Cathode -| R2 --> GND_RAIL
    P27 -->|Anode +| Y_LED -->|Cathode -| R3 --> GND_RAIL
    P32 --> BTN --> GND_RAIL
    GND_RAIL --- GND
```

## Setup

1. Flash MicroPython onto the ESP32 if it is not already installed.
2. Open `main.py` and enter your Wi-Fi credentials:
```python
wifiSsid = "SSID"
wifiPassword = "Password"
```
4. Upload `main.py` to the board (replace `/dev/ttyUSB0` with your port):
```bash
mpremote connect /dev/ttyUSB0 cp main.py :main.py

```
5. Reset the board and check the serial output for its IP address:
```bash
mpremote connect /dev/ttyUSB0 reset
mpremote connect /dev/ttyUSB0

```



## Usage

* **Start / Pause:** Press the physical button on the breadboard. All LEDs turn off when paused.
* **Change Timer Lengths:** Open `http://<ESP32_IP>` in a browser on the same Wi-Fi network, enter your preferred minutes for Focus, Short Break, and Long Break, and click **Save and Reset**.
* **Defaults:** 25 min Focus, 5 min Short Break, 15 min Long Break. Custom settings reset to defaults if the board loses power.
