# Capsule: STM32U3C5CIT6Q capabilities and the functions we need

Source: STM32U3C5xx datasheet DS15096 Rev 3 (June 2026), checked 30 Oct 2026. Page/table numbers are from that datasheet.
Extends `EarDrop_U3C5_Datasheet_Findings.md` (8 Oct). Items that correct or add to it are in section 4.
Everything here is for the LQFP48 SMPS part (STM32U3C5CIT6Q). Numbers are typical at 3.3 V, 25 °C, SMPS, unless stated.
Reference-manual (RM) items are marked "RM" because the datasheet does not describe them.

## 1. Chip at a glance

| Item | Value |
|---|---|
| Core | Arm Cortex-M33 + FPU (single precision) + DSP instructions + TrustZone, up to 96 MHz, 395 CoreMark (p.1) |
| Memory | 2 MB flash (2 banks, ECC, 10k cycles); 640 KB SRAM = SRAM1 192 + SRAM2 64 + SRAM3 320 + SRAM4 64 (p.10, 13) |
| Accelerator | HSP: FFT/DCT/filter library (70+ functions, RFFT up to 4096 points) and int8 neural-network ops (2D/depthwise/pointwise conv), sequencer with up to 37 sequences, CubeAI support (p.33) |
| Audio | ADF1: one serial interface (PDM/SPI/Manchester) and one filter (Sinc4/5, reshape, HPF, gain, 24-bit), sound-activity detector (SAD), one trigger input, DMA (p.38). SAI1 with PDM for up to 4 mic pairs (p.55) |
| Analog | 2× 12-bit ADC (2.5 Msps, ENOB 10.9 typ), 2 DAC channels, 2 op-amps with PGA (GBW 1.6 MHz), 2 ultra-low-power comparators |
| Timers | TIM1 (adv.), TIM2/3/4 (32-bit), TIM12/15/16/17, TIM6/7, LPTIM1-4, RTC with LSE, 2 watchdogs (Table 1, 12) |
| Comms on 48 pin | 4× SPI, 4× I2C, 2× I3C, USART1-3, UART4, LPUART1, 2× FDCAN, USB FS, OCTOSPI (single/dual/quad only). **No SDMMC** (Table 1) |
| Security | TrustZone, secure boot/SFI, 2× AES (one side-channel resistant; ECB/CBC/CTR/GCM/CCM), PKA, SHA, TRNG, 96-bit UID, 512 B OTP, 3 tamper pins on this package |
| Supply | 1.71–3.6 V, -40 to +105 °C ambient, SMPS option (VDD11/VLXSMPS/VDDSMPS pins on this package) |
| Package | LQFP48 7×7 mm; 33 GPIOs on the SMPS version |
| Run current | 12 µA/MHz (while(1), 48 MHz, range 2); 15.5 µA/MHz CoreMark at 48 MHz range 2; 20 µA/MHz CoreMark at 96 MHz range 1 (Table 36) |

## 2. Power modes: what stays alive (Tables 8, 9, 47, 52, 58, 68)

| Mode | Current, 8 KB SRAM2 / all SRAM | Wake-up to code (typ, MSI 48 MHz) | What still works |
|---|---|---|---|
| Stop 1 | 79 / 99 µA | 8.2 µs | Autonomous with DMA: ADF1, GPDMA1, SPI1-4, I2C1-4, I3C, USART/LPUART, LPTIM1-4, DAC S&H. Also COMP, OPAMP, VREFBUF |
| Stop 2 | 4.6 / 7.6 µA | 25.5 µs | Only LPTIM1/3/4, LPUART1, I2C3 (+ GPDMA for those), COMP. **No ADF**, no OPAMP/DAC/VREFBUF |
| Stop 3 | 2.1 / 4.2 µA | 32 µs | Wake only from WKUP pins, RTC/TAMP, IWDG, I3C reset pattern. No LPTIM, no COMP |
| Standby | about 0.4–0.5 µA (Table 61) | restarts from reset | WKUP pins, RTC, tamper; optional SRAM2 retention |

- Temperature: Stop 2 (8 KB) is 4.6 µA at 25 °C, 14.0 µA at 55 °C (3×), 42.7 µA at 85 °C (9×). Stop 1 at 85 °C is 493 µA (6×).
- At 3.3 V, per day: Stop 1 (8 KB) 22.5 J, Stop 1 (all SRAM) 28.2 J, Stop 2 (8 KB) 1.3 J, Stop 3 (8 KB) 0.6 J. These are MCU rail energy only, without mic, converter loss or the items in section 4.
- Wake-up latency of the MCU (8–32 µs) is negligible next to the T5838's about 6 ms from AAD trigger to valid data. Choose the mode by what stays alive, not by MCU wake time.
- Stop 3 vs Stop 2 saves about 0.7 J/day, under 1 % of the 97 J/day member budget (Architecture rev C). Stop 3 loses LPTIM and COMP, so Stop 2 is the better default if we want the wake timestamp.

