# Hardware Specification: Hanshow `HS_EL5102_1M_62_04` (Stellar Pro-213R-N / Stellar-M3N / Stellar-MN@)

Complete hardware specification for **2.13" (`250x122` BWR)** Hanshow Stellar electronic shelf labels built on the **`HS_EL5102_1M_62_04`** PCB. Note that on many retail units the `"1M"` characters of the silkscreen are covered with black marker.

---

## 1. Core Platform and Memory Architecture

| Parameter | Specification |
| :--- | :--- |
| PCB Silkscreen | `HS_EL5102_1M_62_04` (`65.15 x 29.8 mm`, dual-sided) |
| Representative Models | `Hanshow Stellar Pro-213R-N-E4LW`, `Stellar-M3N-E31HA`, `Stellar-MN@` |
| SoC / Radio | Telink `TLSR8359F512ET32` (`TLSR8258` family, TC32 core, `24 MHz` XTAL; cold-boot RC clock `~16–22 MHz` before XTAL init, `2.4 GHz` IEEE 802.15.4 / BLE) |
| SRAM | `64 KiB` total (`0x840000..0x84FFFF`). Only the lower `32 KiB` (`0x840000..0x847FFF`) survives deep sleep (`DEEPSLEEP_MODE_RET_SRAM_LOW32K`) |
| SPI Flash | `512 KiB` (`0x00000..0x7FFFF`), commonly `0xEB6013` or `0x681013` |
| Display Panel | `2.13"` 3-color **BWR** (Black, White, Red), `250 x 122` active pixels (`131 DPI`), `16`-byte (`128`-bit) RAM scanline stride |
| Display Controllers | **Fitipower `JD79656`** (verified on both `Stellar Pro-213R-N` and `Stellar-M3N@` batches), **`SSD1680`** / **`UC8151`/`UC8252`** (other `M3N`/`MN@` batches) |
| NFC | `FM11NT083V`-class dual-interface IC over hardware I2C (`0xAE` 8-bit / `0x57` 7-bit) |
| LED | Common-anode RGB LED, active-LOW GPIOs |
| Battery | Dual parallel `3.0 V` lithium coin cells (`CR2450` / `CR2430`, non-rechargeable) |
| Watchdog | Hardware watchdog enabled at `3000 ms` interval (`APP_WD_INTERVAL_MS`) |

---

## 2. GPIO Pinout Across Hardware Revisions

### 2.1. Common Pins (Shared Across All `HS_EL5102_1M_62_04` Revisions)

| Function | Pin | Notes |
| :--- | :--- | :--- |
| `EPD_RESET` | `PD4` | Active-LOW hardware reset pulse |
| `EPD_DC` | `PD7` | `0` = command, `1` = data |
| `EPD_CS` | `PB4` | Active-LOW SPI chip select |
| `EPD_CLK` | `PB5` | Software SPI Mode 0 clock (idles LOW, MSB first) |
| `EPD_MOSI` | `PB6` | Bidirectional data line: switched to input to read 2 temperature bytes after `0x40` / `0x1B` |
| `EPD_BUSY` | `PA1` | Polarity depends on display controller (see Section 2.2). Keep input disabled (`IE=0`) with `100 kOhm` pull-down when panel power is OFF to prevent ~3 uA ESD diode leakage |
| `LED_RED` / `LED_GREEN` | `PD2` / `PD3` | Active-LOW (`0` = ON, `1` = OFF) |
| `LED_BLUE` / `SWS` | `PA7` | Active-LOW, **shared with hardware `SWS`**. Keep in `AS_SWIRE` with `1 MOhm` pull-up during boot, idle, and deep sleep; switch to `AS_GPIO` only during brief blue LED pulses |
| `VBAT_ADC` | `PB3` | Battery voltage ADC input (`SHL_ADC_VBAT = B3P`, floating input) |
| `NFC_SDA` / `NFC_SCL` | `PC0` / `PC1` | Hardware I2C (`400 kHz`, `10 kOhm` pull-ups) |
| `NFC_CS` | `PC6` | Active-LOW during I2C transactions, HIGH when idle |
| `NFC_IRQ` | `PC4` | Active-LOW field/RF interrupt (`10 kOhm` pull-up, deep-sleep `Level_Low` wakeup) |
| `UART_TX` / `UART_RX` | `PB1` / `PA0` | Debug UART pads (`PB1` TX) |

### 2.2. Revision-Specific Power Enable and `BUSY` Polarity

| Revision | `EPD_ENABLE` | `EPD_BUSY` (`PA1`) | Auxiliary `PC5` State |
| :--- | :--- | :--- | :--- |
| **`Stellar Pro-213R-N` / `Stellar-M3N@` (`JD79656` batches)** | **`PB7` active-LOW (`0` = ON)**, Hi-Z + `1 MOhm` pull-up when OFF | **Active-LOW (`1` = idle, `0` = busy)** | Configured as `1 MOhm` pulled-up input (Reed/Hall or hardware strap; do not drive LOW) |
| **`Stellar-M3N` / `MN@` (`SSD1680` batches)** | `PC5` active-LOW (`0` = ON) + optional `PB7` active-HIGH (`1` = ON) | **Active-HIGH (`0` = idle, `1` = busy)** | Panel power MOSFET gate |
| **`Stellar 213` (`UC8151`/`UC8252` batches)** | `PC5` active-LOW (`0` = ON), `PB7` unused | **Active-LOW (`1` = idle, `0` = busy)** | Panel power MOSFET gate |

