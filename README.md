![images1-1](docs/Pico_Logo.png)

[![cht](https://img.shields.io/badge/lang-cht-green.svg)](README.cht.md)
[![en](https://img.shields.io/badge/lang-en-red.svg)](README.md)

> [!TIP]
> 中文說明請點選上方![image](https://img.shields.io/badge/lang-cht-green.svg)連結

# PicoBETH
PicoBETH (Raspberry Pico Badminton Electronic Tension Head) is an open-source project that allows hobbyist stringers who enjoy stringing but only have mechanical stringing machines (drop-weight, manual crank) to create their own electronic tensioning head. If you have basic programming skills, this project can be easily completed.

> Design philosophy: Economical, Intuitive, Accurate 

## Current Main Functions and Features

The current firmware version is **v3.00**. For full instructions, see the [Operation and Settings Guide](docs/1.Operation_and_Settings_Guide.md).

> [!WARNING]
> **v3.00A is currently a test version.** If you run into problems, update `main.py` to go back to [v2.93](https://github.com/206cc/PicoBETH/blob/v2.93/main.py), and report the problem in [Discussions](https://github.com/206cc/PicoBETH/discussions).

> [!NOTE]
> **About tennis rackets:** I do not normally string tennis rackets. The high tension used for tennis has only been through cyclic tensioning reliability tests, so I lack real stringing experience. If you run into problems stringing tennis rackets with PicoBETH, please report them in [Discussions](https://github.com/206cc/PicoBETH/discussions). Including your set tension and the linear stage, load cell and driver models will make the cause easier to find.

Stringing My Badminton Racket (DIY Time-lapse)

[![DEMO VIDEO2](https://img.youtube.com/vi/RFc14mfGkBw/0.jpg)](https://www.youtube.com/watch?v=RFc14mfGkBw)

### Functions
- **LB/KG display and setting** (one unit at a time)
- **Pre-Stretch**, with an adjustable [pre-stretch relax value](docs/1.Operation_and_Settings_Guide.md#pre-stretch-relax-value-ps-relax)
- **Constant-Pull system**
- **Knot function**
- **Tension profiles (PF)** to save and quickly switch between common settings
- **Manual tension adjustment during tensioning**
  - Fine-tuned in **0.5 LB** increments (0.5 KG in KG units)
- **Tension calibration**
- **Stringing timer**
- **Tension counter and boot counter**
- **Pull speed with 9-speed selection**
- **Buzzer volume** with three levels, or off
- **Hardware test, reliability test and system log**, all on the LCD
- Tension range **from 15 LB**, with the upper limit depending on the **ball screw stage** and **load cell**
  - The default limit is 35 LB. For tennis rackets, see [Maximum Tension Setting](docs/1.Operation_and_Settings_Guide.md#9-2-maximum-tension-setting)

### Features
- **0.05LB High Precision**
  - Lifetime calibration-free under stable conditions. 
  - Requires a SparkFun HX711 with 80Hz enabled.
  - [Demo video](https://youtu.be/VatD7uEJkGc)
- **Low Power Consumption**
  - Only needs a DC 19V 4A power supply.
- **Real-time UPS Redundancy (Uninterruptible Power Supply)**
  - Uses 5 x 18650 batteries, enough to finish at least one racket.
- **Compact and Space-Saving**
  - Dimensions: approximately 38(L) × 15(W) × 15(H) cm, Weight: 3.5 kg 
- **Simple structure, low cost, and easy maintenance**
  - All components are easy to source and inexpensive
- **High durability**
  - Over 1 million tension reliability test cycles have been completed (2024/8 to 2024/12/28) with no hardware failures detected. [1 Million Cycles Video](https://youtube.com/shorts/kR_JLVGHwB8)

> [!CAUTION]  
> **Required mpython version: 1.25.0**
> Tests have shown that in **mpython version 1.26.0 and later**, stepper motor performance is approximately **30% slower** compared to version **1.25.0**.  
> If the **MR value** displayed in [System Information](docs/1.Operation_and_Settings_Guide.md#system-information) (`1-6 System Info`) is between **1.10 and 1.25**, it indicates normal operation (mpython 1.25.0).  
> If the MR value is around **0.8x**, it usually indicates that you are using a newer mpython version (1.26.0 or later); for the best and most stable performance, please use mpython 1.25.0.
>
> **See detailed explanation and downgrade guide:** [MicroPython 1.25 Guide](docs/2.Hardware_Setup.md#micropython-125-requirement)

> [!IMPORTANT]
> **From v3.00 on, the DM542C (Type A) is the recommended first choice of stepper motor driver.** Too many of the TB6600 drivers on the market are of poor quality. Some users have reported this, and I have run into it myself. For tennis rackets, set the current DIP switches on the driver to maximum. See [Stepper Motor Drivers](docs/2.Hardware_Setup.md#stepper-motor-drivers).

## What's New in v3.00

- The settings menu now uses ZeroBETH-style pages 1-1 to 1-7
- New [tension profiles (PF)](docs/1.Operation_and_Settings_Guide.md#tension-profiles-pf)
- The display unit is now either LB or KG
- The buzzer now has Off / L1 / L2 / L3 volume levels
- The reliability test can run a badminton or tennis range (the tennis range needs a 50kg load cell)

For a full comparison, see [Main Changes from v2.93](docs/1.Operation_and_Settings_Guide.md#main-changes-from-v293). For update steps, see [Firmware Update](docs/3.Maintenance_and_Logs_Guide.md#firmware-update).

> [!CAUTION]
> When installing or updating, make sure the Pico has `main.py`, and a `src` folder containing `hx711.py`, `lcd_api.py`, `pico_i2c_lcd.py` and `pico_i2c_lcd2.py`.

### Wi-Fi OTA Discontinued

v3.00 removes the Wi-Fi OTA online update. The Pico has limited memory, and downloading update files over HTTPS is prone to problems, so the firmware is now updated from a computer. OTA will be offered later for [PicoBETH-J](https://github.com/206cc/PicoBETH/discussions/83), which uses the Pico 2.

## Development Project Plan

| Project Item                         | Progress    | Remarks                                                                                                                                                                                                                                 |
| ------------------------------------ | ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PicoBETH v3.00 | Testing | A full update of the user interface, with new tension profiles (PF) and a redesigned settings menu, and Wi-Fi OTA removed. Function and stability testing is in progress. |
| PicoBETH-J                             | In Development | A parallel development version of PicoBETH that retains the original core principles of being economical, intuitive, and accurate, while moving toward a more standardized, highly integrated, and easier-to-build and maintain hardware design. It includes redesigned mechanical structures, PCBs, wiring, and power distribution. See: [PicoBETH-J Development Discussion](https://github.com/206cc/PicoBETH/discussions/83) |
| DM542 Series Stepper Motor Driver Testing | Completed | This test replaced the TB6600 with DM542, DM542C, and DM542S to evaluate noise reduction and assess their suitability for the project. See: [Hardware Setup, Procurement, and Maintenance](docs/2.Hardware_Setup.md#stepper-motor-drivers) |
| Porting to Raspberry Pi Zero              | Discontinued | This task involved replacing the original Raspberry Pi Pico with a Raspberry Pi Zero and migrating the code accordingly. For details, see the project page: [https://github.com/206cc/ZeroBETH/](https://github.com/206cc/ZeroBETH/). Development has been discontinued due to significant performance improvements in PicoBETH. |
| 3D Printed Lightweight Tennis Version | Completed | Within the HW3D structure, a 50KG load cell and an SGX 1605 sliding platform will be used to perform a cyclic tension reliability test ranging from 55 to 65 LB. The test concluded after over 430,000 cycles due to a tension sensing error reported by the load cell.                |
| Pico 2 Compatibility                 | Completed   | Due to the impact of the **RP2350-E9 bug**, it has been confirmed that direct usage is not possible. Please refer to [`branch/pico2-issue`](https://github.com/206cc/PicoBETH/tree/branch/pico2-issue) for more details. |
| Reliability Testing                  | Completed   | The HW1 tension test reached 1 million cycles with no hardware failures, marking the completion of the test.                                                                                                                           |
| Tennis Racquet Compatibility         | Completed   | Within the HW2 structure, a 50KG load cell and a GX80 1605 sliding platform were used to conduct a cyclic tension reliability test at 75 to 85 LB. The test concluded after over 870,000 cycles when the load cell experienced metal fatigue fracture. |
| 3D-Printed Clip Head                 | Completed   | Due to the poor durability of the clamping piece, development has been discontinued.                                                                                                        |

> [!NOTE]
> If you are interested in the development of **PicoBETH-J**, follow Instagram [@picobeth_](https://www.instagram.com/picobeth_/). Development logs, build progress, and testing updates for PicoBETH-J will mainly be shared there.

## Background
A year ago, due to company club activities, I started playing badminton. Although my badminton skills weren't great, I became fascinated with stringing. I purchased a drop-weight stringing machine and initially planned to buy an electronic tensioning head. However, I later thought about using my knowledge to create this project on the Raspberry Pico, incorporating a load sensor, several microswitches, and buttons.

**PicoBETH Family**
![img_hw_family](docs/img_hw_family.jpg)

**HW 1.5 machine** (Old version, no longer updated) [How to make step by step](https://youtu.be/uJVE3YFJtJA)
![img_final_machine](docs/img_final_machine.jpg)

![PicoBETH HW 1.5](docs/img_HW1.5_3D.jpg)  
[View 3D Model on Tinkercad](https://www.tinkercad.com/things/5FHNO85KUK4-picobeth-hw-15-for-badminton-stringing?sharecode=hBukCj4giq4Q9J8Fq-s8H5lIKzbYCcOiwuyQ-TE8oRA)

**HW 2.0 machine** 
![img_final_machine](docs/img_final_machine_hw2.jpg)

![PicoBETH HW 2.0](docs/img_HW2.0_3D.jpg)  
[View 3D Model on Tinkercad](https://www.tinkercad.com/things/gW2eyW052h4-picobeth-hw-20-for-badminton-stringing?sharecode=Maq9iaeRmlb3yHHCTIYZC1jmwOv0plqlq70pMMMWHQw)

**HW 3D Print machine** (Fully 3D-Printed)
![HW3DP](docs/img_HW3DP.jpg)

![PicoBETH HW 3D-Printed Version](docs/img_HW3DP_3D.jpg)  
PicoBETH HW 3D-Printed Version branch [`branch/3d-printed`](https://github.com/206cc/PicoBETH/tree/branch/3d-printed)

**Stringing demonstration video**

[![VIDEO](https://img.youtube.com/vi/mMpsa_LFCbM/0.jpg)](https://www.youtube.com/watch?v=mMpsa_LFCbM)

# Warning
If the structure of your badminton stringing machine is not strong enough, I strongly advise against continuing with this project. A weak fixed platform can deform during tensioning, causing the racket frame to become round and the tension to decrease. Eventually, the machine will compensate for the tension, creating a vicious cycle that will ultimately lead to the racket breaking.

> [!CAUTION]
> Extremely important: If your stringing machine is of a simple type, please make sure to reinforce the structure.

# Additional Documentation

- [Operation and Settings Guide](docs/1.Operation_and_Settings_Guide.md)
- [Hardware Setup, Procurement, and Maintenance](docs/2.Hardware_Setup.md)
- [Maintenance and Logs Guide](docs/3.Maintenance_and_Logs_Guide.md)
- [FAQ (Frequently Asked Questions)](docs/4.FAQ.md)
- [Pico Stringing Pattern](docs/5.Pico_Stringing_Pattern.md)
- [Research Lab](docs/6.Research_Lab.md)

# Improvement Branches

| Branch Name                     | Description                      |
|----------------------------------|----------------------------------|
| [`imp/beadclip-btn@jpliew`](https://github.com/206cc/PicoBETH/tree/imp/beadclip-btn%40jpliew) | Improved Bead Clip Activation Button |
| [`branch/3d-printed`](https://github.com/206cc/PicoBETH/tree/branch/3d-printed) | HW 3D-Printed Version                |
| [`branch/tennis`](https://github.com/206cc/PicoBETH/tree/branch/tennis) | Compatible with Tennis Racquets  |
| [`branch/pico2-issue`](https://github.com/206cc/PicoBETH/tree/branch/pico2-issue) | Pico2 issue              |

# Support
If you encounter any issues during the production process, feel free to leave a comment on the YouTube tutorial video. If you complete the project, you're also very welcome to share photos of your finished product in [GitHub Discussions](https://github.com/206cc/PicoBETH/discussions).

# Acknowledgements

- [HX711 Driver Module for Raspberry Pi Pico](https://github.com/endail/hx711-pico-mpy)
- [2004 I2C LCD Module for Raspberry Pi Pico](https://github.com/T-622/RPI-PICO-I2C-LCD)

# License

- **Source Code**: Licensed under the Apache License 2.0
- **Hardware Design**: Distributed under the CERN Open Hardware Licence v2 - Weakly Reciprocal
