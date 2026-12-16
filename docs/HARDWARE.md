# Hardware Specification: Hanshow Stellar 2.13" (`HS_EL5102_1M_62_04` and `HS_EL5102_1FM_60_00`)

Complete hardware specification for **2.13" (`250x122` and `212x104` BWR)** Hanshow Stellar electronic shelf labels built on **`HS_EL5102_1M_62_04`** (`Stellar Pro-213R-N`, `Stellar-M3N@`) and **`HS_EL5102_1FM_60_00`** (`Stellar-MFN@-E31A`) PCBs. Note that on many `HS_EL5102_1M_62_04` units the `"1M"` characters of the silkscreen are covered with black marker.

---

## 1. Core Platform and Memory Architecture

| Parameter | Specification |
| :--- | :--- |
| PCB Silkscreen | `HS_EL5102_1M_62_04` (`250x122`) and `HS_EL5102_1FM_60_00` (`212x104`) |
| Representative Models | `Hanshow Stellar Pro-213R-N-E4LW`, `Stellar-M3N-E31HA`, `Stellar-MN@`, `Stellar-MFN@-E31A` |
| SoC / Radio | Telink `TLSR8359F512ET32` (`TLSR8258` family, TC32 core, `24 MHz` XTAL, cold-boot RC clock `~16-22 MHz` before XTAL init, `2.4 GHz` IEEE 802.15.4 / BLE) |
| SRAM | `64 KiB` total (`0x840000..0x84FFFF`). Only the lower `32 KiB` (`0x840000..0x847FFF`) survives deep sleep (`DEEPSLEEP_MODE_RET_SRAM_LOW32K`) |
| SPI Flash | `512 KiB` (`0x00000..0x7FFFF`), commonly `0xEB6013` or `0x681013` |
| Display Panel | `2.13"` 3-color **BWR**: `250 x 122` (`131 DPI`, `16`-byte stride) or `212 x 104` (`111 DPI`, `13`-byte stride on `Stellar-MFN@-E31A`) |
| Display Controllers | **Fitipower `JD79656`** (`Pro-213R-N` / `M3N@`), **`SSD1680`** (`Stellar-MFN@-E31A` `212x104` and `M3N`/`MN@` `250x122`), **`UC8151`/`UC8252`** (`250x122` `UC` batches) |
| NFC | `FM11NT083V`-class dual-interface IC over hardware I2C (`0xAE` 8-bit / `0x57` 7-bit) |
| LED | Common-anode RGB LED, active-LOW GPIOs |
| Battery | Dual parallel `3.0 V` lithium coin cells (`CR2450` / `CR2430`, non-rechargeable) |
| Watchdog | Hardware watchdog enabled at `3000 ms` interval (`APP_WD_INTERVAL_MS`) |

---

## 2. GPIO Pinout Across Hardware Revisions

### 2.1. Common Pins (Shared Across All Revisions)

| Function | Pin | Notes |
| :--- | :--- | :--- |
| `EPD_RESET` | `PD4` | Active-LOW hardware reset pulse |
| `EPD_DC` | `PD7` | `0` = command, `1` = data |
| `EPD_CS` | `PB4` | Active-LOW SPI chip select |
| `EPD_CLK` | `PB5` | Software SPI Mode 0 clock (idles LOW, MSB first) |
| `EPD_MOSI` | `PB6` | Bidirectional data line: switched to input to read 2 temperature bytes after `0x40` / `0x1B` |
| `EPD_BUSY` | `PA1` | Polarity depends on display controller (see Section 2.2). Keep input disabled (`IE=0`) with `100 kOhm` pull-down when panel power is OFF to prevent ~3 uA ESD diode leakage |
| `LED_RED` / `LED_GREEN` | `PD2` / `PD3` | Active-LOW (`0` = ON, `1` = OFF) |
| `LED_BLUE` / `SWS` | `PA7` | Active-LOW, **shared with hardware `SWS`**. Keep in `AS_SWIRE` with `1 MOhm` pull-up during boot, idle, and deep sleep, switching to `AS_GPIO` only during brief blue LED pulses |
| `VBAT_ADC` | `PB3` | Battery voltage ADC input (`SHL_ADC_VBAT = B3P`, floating input) |
| `NFC_SDA` / `NFC_SCL` | `PC0` / `PC1` | Hardware I2C (`100 kHz` in ZBee213, `10 kOhm` pull-ups) |
| `NFC_CS` | `PC6` | Active-LOW during I2C transactions, HIGH when idle |
| `NFC_IRQ` | `PC4` | Active-LOW field/RF interrupt (`10 kOhm` pull-up, deep-sleep `Level_Low` wakeup) |
| `UART_TX` / `UART_RX` | `PB1` / `PA0` | Debug UART pads (`PB1` TX) |

### 2.2. Revision-Specific Power Enable and `BUSY` Polarity

