# SIMCom A7672E - datasheet notes (A7672X/A7670X Hardware Design V1.03) and LTE board rev B

## Module
- LTE Cat 1 (10 Mbit/s down / 5 Mbit/s up) + GSM/GPRS/EDGE. A7672E bands: LTE B1/3/5/7/8/20, GSM 900/1800. GNSS and Bluetooth optional per variant.
- 24 x 24 x 2.4 mm, 2.8 g, 124 pads (80 castellated LCC + 44 LGA). -30..+80 C normal, -40..+85 C extended.
- TX power: GSM900 33 dBm, DCS1800 30 dBm, LTE 23 dBm. Sensitivity GSM < -109 dBm.

## Power (the part that matters for Capsule)
| Item | Value |
|---|---|
| VBAT | 3.4-4.2 V, 3.8 V typ (abs max 4.8 V) - LiFePO4 needs the 3.8 V boost |
| Peak current | 2 A (GSM TX burst); drop must stay < 300 mV |
| Bulk capacitance | >= 300 uF if supply can deliver 2 A, else >= 600 uF |
| Decoupling at VBAT | 10 pF, 33 pF, 100 nF, 1 uF + 100 uF; VBAT trace >= 3 mm wide |
| Power-off leakage | 20 uA |
| Sleep / idle current | **TBD in the datasheet** - measure it (X-NUCLEO-LPM01A) |
| GSM talk | 320 mA (EGSM900, PCL5), 262 mA (DCS1800) |
| GPRS 2Rx/4Tx | 630 mA (EGSM900), 395 mA (DCS1800) |
| LTE Cat 1 TX @ 23 dBm | B1/B3 600 mA, B5 580 mA, B7 540 mA, B8 520 mA, B20 540 mA |
| VDD_1V8 out | 1.8 V, 50 mA max (powers the level translators) |
| VDD_2V8 out | 2.8 V, 50 mA max |
| USIM_VDD | 1.8 / 3.0 V auto, 50 mA |

Power modes: Sleep (AT+CSCLK=1 then DTR high; DTR low wakes; paging/SMS still received), Idle, Standby, Talk, Data, Minimum functionality (AT+CFUN=0), Flight (AT+CFUN=4), Power off (AT+CPOF or PWRKEY). Sleep needs USB disconnected, UART idle and software conditions met.
Timing: power on = PWRKEY low >= 50 ms; STATUS high after ~7 s, UART ready ~8 s, USB ~9 s. Power off = PWRKEY low >= 2.5 s (~2 s to shut down); wait >= 2 s before next power on. RESET low 2-2.5 s (emergency only). Do not cut VBAT without AT+CPOF/PWRKEY first (flash damage).
Voltage monitor: AT+CBC, AT+CVALARM, AT+CPMVT. Over/under-temperature auto shutdown outside -40/+85 C.

## Interfaces
- All I/O 1.8 V, abs max 2.0 V -> level shifting to the 3.3 V MCU is mandatory.
- Main UART 300 bps - 3.6864 Mbit/s (default 115200), RTS/CTS, CMUX (GSM 07.10). Debug UART, UART3 (921600 max).
- RI: 120 ms low on SMS, 60 ms on URC. USB 2.0 device only (firmware update/debug), 90 ohm differential.
- USB_BOOT: pull to GND before power-on + RESET -> forced download mode (opposite of Quectel).
- VBAT_ADC must use 680k/470k 1 % + 1 nF. GPADC 0-1.8 V, 9 bit.
- SIM: DATA has internal 4.7k pull-up; 22R series on RST/CLK/DATA, 100 nF + 33 pF on VDD, ESD at the holder.
- Antenna: 50 ohm, trace <= 20 mm, pi-match reserved; GNSS active-antenna supply on by default -> AT+CVAUXS=0 if GNSS unused.

## LTE board rev B (A7672E) - status
- Schematic: ERC 0/0, netlist verified, all signals as wires. Host header J1 pin-out unchanged (fits main-board J6).
- Footprint: LCSC C5370391 pad set, outer lands moved to SIMCom Fig.4 (0.6 x 2.0 mm at +-11.5 mm), two forbidden areas kept clear.
- Layout: boost on the bottom directly under the VBAT pins, VBAT_LTE as top + bottom copper pours, RF_ANT straight to the U.FL.
- DRC: 0 errors. Still to hand-finish (6 items): USB_BOOT (J4 pin 5) and LOG_TX (TP2) debug traces; VBAT_LTE pour fragments to tie with a short track/via; one GND top/bottom island.
- The earlier EG915U board (archived) had VBAT_LTE partly at 0.25 mm and SW at 0.2 mm - do not use it.

## Open-source code
- TinyGSM (A7672X supported, TLS): https://github.com/vshymanskyy/TinyGSM
- Zephyr cellular driver, binding simcom,a76xx (power/reset/DTR/RI/status GPIOs, CMUX power save): https://docs.zephyrproject.org/latest/build/dts/api/bindings/modem/simcom,a76xx.html
- LilyGO T-A76XX examples (MIT; A7670/A7608 + TinyGSM fork): https://github.com/Xinyuan-LilyGO/LilyGO-T-A76XX and https://github.com/lewisxhe/TinyGSM
- A76XX AT command manual V1.12: https://eicut.com/wp-content/uploads/2025/10/A76XX_Series_AT_Command_Manual_V1.12.pdf
- A76XX sleep mode application note: https://wirenboard.com/wiki/images/f/fe/A76XX_Series_Sleep_Mode_Application_Note_V1.03.pdf
- Note: Espressif esp_modem lists the A7670 only under known issues (CMUX exit), not as supported.
