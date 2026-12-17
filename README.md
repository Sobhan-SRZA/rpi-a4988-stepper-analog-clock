# Raspberry Pi Analog Clock with A4988 Stepper Motors

A real working **analog clock** controlled by a **Raspberry Pi**, using three **stepper motors** driven by **A4988** driver modules.  
Each motor independently controls the second, minute, and hour hands and stays synchronized with the system time.

---

## 📋 Table of Contents

- [Raspberry Pi Analog Clock with A4988 Stepper Motors](#raspberry-pi-analog-clock-with-a4988-stepper-motors)
  - [📋 Table of Contents](#-table-of-contents)
  - [📖 Overview](#-overview)
  - [✨ Features](#-features)
  - [🛠 Hardware Requirements](#-hardware-requirements)
  - [📌 Pin Configuration](#-pin-configuration)
  - [⚙️ How It Works](#️-how-it-works)
  - [💻 Software Requirements](#-software-requirements)
  - [🚀 Installation \& Usage](#-installation--usage)
  - [🔌 Proteus Simulation](#-proteus-simulation)
    - [Installing DRV8825 Library in Proteus](#installing-drv8825-library-in-proteus)
  - [📁 Project Structure](#-project-structure)
  - [🎥 Demo](#-demo)
  - [📝 Notes](#-notes)
  - [📄 License](#-license)

---

## 📖 Overview

This project turns a Raspberry Pi into the brain of a mechanical analog clock.  
Three bipolar stepper motors (driven by A4988 modules) move the second, minute, and hour hands with high precision using **1/16 microstepping**.

The software continuously reads the system time and moves each hand to the exact angular position required, creating a smooth and accurate analog clock.

- **Controller:** Raspberry Pi (any model with GPIO)
- **Motor Drivers:** A4988 (or compatible DRV8825)
- **Motors:** 3 × NEMA 17 (or any 1.8° stepper motor)
- **Language:** Python 3
- **Library:** RPi.GPIO
- **Simulation:** Proteus 8

---

## ✨ Features

- Real-time synchronization with Raspberry Pi system clock
- Independent control of second, minute, and hour hands
- 1/16 microstepping for smooth and precise movement
- Automatic synchronization on startup (hands move to current time)
- Shared control pins (ENABLE, SLEEP, RESET, Microstep) to save GPIO pins
- Clean shutdown (motors disabled on exit)
- Proteus simulation included

---

## 🛠 Hardware Requirements

| Component               | Quantity | Description                     |
| ----------------------- | -------- | ------------------------------- |
| Raspberry Pi            | 1        | Any model with 40-pin GPIO      |
| A4988 Driver Module     | 3        | Stepper motor drivers           |
| Stepper Motor (NEMA 17) | 3        | 1.8° / 200 steps per revolution |
| Power Supply 12V–24V    | 1        | For motors (VMOT)               |
| Power Supply 5V         | 1        | For Raspberry Pi & logic        |
| Jumper Wires            | -        | Connections                     |
| Breadboard / PCB        | 1        | Optional                        |

> **Note:** You can also use DRV8825 drivers (a Proteus library is included in `docs/`).

---

## 📌 Pin Configuration

| Function        | GPIO (BCM) | Description                       |
| --------------- | ---------- | --------------------------------- |
| Second STEP     | 17         | Step pulse for second hand        |
| Second DIR      | 27         | Direction for second hand         |
| Minute STEP     | 18         | Step pulse for minute hand        |
| Minute DIR      | 19         | Direction for minute hand         |
| Hour STEP       | 20         | Step pulse for hour hand          |
| Hour DIR        | 21         | Direction for hour hand           |
| ENABLE (shared) | 22         | Active-LOW enable for all drivers |
| SLEEP (shared)  | 23         | Active-HIGH sleep control         |
| RESET (shared)  | 24         | Active-LOW reset                  |
| MS1 (shared)    | 5          | Microstep select 1                |
| MS2 (shared)    | 6          | Microstep select 2                |
| MS3 (shared)    | 13         | Microstep select 3                |

**Microstepping Mode:** MS1 = MS2 = MS3 = HIGH → **1/16 microstep**  
→ 200 × 16 = **3200 steps per revolution**

---

## ⚙️ How It Works

1. On startup, all three drivers are initialized (wake up + reset + set 1/16 microstep).
2. The program calculates the exact microstep position for each hand based on the current system time.
3. Motors move from position 0 (12:00:00) to the current time (initial sync).
4. Every second, the program recalculates the target positions and moves only the required steps.
5. Hands always move in the clockwise direction for natural clock behavior.

**Position Calculation:**
- Second hand: `(seconds / 60) × 3200`
- Minute hand: `((minutes + seconds/60) / 60) × 3200`
- Hour hand: `((hour % 12 + minutes/60) / 12) × 3200`

---

## 💻 Software Requirements

- Raspberry Pi OS (or any Linux with Python 3)
- Python 3.7+
- `RPi.GPIO` library

```bash
sudo apt update
sudo apt install python3-rpi.gpio
```

---

## 🚀 Installation & Usage

1. Clone the repository:
   ```bash
   git clone https://github.com/Sobhan-SRZA/rpi-a4988-stepper-analog-clock.git
   cd rpi-a4988-stepper-analog-clock
   ```

2. Connect the hardware according to the pin configuration table.

3. Run the clock:
   ```bash
   python3 firmware/analog-clock.py
   ```

4. The hands will automatically move to the current time and start running.

5. Press `Ctrl + C` to stop the program cleanly (motors will be disabled).

---

## 🔌 Proteus Simulation

A complete Proteus 8 simulation is included:

📁 `proteus/analog-clock.pdsprj`

### Installing DRV8825 Library in Proteus

The simulation uses the **DRV8825 Stepper Motor Driver** library. Follow these steps to install it:

1. Download the library from this repository:
   - File location: [`docs/DRV8825 Stepper Motor Driver Library for Proteus V1.0.zip`](./docs/DRV8825%20Stepper%20Motor%20Driver%20Library%20for%20Proteus%20V1.0.zip)

2. Extract the ZIP file. You will see two folders:
   - `LIB`
   - `MODELS`

3. Copy the contents to your Proteus installation directory:

   **For Proteus 8 (most common path):**
   ```
   C:\Program Files (x86)\Labcenter Electronics\Proteus 8 Professional\
   ```

   - Copy all files from the extracted `LIB` folder →  
     `C:\Program Files (x86)\Labcenter Electronics\Proteus 8 Professional\DATA\LIBRARY`

   - Copy all files from the extracted `MODELS` folder →  
     `C:\Program Files (x86)\Labcenter Electronics\Proteus 8 Professional\DATA\MODELS`

4. Restart Proteus completely.

5. Open the simulation file:
   ```
   proteus/analog-clock.pdsprj
   ```

6. The DRV8825 components should now appear correctly.

> **Tip:** If Proteus is installed in a different location, just search for the `LIBRARY` and `MODELS` folders inside the Proteus installation directory.

---

## 📁 Project Structure

```
rpi-a4988-stepper-analog-clock/
├── firmware/
│   └── analog-clock.py          # Main Python script
├── proteus/
│   └── analog-clock.pdsprj      # Proteus 8 simulation
├── docs/
│   ├── demo.png                 # Screenshot
│   ├── demo.mp4                 # Demo video
│   ├── rpi-a4988-stepper-analog-clock.pdf
│   └── DRV8825 Stepper Motor Driver Library for Proteus V1.0.zip
├── LICENSE
└── README.md
```

---

## 🎥 Demo

![Demo Screenshot](./docs/demo.png)

📹 [Watch Demo Video](./docs/demo.mp4)

<video src="./docs/demo.mp4" controls></video>

---

## 📝 Notes

- Make sure the Raspberry Pi system time is correct (use NTP).
- Power the motors from a separate 12V–24V supply (do **not** power motors from the Pi).
- Connect all grounds together (Raspberry Pi GND + A4988 GND).
- The current position is tracked in software only. After power loss, the hands must be manually set to 12:00:00 before starting the program, or you can add limit switches / homing later.
- Pulse timing is tuned for both real hardware and Proteus simulation.

---

## 📄 License

This project is licensed under the **MIT License**.  
See the [LICENSE](LICENSE) file for details.

---

**Author:** Sobhan Rasoulzadeh Asl  
**GitHub:** [Sobhan-SRZA](https://github.com/Sobhan-SRZA)
