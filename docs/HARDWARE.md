# Hardware Architecture and Low-Level Protocol: Hanshow Stellar 2.13" & Polaris Pro 230SQ-N

This document describes the hardware architecture, pinouts, flash memory map, and display controller protocols for Hanshow Stellar Pro-213R-N-E4LW, Stellar-M3N-E31HA (HS_EL5102_1M_62_04, 250x122 BWR), Stellar-MFN@-E31A (HS_EL5102_1FM_60_00, 212x104 B/W freezer), and Polaris Pro 230SQ-N (HSEL3_02_30M_35, 250x122 4-color BWRY) electronic shelf labels.

Public Hanshow FCC filings confirm that Stellar Pro-213R-N, Stellar-M3N@, and Stellar-MN@ share the HS_EL5102_1M_62_04 PCB schematic. Hardware testing confirms that Fitipower JD79656 (`PB7=0` power switch, `PA1` active-low busy) ships on both Stellar-M3N@ and Stellar Pro-213R-N units, while other 250x122 batches use SSD1680 or UC8151/UC8252 with `PC5` display power switching. Stellar-MFN@-E31A combines a 212x104 SSD1680 B/W freezer panel (`PA1` active-high busy) with `PB7=0` active-low power switching, and Polaris Pro 230SQ-N uses `pinout_mode=1` with a 4-color JD79667 BWRY panel, `PB0` VBAT sensing, and no display power-enable GPIO.

---

## 1. SoC, Memory Architecture, and Physical Pad Layout

All supported boards use a Telink TLSR8359 SoC (TLSR8258 family, TC32 core, 24 MHz external crystal, 512 KiB internal SPI flash). On Polaris Pro 230SQ-N (HSEL3_02_30M_35), this SoC sits inside the HS9118 multi-die SiP alongside a 512 KiB SPI flash die (`0xEB6013`) and an integrated Shanghai Fudan NFC die, powered by two CR2450 cells in parallel. Out of hardware reset before crystal initialization, the MCU runs from its uncalibrated internal RC oscillator (~16.1-21.7 MHz). Total SRAM is 64 KiB (`0x840000..0x84FFFF`), of which only the lower 32 KiB (`0x840000..0x847FFF`) is retained across deep sleep (`DEEPSLEEP_MODE_RET_SRAM_LOW32K`).

On Polaris Pro 230SQ-N, the bottom-right programming cluster exposes four gold pads labeled `RST`, `TXD`, `RXD`, and `SWS` (`SWS` sits directly above `RXD`). `VCC` and `GND` are not part of that 4-pad group and connect separately at the battery terminals or labeled `VCC`/`GND` test points near the booster section.

Telink GPIO MMIO registers occupy 8 bytes per port starting at `0x00800580`. Firmware encodes GPIO pin identifiers as 16-bit constants `(port << 8) | bit_mask`, where `0x00xx` selects `PA`, `0x01xx` selects `PB`, `0x02xx` selects `PC`, and `0x03xx` selects `PD`. The output-enable register (`OEN`, offset `+2`) is active-low: clearing a bit (`0`) enables output drive, while setting a bit (`1`) places the pin in high-impedance input mode.