---

## 3. `512 KiB` SPI Flash Map and Protection

`HS_EL5102_1M_62_04` tags store factory calibration and identity data in upper flash sectors above `0x78000` (notably panel configuration at `0x7A000`, device configuration at `0x7B000`, barcode/serial strings at `0x7D000`, and RF crystal load-capacitor calibration at `0x7F000`). Note that `0x7A000` panel type bytes (`0x03` and `0x04`) both occur on `122x250` (`code=213`) units; compatibility is determined by `width`/`height` (`122x250` vs `104x212`), not the `type` byte alone. Unlike Nebular (`154Q-N`/`437Q-N`) hardware, sector `0x7E000` is unused (`0xFF`) and no external waveform LUT block is stored in SPI flash (all display waveforms reside inside the panel controller's internal OTP).

To keep factory calibration safe across OTA upgrades and Zigbee NV operations, `ZBee213` relocates Zigbee NV storage below `0x78000` and blocks all flash erases and writes targeting `>= 0x78000`:

| Address Range | Size | Allocation in `ZBee213` |
| :--- | :--- | :--- |
| `0x00000..0x2DFFF` | `184 KiB` | `ZBee213` application firmware (`max 0x2E000` bytes) |
| `0x2E000..0x30FFF` | `12 KiB` | Compressed `custom_image` slot (`256`-B header + up to `12,032`-B LZ4/XOR payload) |
| `0x31000..0x33FFF` | `12 KiB` | Safety margin |
| `0x34000..0x3FFFF` | `48 KiB` | Zigbee `NV_1` (network, bindings, ZCL state) |
| `0x40000..0x6DFFF` | `184 KiB` | Zigbee OTA Image B staging bank |
| `0x6E000..0x77FFF` | `40 KiB` | Relocated `CFG_PRE_INSTALL_CODE` (`0x6E000`), `CFG_FACTORY_RST_CNT` (`0x6F000`), `NV_2` (`0x70000..0x75FFF`), `MAC`/`F_Cfg` (`0x76000..0x77FFF`) |
| `0x78000..0x7FFFF` | `32 KiB` | **Protected Read-Only Factory Area** (`0x7A000`, `0x7B000`, `0x7D000`, `0x7F000`) |

SPI flash chips on these boards commonly enter Deep Power-Down if the CPU is halted immediately after reset and ship with 16-bit Status Register protection (`SR1 + SR2`, bits `0x407C`, `BP` + `CMP`). Programmers must send `0xAB` (Release from Deep Power-Down) + `5 ms` delay and clear both `SR1` and `SR2` before erasing or writing.

---

## 4. Display Geometry, `122`-in-`128` Packing, and `JD79656` Protocol

### 4.1. Pixel Memory Format

Each display frame consists of `250` scanlines along the long axis. Because the active height along the short axis is `122` pixels while controller memory aligns rows to `16` bytes (`128` bits), each scanline contains **`6` trailing unused padding bits**. Pixels must be packed bit-by-bit across indices `0..121` (MSB first per byte) rather than byte-swapping all `16` bytes, which shifts the rendered image by `6` pixels. On `JD79656`, hardware column scan requires short-axis mirroring (`EPD_JD_X_MIRROR = 1u`, `EPD_JD_Y_FLIP = 0u`) so `0°` aligns upright with the `Hanshow` bezel logo at top-left (LED top-right, barcode right).

For `JD79656` and `UC` panels, two separate `4,000`-byte (`16 x 250`) 1-bit planes are transmitted:
- **Plane 0 (Command `0x10`)**: Black/White (`1` = White, `0` = Black).
- **Plane 1 (Command `0x13`)**: Red (`1` = Red, `0` = not Red).

### 4.2. `JD79656` Command Sequence (`Stellar Pro-213R-N` / `Stellar-M3N@`)

1. **Power On & Reset:** Drive `PB7` LOW (`0`) for `10 ms`, toggle `PD4` (`0` for `20 ms`, `1` for `20 ms`, `0` for `20 ms`, `1` for `60 ms`), wait `PA1 == 1` (`400 ms` timeout).
2. **Analog Trim & OTP Unlock:** Send `0x4D (0x55)`, `0xF3 (0x0A)`, `0xE3 (0x88)`, `0xF8 (0x80)`, `0xB3 (0x42)`, `0xB4 (0x28)`, `0xAA (0xB7)`, `0xA8 (0x3D)`, `0xE9 (0x02)`, `0xB6 (0x11)`, `0x50 (0x57)`.
3. **Temperature Read & VCOM Polarity:** Send `0x40`, wait `PA1 == 1`, switch `PB6` to input (`DC = 1`, `CS = 0`), clock out 2 temperature bytes, restore `PB6` to output, and send `0x50 (0x97)` (`0x17` flips BW polarity).
4. **Pixel RAM & Refresh:** Stream `4,000` BW bytes after `0x10`, stream `4,000` Red bytes after `0x13`, send `0x04` (Booster On), wait `PA1 == 1`, send `0x12` (Refresh), wait `PA1 == 1` (timeout `45 s`).
5. **Deep Sleep Shutdown:** Send `0x31 (0x01)`, `0x30 (0x1F)`, `0x02` (Power Off), wait `PA1 == 1`, send `0x07 (0xA5)` (Deep Sleep), drive SPI/reset/CS/DC LOW, set `PA1` to disabled input with `100 kOhm` pull-down, and float `PB7` as input with `1 MOhm` pull-up.