## 3. Capsule functions mapped to U3C5 resources

| Function | U3C5 resource | Works in | Verdict and notes |
|---|---|---|---|
| T5838 PDM capture | ADF1 SITF0 + DFLT0, pins PB3 = CCK0, PB4 = SDI0 | Run, Sleep, Stop 0/1 | Fits. One mic only (one filter). PB3/PB4 are also JTDO/NJTRST at reset: use SWD only (lose SWO trace) |
| Second mic | SAI1 PDM (CK1 on PA3 or PB8, D1 PA10, D2 PA15, D3 PB15) | Run, Sleep only | Software decimation (HSP can help). For active capture only, not sleep listening |
| Sound-activity wake in sleep | ADF1 SAD | Stop 0/1 | Designed for "speech-like" signals, parameters programmable (p.38). Must be tested on gunshot and chainsaw (Task 2) |
| Wake on mic AAD pin | WKUP pins | Stop 1/2/3 | WKUP1-8 are on PA0 (1), PA4 (2), PA1 (3), PA2 (4), PA3 (5), PA5 (6), PA6 (7), PA7 (8); also PB5 (6), PB6 (3), PB7 (4), PB8 (5). 15 WKUP pins on this package, max 8 used at once (Table 1 note). Stop 3 needs a WKUP pin; Stop 2 can use any EXTI pin |
| Wake timestamp (30.5 µs) | LPTIM1/3 input capture clocked from LSE | Stop 2 | LPTIM1_CH2 on PA1, LPTIM1_CH1 on PA14 (SWCLK) / PB3 / PB4 (ADF pins), LPTIM3_CH1/CH2 on PB0/PB1. PB0/PB1 clash with OCTOSPI quad (section 5) |
| Pre-trigger ring buffer | GPDMA1 (12 channels, linked list) + retained SRAM2 | Stop 1 | 64 KB SRAM2 holds 2.0 s of 16 kHz/16-bit mono. All 640 KB holds 20 s. Retention cost in Stop 1 about +2 µA for SRAM2 (scaled from Stop 2 per-block data) and +20 µA for all SRAM (Table 47) |
| Features and gate (log-mel, rules, tiny CNN) | M33 + FPU + CMSIS-DSP; HSP + CubeAI | Run, Sleep | HSP works only in voltage range 1 (p.20) and not in Stop modes (Table 9). Range 1 costs about 29 % more per cycle than range 2 (20 vs 15.5 µA/MHz CoreMark). Whether HSP pays off depends on cycle savings (bench). HSP uses SRAM4 exclusively |
| GNSS PPS to audio sample time | TIM2/3/4 (32-bit) input capture in Run; ADF1 trigger input | Run | RM: how to capture PPS in the same time base as the PDM clock (shared kernel clock, or ADF trigger). Not described in the datasheet |
| LoRa SX1262 | SPI (SPI2 on PB13/PB14/PB15 avoids the OCTOSPI/SPI1 pins) + EXTI for DIO1, GPIO for BUSY/NRST | SPI autonomous in Stop 0/1 | Fits |
| GNSS and LTE links | USART1/2/3, UART4, LPUART1 | LPUART1 receives with DMA in Stop 2 | Fits. LPUART1 on PA2/PA3 or PA9/PA10 |
| Clip storage | OCTOSPI1 quad (no octal on this part), or SPI | Run | See "No SDMMC" in section 4. Internal 2 MB flash holds about 1 min at 16 kHz/16-bit, writes at 1.4 mA, 37 ms + 12 ms erase per 4 KB page, 10k cycles, and program/erase need range 1 (p.10): not suitable for clips |
| Battery/supply monitoring | ADC + VBAT/4 internal channel; external divider for the main cell | Run | No VREFBUF on this package: ADC reference is VDDA (see section 4) |
| Authenticated/encrypted uplink | AES-GCM/CCM, TRNG, PKA (ECDSA), unique key in SAES, 96-bit UID | Run | All in hardware; useful if the base must trust capsule reports |
| Enclosure-open / removal alarm | 3 tamper pins, work in Standby/VBAT | Stop 1-3, Standby | Optional extra, no added parts besides a switch |
| Periodic "sniff" schedule | RTC wake-up timer (LSE) | Stop 2/3, Standby | RTC in Stop 2 costs about +0.5 µA (5.1 vs 4.6 µA) |
| Low-power analog trigger (custom AFE option) | COMP ultra-low-power mode | Stop 1/2 | 0.38 µA typ static, 4 µs typ / 7.5 µs max propagation delay, offset ±8 mV typ (Table 105). OPAMP stops at Stop 1 |