| Port | Base Address | +0 IN | +1 IE | +2 OEN (0=Out) | +3 OUT | +4 POL | +5 DS | +6 GPIO (1=GPIO) | +7 IRQ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PA` | `0x00800580` | `0x800580` | `0x800581` | `0x800582` | `0x800583` | `0x800584` | `0x800585` | `0x800586` | `0x800587` |
| `PB` | `0x00800588` | `0x800588` | `0x800589` | `0x80058A` | `0x80058B` | `0x80058C` | `0x80058D` | `0x80058E` | `0x80058F` |
| `PC` | `0x00800590` | `0x800590` | `0x800591` | `0x800592` | `0x800593` | `0x800594` | `0x800595` | `0x800596` | `0x800597` |
| `PD` | `0x00800598` | `0x800598` | `0x800599` | `0x80059A` | `0x80059B` | `0x80059C` | `0x80059D` | `0x80059E` | `0x80059F` |

---

## 2. 512 KiB SPI Flash Layout and Factory Data

Display waveforms live inside the display controller OTP, while board identity, panel geometry, serial strings, and RF crystal calibration reside above `0x78000` and are strictly read-only in ZBee213.

| Address Range | Purpose |
| :--- | :--- |
| `0x00000..0x2DFFF` | ZBee213 application firmware (184 KiB ceiling, `KNLT` header at `+0x08`) |
| `0x2E000..0x30FFF` | Custom image Slot A (12 KiB, 256-B header + LZ4/XOR payload) |
| `0x31000..0x33FFF` | Custom image Slot B (12 KiB, atomic A/B swap) |
| `0x34000..0x3FFFF` | Zigbee `NV_1` storage (wiped during initial flash to clear pre-existing bytes) |
| `0x40000..0x6DFFF` | Zigbee OTA staging bank (`0x40000..0x41FFF`, `0x46000..0x47FFF`, `0x4C000..0x4DFFF` wiped on initial flash) |
| `0x6E000..0x77FFF` | `CFG_PRE_INSTALL_CODE`, `CFG_FACTORY_RST_CNT`, `NV_2`, `MAC`, and `F_Cfg` (with `0x7F000` crystal cap copied to `0x77000`) |
| `0x78000..0x79FFF` | Read-only guard boundary |
| `0x7A000..0x7AFFF` | Stellar 2.13" factory panel record (`type=0x03`/`0x04` 250x122 131 DPI, `type=0x02` MFN 212x104 111 DPI), empty (`0xFF`) on Polaris |
| `0x7B000..0x7BFFF` | Factory configuration block |
| `0x7D000..0x7DFFF` | Tag barcode and serial ASCII record |
| `0x7E000..0x7EFFF` | Polaris Pro 230SQ-N panel record (`w=122`, `h=250`, `size=230`, `dpi=125`, `pinout_mode=1`, `panel_code=0x26`, `BUSY` polarity), empty (`0xFF`) on Stellar |
| `0x7F000..0x7FFFF` | RF 24 MHz crystal load-capacitor calibration byte (`0x50` on Pro-213R-N, `0x54` on MFN@-E31A and Polaris 230SQ-N) |

SPI flash chips commonly remain in Deep Power-Down out of reset and ship with 16-bit Status Register protection (`SR1` + `SR2`, mask `0x407C`, covering `BP` and `CMP` bits). Wired flashers must issue `0xAB` via raw Telink MSPI registers, wait 5 ms, clear both `SR1` (`0x01`) and `SR2` (`0x31` or 16-bit `0x01`), and verify `(status & 0x407C) == 0`. Never execute full chip erase (`0x60` / `0xC7`), and protect `0x78000..0x7FFFF` from writes or erases.

---

## 3. Complete Hardware Pinouts

### 3.1. Stellar 2.13" (`pinout_mode == 0`)

| Subsystem | Function | Pin | Pin ID | Polarity and Behavior |
| :--- | :--- | :--- | :--- | :--- |
| Display | `EPD_ENABLE` | `PB7` | `0x0180` | Active-LOW (`0` = ON) on JD79656 and Stellar-MFN@-E31A, Hi-Z with 1 MOhm pull-up when OFF |
| Display | `EPD_RESET` | `PD4` | `0x0310` | Active-LOW reset pulse |
| Display | `EPD_DC` | `PD7` | `0x0380` | `0` = command, `1` = data |
| Display | `EPD_CS` | `PB4` | `0x0110` | Active-LOW chip select |
| Display | `EPD_CLK` | `PB5` | `0x0120` | Software SPI Mode 0 clock, idles LOW, MSB first |
| Display | `EPD_MOSI` | `PB6` | `0x0140` | Bidirectional SPI data, switched to input for temperature reads after `0x40` / `0x1B` |
| Display | `EPD_BUSY` | `PA1` | `0x0002` | Active-LOW (`1` = idle) on JD79656/UC, Active-HIGH (`0` = idle) on SSD1680 and MFN, `IE=0` with 100 kOhm pull-down when OFF |
| RGB LED | `LED_RED` | `PD2` | `0x0304` | Active-LOW (`0` = ON, `1` = OFF) |
| RGB LED | `LED_GREEN` | `PD3` | `0x0308` | Active-LOW (`0` = ON, `1` = OFF) |
| RGB LED | `LED_BLUE` / `SWS` | `PA7` | `0x0080` | Active-LOW, shared with `SWS`, kept in `AS_SWIRE` with 1 MOhm pull-up during boot, idle, and sleep |
| NFC | `NFC_SDA` / `NFC_SCL` | `PC0` / `PC1` | `0x0201` / `0x0202` | Hardware I2C (100 kHz in ZBee213), 10 kOhm pull-up |
| NFC | `NFC_CS` / `NFC_IRQ` | `PC6` / `PC4` | `0x0240` / `0x0210` | `PC6` active-LOW during I2C, `PC4` active-LOW IRQ with `Level_Low` wakeup |
| Battery | `VBAT_ADC` | `PB3` | `0x0108` | External battery voltage sense (`SHL_ADC_VBAT = B3P`) |
| UART | `UART_TX` | `PB1` | `0x0102` | Debug TX pad |
| Auxiliary | `PC5`, `PA5`, `PB2` | `PC5`, `PA5`, `PB2` | `0x0220`, `0x0020`, `0x0104` | `PC5` is `EPD_ENABLE` on SSD1680/UC 250x122 batches, `PA5`/`PB2` kept low-leakage |

### 3.2. Polaris Pro 230SQ-N (`pinout_mode == 1`, HSEL3_02_30M_35)

| Subsystem | Function | Pin | Pin ID | Polarity and Behavior |
| :--- | :--- | :--- | :--- | :--- |
| Display | `EPD_PWR_EN` | None | - | No `EPD_ENABLE` GPIO (panel powered directly, `PB5`/`PC5`/`PA5`/`PB2` unused by EPD) |
| Display | `EPD_RESET` | `PD4` | `0x0310` | Active-LOW (H 20 ms, L 200 ms, H 20 ms, L 200 ms, H 20 ms) |
| Display | `EPD_DC` | `PB7` | `0x0180` | `0` = command, `1` = data (conflicts with HW `SPI_GPIO_GROUP_B6B7D2D7` `SPI_DI`, so bit-bang SPI is used) |
| Display | `EPD_CS` | `PD2` | `0x0304` | Active-LOW (`0` = selected), kept LOW continuously across `0x70`/`0x92` register reads |
| Display | `EPD_CLK` | `PD7` | `0x0380` | Software SPI Mode 0 clock |
| Display | `EPD_MOSI` | `PB6` | `0x0140` | Bidirectional SPI SDA |
| Display | `EPD_BUSY` | `PA1` | `0x0002` | Active-LOW (`1` = idle, `0` = busy), `IE=0` with 100 kOhm pull-down when idle |
| RGB LED | `LED_RED` / `LED_GREEN` | `PB4` / `PD3` | `0x0110` / `0x0308` | Active-LOW common-anode (10 kOhm pull-up in sleep) |
| RGB LED | `LED_BLUE` / `SWS` | `PA7` | `0x0080` | Active-LOW, shared with `SWS`, restored to `AS_SWIRE` with 10 kOhm pull-up (`PM_PIN_PULLUP_10K`) |
| NFC | `NFC_SDA` / `NFC_SCL` | `PC0` / `PC1` | `0x0201` / `0x0202` | Hardware I2C (`I2C_GPIO_GROUP_C0C1`) to integrated Fudan die (`0xA6` / 7-bit `0x53`) |
| NFC | `NFC_CS` / `NFC_IRQ` | `PC6` / `PC4` | `0x0240` / `0x0210` | `PC6` active-LOW during I2C (500-1000 us delay), `PC4` active-LOW IRQ |
| Battery | `VBAT_ADC` | `PB0` | `0x0101` | Internal/direct `B0P` SAR ADC (1/8 prescaler). Never define `USE_RC_VBAT` (even as `0`), because upstream `adc_drv.c` checks `#ifndef USE_RC_VBAT` and otherwise leaves `PB0` floating at 0 mV, triggering immediate deep sleep |
| NTC | `PA6` / `PB3` | `PA6` / `PB3` | `0x0040` / `0x0108` | Board thermistor divider, disabled (`IE=0`, 100 kOhm pull-down) in ZBee213 |
| Unused | `PC5`, `PD5` | `PC5`, `PD5` | `0x0220`, `0x0320` | `PC5` `IE=0` to avoid leakage. `PD5` reads `0` at reset, so `BUTTON1` input (`PD5_INPUT_ENABLE=0`, `BUTTON1_ON=1`) and `task_keys()` are disabled |

