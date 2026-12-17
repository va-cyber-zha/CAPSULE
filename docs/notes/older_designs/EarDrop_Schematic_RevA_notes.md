# EarDrop capsule – KiCad schematic, Rev A (single sheet, 29 Sep 2026)

Open `EarDrop.kicad_pro` in KiCad 7 or newer. KiCad 8/9 will offer to upgrade the files; accept.

## Layout

A single A1 sheet (`EarDrop.kicad_sch`). Each circuit sits in its own dashed, titled rectangle:

| Block | Contents |
|---|---|
| 1 Power | USB-C + USBLC6, BQ25170 LiFePO4 charger (3.60 V, 500 mA), PTC + PMOS reverse protection, TVS, MAX17260 gauge (optional), TPS63900 3.3 V, TPS7A02 1.8 V, TPS22917 GNSS switch, VBAT divider, power flags |
| 2 MCU | STM32U575CIT6, decoupling, 32.768 kHz LSE, W25Q128JV QSPI flash, SWD 2x5 1.27 mm, status LED |
| 3 Acoustic front end | 2x T5838 (shared PDM CLK/DATA), TXU0204 translator, differential piezo |
| 4 LoRa radio and GNSS | E22-900M22S + U.FL with pi match, MAX-M10S + U.FL |
| 5 Sensors and I2C | H3LIS331DL, SHT40, DRV5032FB, I2C pull-ups |
| Design notes | Build variants, firmware notes, open items |

Blocks connect through net labels (global labels). The power nets are:
- GND
- +3V3 (TPS63900)
- +1V8 (TPS7A02)
- VBUS
- VBAT (after the sense resistor)
- VBAT_CELL (after the protection)
- +3V3_GNSS (switched)

## STM32U575CIT6 pin map (from ST open pin data)

| Pin | Port | Function | Net |
|---|---|---|---|
| 2 | PC13 | WKUP2 | MIC_WAKE |
| 3/4 | PC14/PC15 | LSE | LSE_IN / LSE_OUT |
| 5 | PH0 | GPIO | GNSS_EN |
| 6 | PH1 | GPIO | LED_STATUS |
| 10 | PA0 | WKUP1 | HALL_N |
| 11 | PA1 | TIM2_CH2 (32-bit capture) | GNSS_PPS |
| 12/13 | PA2/PA3 | LPUART1 TX/RX (runs in Stop) | GNSS_RXD / GNSS_TXD |
| 14 | PA4 | OCTOSPIM_P1_NCS | QSPI_NCS |
| 15 | PA5 | ADC1_IN10 | VBAT_SENSE |
| 16/17/18/19 | PA6/PA7/PB0/PB1 | OCTOSPIM_P1_IO3/IO2/IO1/IO0 | QSPI_IO3..0 |
| 20 | PB2 | EXTI | ACC_INT1 |
| 21 | PB10 | OCTOSPIM_P1_CLK | QSPI_CLK |
| 25–28 | PB12–PB15 | SPI2 NSS/SCK/MISO/MOSI | RF_* |
| 29/30 | PA8/PA9 | TIM1_CH1 / TIM1_CH2 (antiphase) | PIEZO_A / PIEZO_B |
| 31 | PA10 | EXTI | RF_DIO1 |
| 32/33 | PA11/PA12 | USB FS | USB_DM / USB_DP |
| 34/37 | PA13/PA14 | SWD | SWDIO / SWCLK |
| 38 | PA15 | GPIO | RF_NRST |
| 39 | PB3 | ADF1_CCK0 | MIC_CLK (SWO not available) |
| 40 | PB4 | ADF1_SDI0 | MIC_DATA |
| 41 | PB5 | GPIO | MIC_THSEL |
| 42/43 | PB6/PB7 | I2C1 | I2C_SCL / I2C_SDA |
| 44 | PH3 | BOOT0 | 10k to GND |
| 45 | PB8 | GPIO | RF_BUSY |
| 46 | PB9 | GPIO | RF_RXEN |

All 37 GPIOs are used.

## Changes from BOM rev 0.2 (to carry into rev 0.3)

- 16 MHz HSE crystal **removed**: no free pins. The MSI runs PLL-locked to the LSE, and the timestamp is taken from TIM2 capture of the PPS.
- TPS22917 load switches: **only one**, on the GNSS rail. The SX1262 sleeps at 0.6 µA and the SHT40 idles at 0.08 µA, so their switches are dropped. RF_EN, SNS_EN and MIC_EN are no longer needed.
- E22 TXEN is driven by the SX1262's own DIO2 (per the Ebyte manual), and the MCU drives RXEN. Set `SetDio2AsRfSwitchCtrl` in firmware, and pull RXEN low before TX.
- Added: CC resistors, charge LED, TVS, fuel-gauge NTC, pi-match footprint on the LoRa antenna, and a 10k pull-up on RF_NSS.

## Lite-slave build (same PCB)

DNP on slaves:
- MAX-M10S, the GNSS U.FL connector, and the +3V3_GNSS caps (TPS22917 optional);
- H3LIS331DL and its caps;
- MAX17260, its REG/BATT caps and the NTC. The 10 mΩ Rsense stays fitted.

## Open items before layout

1. **Custom footprints to draw:**
   - `EarDrop:TDK_T5838_LGA-7_3.5x2.65mm`, from the T5838 datasheet land pattern, with the acoustic port hole through the PCB;
   - `EarDrop:Ebyte_E22-900M22S`, from the Ebyte manual drawing (22 castellated pads, 14×20 mm).
2. **LSE load caps:** 10 pF assumes a crystal with CL = 7 pF and ~3 pF stray. Recompute for the part you buy.
3. **Charge current:** ISET 604 Ω gives ≈ 500 mA (K_ISET 300 AΩ). Adjust to the cell rating.
4. **ERC:** the checks here were done on the exported netlist. KiCad 7's command-line tool has no ERC and KiCad 8 couldn't be installed in this environment. Run *Inspect → Electrical Rules Checker* once in your KiCad. Expected results:
   - warnings only for the custom-footprint links;
   - possibly a "power pin not driven" warning, if a PWR_FLAG was missed. Flags are placed on GND, VBUS, VBAT and VBAT_CELL.
5. **Back-powering:** keep MCU pins to the GNSS module (GNSS_RXD) low or analog while GNSS_EN is low.
