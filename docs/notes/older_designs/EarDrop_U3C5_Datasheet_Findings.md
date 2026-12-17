# EarDrop: STM32U3C5CIT6Q datasheet findings

Source: STM32U3C5xx datasheet DS15096 Rev 3. Checked 8 Oct 2026 against earlier assumptions in the MCU selection discussion.

## 1. PDM / microphone interface
- ADF1: one serial interface (SITF0) and one filter (DFLT0); supports PDM; has a sound activity detector (SAD); DMA to RAM (sec. 3.26).
- ADF1 pins on LQFP48: PB3 = ADF1_CCK0, PB4 = ADF1_SDI0 (same pins as the U5 rev A plan).
- SAI1 also supports PDM ("up to 4 microphone pairs"; only D[3:1], CK[2:1] available). On LQFP48: SAI1_CK1 on PA3 or PB8; SAI1_D1 on PA10, D2 on PA15, D3 on PB15.
  - SAI works in Run/Sleep only, and PDM-to-PCM decimation is done in software (HSP can help). Usable for a second mic during an active capture, not for sleep listening.

## 2. Low-power listening: corrected assumption
- ADF1 is autonomous in Stop 0 / Stop 1 only, not Stop 2 (Table 9, sec. 3.9.1).
- In Stop 2, GPDMA1 serves only LPUART1, I2C3, LPTIM1, LPTIM3, LPTIM4 (Table 9 note 10).
- Consequence: the localisation-ready mode (ADF + DMA ring buffer running) must use Stop 1, not Stop 2.

Typical currents, SMPS, 3.3 V, 25 °C:

| Mode | 8 KB SRAM2 retained | All SRAM retained |
|---|---|---|
| Stop 1 (Table 47) | 79 µA | 99 µA |
| Stop 2 (Table 52) | 4.6 µA | 7.6 µA |

- ADF1 dynamic current in Stop 1/2 on SMPS: 0.55 µA/MHz (Table 66), negligible.
- Temperature: Stop 2 at 55 °C is about 3x the 25 °C value (14 µA / 21 µA); at 85 °C about 9x. Relevant for a sun-exposed capsule.

### Impact
- Detect-only mode (T5838 AAD wake, MCU in Stop 2/3): U3C5 is fine and lowest power.
- Localisation-ready mode: about 100 µA MCU + 120 µA mic (low-power mode). MCU is about 0.33 mW, about 28 J/day, larger than the mic's about 19 J/day.
- To verify: the STM32U5 lists ADF1 + LPDMA1 as autonomous in Stop 2 (SmartRun domain). If confirmed in the U575 datasheet, the U5 listens continuously at single-digit µA and wins this mode outright.

## 3. Pins: LQFP48 SMPS (Figure 6)
- 33 GPIO in total: PA0–PA15, PB0, PB1, PB3–PB8, PB13–PB15, PC13–PC15, PH0, PH1, PH3-BOOT0.
- Not available on the SMPS 48-pin: PB2, PB9–PB12 (lost to VLXSMPS, VDDSMPS, VSSSMPS, VDD11).
- After SWD (PA13/14), LSE (PC14/15) and BOOT0 (PH3): 28 application GPIOs (PH0/PH1 usable if no HSE).

## 4. 1.8 V I/O: correction
- VDDIO2 (1.08–3.6 V independent I/O supply) powers port G only, which is not bonded on 48-pin packages.
- Keep the TXU0204 level translator for the 1.8 V T5838, or run the whole MCU at 1.8 V (VDD 1.71–3.6 V).

## 5. HSP
- Supported by CubeAI for full network generation (sec. 3.18); uses dedicated SRAM4.
- HSP is not functional in voltage scaling range 2 (Caution, sec. 3.13). Inference must run in range 1, which draws higher current during bursts.

## Open actions
1. Check the U575 datasheet: is ADF1 + LPDMA1 autonomous in Stop 2, and what is the current?
2. Decide the default listening mode (detect-only vs localisation-ready), because it decides U3C5 vs U5.
3. Bench on NUCLEO-U3C5ZI-Q: Stop 1 + ADF + DMA ring buffer current; Stop 2/3 + AAD wake current.
4. Pin map in CubeMX for STM32U3C5CIT6Q within 28 application GPIOs.