---

## 4. Display Geometry and Framebuffer Layout

Stellar 250x122 BWR tags use two 1-bpp planes of 4,000 bytes each (16 bytes/row x 250 rows, 6 trailing padding bits per row, `EPD_JD_X_MIRROR=1u`). Stellar-MFN@-E31A (212x104 B/W freezer) uses 2,756 bytes per plane (13 bytes/row x 212 rows, 0 padding bits, `EPD_SSD_X_MIRROR=1u`). Polaris Pro 230SQ-N packs 122x250 active pixels 2-bpp MSB-first into a 128x250 GRAM stride (32 bytes/row x 250 rows = 8,000 bytes on `CMD 0x10`: `00` Black, `01` White `0x55`, `10` Yellow `0xAA`, `11` Red `0xFF`).

---

## 5. Display Controller Sequences

### 5.1. JD79656 (250x122 BWR)

1. Drive `PB7=0` for 10 ms, toggle `PD4` (`0` 20 ms, `1` 20 ms, `0` 20 ms, `1` 60 ms), wait `PA1 == 1` (400 ms timeout).
2. Send analog trim: `0x4D (0x55)`, `0xF3 (0x0A)`, `0xE3 (0x88)`, `0xF8 (0x80)`, `0xB3 (0x42)`, `0xB4 (0x28)`, `0xAA (0xB7)`, `0xA8 (0x3D)`, `0xE9 (0x02)`, `0xB6 (0x11)`, `0x50 (0x57)`.
3. Send `0x40`, wait `PA1 == 1`, read 2 temp bytes on `PB6`, send `0x50 (0x97)`.
4. Stream 4,000 BW bytes on `0x10` (`1`=White, `0`=Black) and 4,000 Red bytes on `0x13` (`1`=Red), send `0x04`, wait `PA1 == 1`, send `0x12`, wait `PA1 == 1` (45 s timeout).
5. Shutdown: `0x31 (0x01)`, `0x30 (0x1F)`, `0x02`, wait `PA1 == 1`, `0x07 (0xA5)`, zero SPI pins, disable `PA1` input, float `PB7`.