## 4. New findings and corrections to the 8 Oct notes

1. **ADF kernel clock is not free.** ADF1 itself is 0.55 µA/MHz in Stop 1/2 (Table 66), but its kernel clock (MSIK, from MSIRC1) draws 23.3 µA + 0.15 µA/MHz on SMPS when running (Table 76, p.150), about 23.8 µA at 3.072 MHz. That is +0.08 mW, about +6.8 J/day at the rail, on top of the 79–99 µA Stop 1 figure. The table is labelled "range 1, continuous mode", so the real Stop 1 value must be benched. The "about 100 µA" MCU figure for localisation-ready mode is probably closer to 120 µA before the mic.
2. **Exact audio clocks are available from the LSE.** MSIRC1 in PLL mode with a 32.768 kHz crystal gives 3.072, 6.144, 12.288 and 24.576 MHz (Table 76, p.148). 3.072 MHz is a clean PDM clock for 16 kHz (decimate by 192) or 48 kHz (by 64). Without PLL mode the MSI is ±0.7 % at 30 °C. This bears on Task 1 (sample rate) and on TDoA: a free-running 1 % clock error shifts time bases, so either use the LSE PLL mode or latch counters on GNSS pulses. MSI PLL mode itself adds some current (6.5 µA when disabled with PLL accuracy retention): bench.
3. **No SDMMC on the CI (48-pin) part** (Table 1). Task 6 lists microSD as an option: it would have to run in SPI mode on a normal SPI port, or we would need a larger package. OCTOSPI on this part is single/dual/quad only, which is enough for a W25Q128 NOR.
4. **No VREFBUF/VREF+ on LQFP48** (Table 1: internal voltage reference buffer "No" for CI). ADC readings track VDDA. Use the internal VREFINT channel and its factory calibration value (Table 11) to correct battery readings.
5. **The earlier Stop 1/Stop 2 numbers and the ADF/Stop 2 finding are confirmed** (Tables 9, 47, 52, 58; note 10 on p.26: in Stop 2 GPDMA1 serves only LPUART1, I2C3, LPTIM1/3/4).
6. **HSP, flash program/erase and the 96 MHz clock all need voltage range 1** (p.10, p.20). Any design that logs to internal flash or uses HSP lives in range 1.

## 5. Pin planning on LQFP48 SMPS (verified on Table 21 pages 74-76 and 90-92)

- Free application GPIOs after SWD (PA13/PA14), LSE (PC14/15) and BOOT0 (PH3): 28.
- ADF: PB3 (CCK0), PB4 (SDI0). Both are JTAG pins at reset.
- OCTOSPI quad: CLK PA3, NCS PA2 or PA4, IO0 PB1, IO1 PB0, IO2 PA7, IO3 PA6. This uses LPUART1 (PA2/PA3), SPI1 (PA6/PA7) and LPTIM3 capture (PB0/PB1) pins. A plain SPI NOR on another SPI frees these.
- SAI1 second-mic pins are listed in section 3.
- Not bonded on this package: PB2, PB9-PB12.
- VDDIO2 (1.08 V I/O supply) applies to port G only, not bonded here: keep the level translator for the 1.8 V T5838, or run the whole MCU at 1.8 V.

## 6. Open items and bench tests

1. Measure Stop 1 + ADF (MSIK at 3.072 MHz, PLL mode on and off) + DMA ring buffer current on the NUCLEO-U3C5ZI-Q with the X-NUCLEO-LPM01A. Decide detect-only vs localisation-ready listening on the measured number.
2. Check in the RM: how the GNSS PPS and the audio sample counter share a time base; ADF trigger sources; ADF/SAD parameter ranges.
3. Check the CubeAI supported-operator list against the candidate tiny CNN before committing to the HSP.
4. Measure the SAD's response to recorded gunshots and chainsaws (Task 2).
5. Compare with the STM32U5 (ADF autonomy in Stop 2): still unchecked against the U575 datasheet.
6. Pin map in CubeMX within the 28 free GPIOs, including the OCTOSPI vs LPTIM3/LPUART1/SPI1 choices above.

Sources: STM32U3C5xx datasheet DS15096 Rev 3, June 2026 (Table 1; Tables 8, 9; Tables 36, 47, 52, 58, 66, 68, 76, 79, 95, 97, 105; Table 21 and Table 22/23 alternate functions; pp.10, 20, 33, 38).