| Revision | `EPD_ENABLE` | `EPD_BUSY` (`PA1`) | Auxiliary `PC5` State |
| :--- | :--- | :--- | :--- |
| **`Stellar Pro-213R-N` / `Stellar-M3N@` (`JD79656`, `250x122`)** | **`PB7` active-LOW (`0` = ON)**, Hi-Z + `1 MOhm` pull-up when OFF | **Active-LOW (`1` = idle, `0` = busy)** | Configured as `1 MOhm` pulled-up input (do not drive LOW) |
| **`Stellar-MFN@-E31A` (`HS_EL5102_1FM_60_00`, `SSD1680` `212x104`)** | **`PB7` active-LOW (`0` = ON)**, Hi-Z + `1 MOhm` pull-up when OFF | **Active-HIGH (`0` = idle, `1` = busy)** | Unused by display |
| **`Stellar-M3N` / `MN@` (`SSD1680` `250x122`)** | `PC5` active-LOW (`0` = ON) + optional `PB7` active-HIGH (`1` = ON) | **Active-HIGH (`0` = idle, `1` = busy)** | Panel power MOSFET gate |
| **`Stellar 213` (`UC8151`/`UC8252` `250x122`)** | `PC5` active-LOW (`0` = ON), `PB7` unused | **Active-LOW (`1` = idle, `0` = busy)** | Panel power MOSFET gate |

---

## 3. `512 KiB` SPI Flash Map and Protection

Factory calibration and identity data reside above `0x78000` (panel configuration at `0x7A000`, device configuration at `0x7B000`, barcode/serial strings at `0x7D000`, and RF crystal calibration at `0x7F000`). On `0x7A000`, `250x122` units use `type=0x03`/`0x04` (`code=213`, `131 DPI`) while `Stellar-MFN@-E31A` (`212x104`) uses `type=0x02` (`code=213`, `111 DPI`). Sector `0x7E000` is erased (`0xFF`) and all display waveforms reside inside the panel controller OTP.

`ZBee213` relocates Zigbee NV storage below `0x78000` and blocks all flash erases and writes targeting `>= 0x78000`:

| Address Range | Size | Allocation in `ZBee213` |
| :--- | :--- | :--- |
| `0x00000..0x2DFFF` | `184 KiB` | `ZBee213` application firmware (`max 0x2E000` bytes) |
| `0x2E000..0x33FFF` | `24 KiB` | Dual A/B `custom_image` slots (`0x2E000` and `0x31000`, `256`-B header + up to `12,032`-B LZ4/XOR payload) |
| `0x34000..0x3FFFF` | `48 KiB` | Zigbee `NV_1` (network, bindings, ZCL state) |
| `0x40000..0x6DFFF` | `184 KiB` | Zigbee OTA Image B staging bank |
| `0x6E000..0x77FFF` | `40 KiB` | Relocated `CFG_PRE_INSTALL_CODE` (`0x6E000`), `CFG_FACTORY_RST_CNT` (`0x6F000`), `NV_2` (`0x70000..0x75FFF`), `MAC`/`F_Cfg` (`0x76000..0x77FFF`) |
| `0x78000..0x7FFFF` | `32 KiB` | **Protected Read-Only Factory Area** (`0x7A000`, `0x7B000`, `0x7D000`, `0x7F000`) |

---

## 4. Display Geometry and Initialization Sequences

### 4.1. Pixel Memory Format

On `250x122` panels, each of the `250` scanlines uses a `16`-byte (`128`-bit) stride with `6` trailing unused padding bits (`4,000` bytes per plane). On `JD79656`, short-axis mirroring (`EPD_JD_X_MIRROR = 1u`) aligns `0°` upright with the bezel logo. On `Stellar-MFN@-E31A` (`212x104`), each of the `212` scanlines uses an exact `13`-byte (`104`-bit) stride with `0` padding bits (`2,756` bytes per plane).

### 4.2. `JD79656` Command Sequence (`Pro-213R-N` / `M3N@`)

Drive `PB7` LOW (`0`) for `10 ms`, pulse `PD4` reset, wait `PA1 == 1`. Send vendor unlock/trim (`0x4D 0x55`, `0xF3 0x0A`, `0xE3 0x88`, `0xF8 0x80`, `0xB3 0x42`, `0xB4 0x28`, `0xAA 0xB7`, `0xA8 0x3D`, `0xE9 0x02`, `0xB6 0x11`, `0x50 0x57`), read 2 temp bytes via `0x40`, set `0x50 0x97`, stream `4,000` BW bytes (`0x10`) and `4,000` Red bytes (`0x13`), issue `0x04` then `0x12`, wait `PA1 == 1`, then sleep via `0x31 0x01`, `0x30 0x1F`, `0x02`, `0x07 0xA5`, and float `PB7`.

### 4.3. `Stellar-MFN@-E31A` `SSD1680` Sequence (`HS_EL5102_1FM_60_00`)

Drive `PB7` LOW (`0`), pulse `PD4` reset, wait `PA1 == 0`. Issue `0x12` (wait `PA1 == 0`), `0x18 0x80`, `0x22 0xB1`, `0x20` (wait `PA1 == 0`), read 2 temp bytes via `0x1B`, configure `0x01 (0xD3, 0x00, 0x00)`, `0x11 (0x01)`, `0x44 (0x00, 0x0C)`, `0x45 (0xD3, 0x00, 0x00, 0x00)`, `0x3C (0x05)`, `0x21 (0x00, 0x80)`, set cursor `0x4E 0x00` / `0x4F 0xD3 0x00`, stream `2,756` BW bytes (`0x24`, `0`=Black, `1`=White) and `2,756` Red bytes (`0x26`, `1`=Red), update via `0x22 0xC7` + `0x20` (wait `PA1 == 0`), sleep via `0x10 0x01`, and float `PB7`.