### 5.2. Stellar-MFN@-E31A SSD1680 (212x104 B/W Freezer)

1. Drive `PB7=0`, pulse `PD4` reset, wait `PA1 == 0` (active-HIGH `BUSY`).
2. Send `0x12`, wait `PA1 == 0`, `0x18 (0x80)`, `0x22 (0xB1)`, `0x20`, wait `PA1 == 0`, `0x1B` + read 2 temp bytes on `PB6`.
3. Send geometry: `0x01 (0xD3, 0x00, 0x00)`, `0x11 (0x01)`, `0x44 (0x00, 0x0C)`, `0x45 (0xD3, 0x00, 0x00, 0x00)`, `0x3C (0x05)`, `0x21 (0x00, 0x80)`.
4. Stream 2,756 visible B/W bytes on `0x24` (`0`=Black, `1`=White) with `0x4E (0x00)` + `0x4F (0xD3, 0x00)`, zero-fill `0x26`, send `0x22 (0xC7)`, `0x20`, wait `PA1 == 0`.
5. Shutdown: `0x10 (0x01)`, zero SPI pins, disable `PA1` input, float `PB7`.

### 5.3. Polaris Pro 230SQ-N JD79667 (250x122 4-Color BWRY)

1. No `EPD_ENABLE` GPIO (`EPD_HAS_ENABLE=0`). Pulse `PD4`: H 20 ms, L 200 ms, H 20 ms, L 200 ms, H 20 ms, wait `PA1 == 1` (1,000 ms timeout).
2. Send `0x4D (0x78)`, `0xAE (0x8F)`, `0xBD (0x80)`. Keep `PD2` (`CS`) LOW across `0x70` + 3-byte read and, if `id[0] != 0x8E && != 0x89`, send `0xA2 (0x00, 0x0F, 0x09, 0x00, 0x01)`, read `0x92` (3 B with `CS=0`), and send `0xAD (0x1F)` if `otp[1] == 0xAD`. Then send `0xB6 (0x0F)`, `0x00 (0x07, 0x29)`, `0x01 (0x07, 0x00)`, `0x03 (0x10, 0x54, 0x44)`, `0x06 (0x07, 0x09, 0x22, 0x1F, 0x16, 0x2E, 0x23)`, `0x30 (0x08)`, `0x50 (0x37)`, `0xF0 (0x7D)`, `0x60 (0x02, 0x02)`, `0x61 (0x00, 0x80, 0x00, 0xFA)`, `0x65 (0x00, 0x00, 0x00, 0x00)`, `0xE3 (0x22)`, `0xE7 (0x1C)`, `0xE9 (0x01)`.
3. Send `0x41 (0x00)`, `0x40`, wait `PA1 == 1`, read 2 temp bytes on `PB6`, then stream 8,000 2-bpp bytes on `0x10` (32 B/row x 250 rows, `0x55` white pad for columns 122..127).
4. Send `0x04`, sleep 10 ms, wait `PA1 == 1` (5 s timeout), `0x12 (0x00)`, sleep 100 ms, poll `PA1 == 1` in `EPD_ZBee213_tick()` (45 s max), then `0x02 (0x00)`, wait `PA1 == 1`, `0x07 (0xA5)`, and zero SPI pins.

