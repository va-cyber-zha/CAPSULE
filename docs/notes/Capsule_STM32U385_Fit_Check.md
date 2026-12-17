# Capsule: is the STM32U385CG enough for a master or slave? (19 Nov 2026)

Source: STM32U385xx datasheet DS14830 Rev 4 (Sept 2026), Table 1, Tables 45/47, sections 3.25 (ADF), low-power mode tables. Compared with `Capsule_U3C5_Capabilities_and_Functions.md` and `Capsule_Slave_Main_RevA_notes.md`.

## Part number
STM32 U3 85 **C** **G**: C = 48 pins (LQFP48 / UFQFPN48), G = 1 MB flash. R = 64 pins. The slave rev A board uses STM32U3C5**RI**T6Q (64 pins, 2 MB).

## U385 vs U3C5
| Item | U385 | U3C5 |
|---|---|---|
| Core | M33 + FPU + DSP, 96 MHz | same |
| Flash / SRAM | 1 MB / 256 KB (SRAM1 192 + SRAM2 64) | 2 MB / 640 KB |
| ADF | 1 serial interface + 1 filter + SAD, autonomous in Stop 0/1 | same |
| HSP (FFT/NN accelerator) | **none** | yes |
| Stop 1 SMPS, 3.3 V, 25 °C | 58 µA (8 KB) / 65 µA (all SRAM) | 79 / 99 µA |
| Stop 2 | 3.8 / 4.5 µA | 4.6 / 7.6 µA |
| GPIOs, SMPS package | CG 33, RG 47 | RI 47-ish (rev A uses 45 + 2 free) |
| SDMMC | listed for CG/RG (Table 1; CMD-dir not on SMPS) | none on 48-pin |

ADF is not a reason to pick U385 over U3C5: both have the same ADF block. U385's real advantages: lower Stop 1/2 current and probably lower cost.

## Verdict
- **Slave, function-wise: yes.** ADF capture + SAD wake, 2 s pre-trigger in SRAM2, yes/no gate (rules or very small CNN on CPU), FLAC 1 s snippet, LoRa/FSK, GNSS, flash all fit.
- **Slave, CG (48-pin): no, pins.** Rev A pin map needs 45 GPIOs; CG SMPS has 33. Use **STM32U385RG** (64-pin, 47 GPIOs) – check its pin table against rev A before swapping.
- **Master: marginal.** No HSP and 256 KB SRAM limit the ML model (int8 tiny CNN of tens of KB is OK; anything larger is not). Collecting 1 s snippets (~22.8 kB each) from 6+ slaves plus buffers is tight → use the W25Q128 / external PSRAM over OCTOSPI as working storage. Master also adds LTE UART + control pins (~4–5) → on 64 pins with HaLow, pins run out; drop HaLow on the master or share buses.
- If the master's ML stays "TBD"/heavier: keep U3C5 on the master (same family, same firmware structure), or U385 + external ML part.

## Mouser EU check (19 Nov 2026, qty-1)
Part-number decoding: package letter after flash letter: T = LQFP, U = UFQFPN, I = UFBGA, Y = WLCSP; trailing Q = SMPS version. U3B5 = U3C5 without the crypto core/CCB (same HSP, 640 KB SRAM).

| Part | Package | Price | Stock |
|---|---|---|---|
| STM32U3C5RIT6Q (rev A part) | LQFP64, SMPS | 9.17 € | 960 |
| STM32U3B5RIT6Q | LQFP64, SMPS, no crypto | 8.14 € | 98 |
| STM32U3C5RIT6 | LQFP64, no SMPS | 8.40 € | 961 |
| STM32U385RGI6Q | **UFBGA64**, SMPS | 6.79 € | 2,532 |
| STM32U385KGU6 | UFQFPN32 | 6.49 € | 8,621 |
| NUCLEO-U3C5ZI-Q | dev board | 28.02 € | 322 |

- The only stocked 64-pin U385 is BGA → not hand-solderable, needs different layout; saving ≈ 2.4 €/chip is not worth it. LQFP64 U385 (RGT6Q) not in the list.
- Decision suggestion: keep **STM32U3C5RIT6Q** on rev A (no redesign). STM32U3B5RIT6Q is a ≈1 € cheaper option if the hardware crypto is not needed (verify pinout is identical before swapping).
- Buy a NUCLEO-U3C5ZI-Q for the Stop 1 + ADF current bench test.

## Bench to confirm
Stop 1 + ADF kernel clock current on U3C5/U385; CNN size/latency on M33 without HSP; pin compatibility of any swap with rev A.