---

## 6. Cross-Revision Summary

| Feature | JD79656 (Pro-213R-N / M3N@) | MFN SSD1680 (Stellar-MFN@-E31A) | SSD1680 / UC (M3N@ / MN@) | Polaris Pro 230SQ-N (HSEL3_02_30M_35) |
| :--- | :--- | :--- | :--- | :--- |
| PCB | HS_EL5102_1M_62_04 | HS_EL5102_1FM_60_00 | HS_EL5102_1M_62_04 | HSEL3_02_30M_35 (HS9118 SiP) |
| Controller | Fitipower JD79656 | SSD1680 (B/W) | SSD1680 or UC8151/UC8252 | Fitipower JD79667 (`panel_code=0x26`) |
| `EPD_ENABLE` | `PB7`, active-LOW | `PB7`, active-LOW | `PC5` active-LOW (+ `PB7` on SSD1680) | None (`PB5`/`PC5` unused) |
| `EPD_BUSY` (`PA1`) | Active-LOW (`1`=idle) | Active-HIGH (`0`=idle) | Active-HIGH (SSD1680), active-LOW (UC) | Active-LOW (`1`=idle) |
| SPI (`CS`/`DC`/`CLK`/`MOSI`) | `PB4`/`PD7`/`PB5`/`PB6` | `PB4`/`PD7`/`PB5`/`PB6` | `PB4`/`PD7`/`PB5`/`PB6` | `PD2`/`PB7`/`PD7`/`PB6` (`pinout_mode=1`) |
| LED (`R`/`G`/`B`) | `PD2`/`PD3`/`PA7` | `PD2`/`PD3`/`PA7` | `PD2`/`PD3`/`PA7` | `PB4`/`PD3`/`PA7` (10 kOhm pull-ups) |
| `VBAT_ADC` | `PB3` (`B3P`) | `PB3` (`B3P`) | `PB3` (`B3P`) | `PB0` (`B0P`, `USE_RC_VBAT` undefined) |
| Framebuffer | 122x250 BWR (4,000 B/plane) | 104x212 B/W (2,756 B/plane) | 122x250 BWR (4,000 B/plane) | 122x250 BWRY (8,000 B 2-bpp) |
