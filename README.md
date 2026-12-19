# ZBee213: Zigbee 3.0 Firmware for 2.13" Hanshow Stellar E-Ink Price Tags

[![GitHub release](https://img.shields.io/github/v/release/steanlab/ZBee213?style=flat-square)](https://github.com/steanlab/ZBee213/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Zigbee 3.0](https://img.shields.io/badge/Zigbee-3.0-red.svg?style=flat-square&logo=zigbee)](https://csa-iot.org/)
[![Zigbee2MQTT](https://img.shields.io/badge/Zigbee2MQTT-supported-green.svg?style=flat-square)](z2m/zbee213.mjs)
[![Home Assistant ZHA](https://img.shields.io/badge/Home%20Assistant-ZHA-41BDF5.svg?style=flat-square&logo=home-assistant)](zha/quirk_zbee213.py)
[![Tag](https://img.shields.io/badge/Tag-Hanshow%202.13%22%20250x122%20BWR%20%2F%20212x104%20BW-orange.svg?style=flat-square)](#firmware-targets)
[![SoC](https://img.shields.io/badge/SoC-Telink%20TLSR8359-purple.svg?style=flat-square)](docs/HARDWARE.md)

Standalone **Zigbee 3.0** custom firmware for surplus **Hanshow Stellar 2.13"** electronic shelf labels (`Pro-213R-N-E4LW` / `Stellar-M3N@`, `250×122` Red/Black/White, `HS_EL5102_1M_62_04` PCB, and `Stellar-MFN@-E31A`, `212×104` B/W, `HS_EL5102_1FM_60_00` PCB, based on the Telink `TLSR8359` SoC).

> **Project pages:** [Hackaday.io](https://hackaday.io/project/205816-zbee213-zigbee-firmware-for-hanshow-213-tags) | [Hackster.io](https://www.hackster.io/steam/zbee213-custom-zigbee-3-0-firmware-for-hanshow-2-13-tags-4e5476) | [Releases & OTA](https://github.com/steanlab/ZBee213/releases)

<p align="center">
  <img src="images/hero.jpg" alt="Hanshow Stellar 2.13&quot; tag running ZBee213 Zigbee 3.0 firmware" width="520">
</p>

## Why ZBee213 Exists

Surplus Hanshow 2.13" Stellar tags (`250×122` BWR) are widely available for ~€1 each, yet existing community projects either rely on vendor/AP-dependent protocols ([OpenEPaperLink](https://github.com/OpenEPaperLink/OpenEPaperLink) / custom BLE bridges) or target earlier `TLSR825x` hardware ([ATC_TLSR_Paper](https://github.com/atc1441/ATC_TLSR_Paper)).

**ZBee213** turns these tags into native, battery-powered **Zigbee 3.0 End Devices** that pair directly with **Zigbee2MQTT** or **Home Assistant ZHA** over your existing Zigbee mesh — no ESP32 AP, no BLE scanner, and no Hanshow base station required.

It is the reference project in the unified **ZBee firmware family** and combines the strongest parts of both sibling architectures:

* From **[steanlab/ZBee154](https://github.com/steanlab/ZBee154)** *(1.54" / 1.60" square tags)* — the `TLSR8359` board layer, `PA7 / SWS` coexistence, battery brownout protection, and bidirectional RP2040 verification workflow.
* From **[steanlab/ZBee437](https://github.com/steanlab/ZBee437)** *(4.37" Nebular Pro tags)* — the rectangular streaming UI engine, adaptive `dashboard` layout, runtime screen rotation, compressed LZ4/XOR `custom_image` streaming, `32×32` icons, packed multi-size fonts, and upper-flash protection map.

## ZBee Firmware Family

Part of the unified **ZBee** open-source Zigbee 3.0 firmware series for surplus Hanshow e-paper ESL tags:

| Repository | Size | Resolution & Colors | SoC | Supported Tag Models | Protocol Engine |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[ZBee154](https://github.com/steanlab/ZBee154)** | 1.54" / 1.60" | `200×200` (BWRY / BWR) | `TLSR8359` | Nebular 154Q-N / Plus / Pro, Nebular 154R-N, Stellar Pro-154R-N, Polaris 160SQ-NP | `0xFC00` v1 (5 layouts, 24 icons) |
| **[ZBee213](https://github.com/steanlab/ZBee213)** *(this repo)* | 2.13" | `250×122` BWR / `212×104` BW | `TLSR8359` | Stellar Pro-213R-N, Stellar-M3N@ (`JD79656`/`SSD1680`/`UC`), Stellar-MFN@ | `0xFC00` v2 (7 layouts, `dashboard`, LZ4, 32 icons) |
| **[ZBee420](https://github.com/steanlab/ZBee420)** | 4.20" | `400×300` (BWR) | `TLSR825x` | Stellar-XL-3N@ E31PA *(reed switch)*, Stellar Pro 420R-N D5LW | `0xFC00` v1 (5 layouts, 24 icons `48×48`) |
| **[ZBee437](https://github.com/steanlab/ZBee437)** | 4.37" | `516×368` (BWRY) | `TLSR8258` | Nebular Pro 437Q-N | `0xFC00` v2 (7 layouts, `dashboard`, LZ4) |

> **Hardware warning:** Flash memory layouts and SWire/UART unlock sequences differ between tag families. Always use the binary and flashing tool from the repository matching your exact hardware model.

## Firmware Targets

Four separate firmware builds are provided for the four 2.13" panel controller variants found across Hanshow Stellar 2.13" hardware:

| Firmware Target | OTA `IMAGE_TYPE` | Display Controller | Resolution / Colors | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `ZBee213-Pro-JD79656` | `0x8213` | Fitipower **JD79656** | `250×122` BWR | Verified on **Stellar Pro-213R-N-E4LW** and **Stellar-M3N-E31HA** (`M3N@`, `HS_EL5102_1M_62_04`) |
| `ZBee213-SSD1680` | `0x8214` | Solomon **SSD1680** | `250×122` BWR | Verified on **Stellar-M3N@** (`SSD1680` panel batch) |
| `ZBee213-UC` | `0x8215` | UltraChip **UC8151 / UC8252** | `250×122` BWR | Verified on **Stellar-M3N@** (`HS_EL5102_1M_62_04`) |
| `ZBee213-MFN` | `0x8216` | **UC8151D / IL0373** | `212×104` B/W | Verified on **Stellar-MFN@-E31A** (`HS_EL5102_1FM_60_00`). Supports **fast partial refresh (~340 ms)**\* |

*\*Only ~340 ms of extra partial wake time when `partial_refresh: true` (MFN only); full BWR refresh takes ~15 s.*

## Key Capabilities

* **Zero-framebuffer streaming display engine** — streams `250×122` BWR (`212×104` B/W on `MFN`) directly to panel SRAM with minimal RAM overhead.
* **Safe RP2040 flashing & backup (`tools/flash_zbee213.py`)** — automatic full `512 KB` backup, `16-bit SR1+SR2` status-register unlock, and a strict `< 0x78000` write guard that protects factory calibration/MAC data and preserves your ZBee213 NV/pairing state on upgrades.
* **3D-printable pogo-pin jig** — solderless flashing fixture for `HS_EL5102_1M_62_04` / `1FM_60_00` PCBs ([`hardware/pogo-jig/`](hardware/pogo-jig/README.md)).
* **7 built-in layouts** via custom Zigbee cluster `0xFC00`: `classic`, `sensor`, `alert`, `qr`, `chart`, adaptive `dashboard` (1–4 tiles with `[icon]` tags), and `custom` (LZ4/XOR compressed bitmaps via `custom_image`).
* **Runtime orientation (`0° / 90° / 180° / 270°`)** — native `180°` hardware flip for landscape tags and full software rotation for portrait mounting.
* **32 icons + packed UTF-8 fonts** — sharp `32×32` icons (`[home]`, `[sun]`, `[temp]`, `[battery]`, `[warning]`, etc.), Cyrillic, Latin Extended, Polish, and Lithuanian support.
* **NFC Tap (`ST25DV`) & RGB LED** — physical tag tap triggers Zigbee `Toggle` (`0x0006`) for smart-home automations without opening the case.
* **Battery brownout protection & Zigbee OTA** — skips power-hungry e-paper/radio updates below `2550 mV` (`LOW_BAT_MV`) to avoid resetting the coin cell; supports standard Zigbee OTA updates.

## Home Assistant & Zigbee2MQTT Setup

### Zigbee2MQTT (Recommended)

1. Copy [`z2m/zbee213.mjs`](z2m/zbee213.mjs) into your Zigbee2MQTT `external_converters/` directory.
2. Enable it and configure the OTA index in `configuration.yaml`:

```yaml
external_converters:
  - zbee213.mjs

ota:
  zigbee_ota_override_index_location: https://github.com/steanlab/ZBee213/releases/latest/download/ota_index.json
```

3. Restart Zigbee2MQTT, press **JOIN** (or hold the PCB button / touch the button pads for 3 seconds), and publish display updates via MQTT:

```json
{
  "layout": "dashboard",
  "title": "Living Room",
  "lines": [
    "[temp] 22.4 °C",
    "[humidity] 48 %",
    "[co2] 540 ppm",
    "[home] Eco Mode"
  ],
  "rotation": 0,
  "accent": "red",
  "led": "green"
}
```

### Home Assistant ZHA

Copy [`zha/quirk_zbee213.py`](zha/quirk_zbee213.py) into your ZHA `custom_zha_quirks` directory (and configure `zha: custom_quirks_path: ...` in `configuration.yaml`).

> **Note:** ZHA supports all built-in text/sensor/QR/chart/dashboard layouts and attributes; compressed LZ4 `custom_image` streaming requires Zigbee2MQTT (`zbee213.mjs`).

### Home Assistant Blueprints

Ready-to-use automation blueprints are included in [`ha/`](ha/) — covering sensor dashboards, NFC-tap actions, and automated weather/status cards.

## Documentation

| Document | Contents |
| :--- | :--- |
| [Hardware & Pinouts](docs/HARDWARE.md) | `TLSR8359` pinout, `HS_EL5102_1M_62_04` & `1FM_60_00` pad maps, panel driver differences, `PA7 / SWS` coexistence, NFC, battery monitoring |
| [Flashing & Backup](docs/FLASHING.md) | RP2040 bridge setup, backup verification, `16-bit` flash unlock, `< 0x78000` safety map, flashing `JD79656` / `SSD1680` / `UC` / `MFN`, OTA updates |
| [Cluster `0xFC00` Protocol](docs/PROTOCOL.md) | Attribute IDs, layout specifications, adaptive `dashboard` `[icon]` tags, LZ4 `custom_image` framing, `partial_refresh`, `led`, NFC tap |
| [Recovery & Troubleshooting](docs/RECOVERY.md) | Bricked / silent tag recovery, `SWS` lock-out fixes, `PA7` collision recovery, brownout troubleshooting |
| [Pogo-Pin Flashing Jig](hardware/pogo-jig/README.md) | 3D-printable `OpenSCAD` / `STL` jig for solderless RP2040 flashing |
| [Z2M Converter](z2m/zbee213.mjs) | Zigbee2MQTT external converter with LZ4 compression and image dithering |
| [ZHA Quirk](zha/quirk_zbee213.py) | Home Assistant ZHA v2 quirk |
| [HA Blueprints](ha/) | Home Assistant automation blueprints |

## Press & Media

* [Hackster.io — ZBee213: Custom Zigbee 3.0 Firmware for Hanshow 2.13" Tags](https://www.hackster.io/steam/zbee213-custom-zigbee-3-0-firmware-for-hanshow-2-13-tags-4e5476)
* [Hackaday.io — ZBee213 Project Log](https://hackaday.io/project/205816-zbee213-zigbee-firmware-for-hanshow-213-tags)
* [ZBee154 / ZBee family: Alte Preisschilder als Zigbee-Anzeige – mit Grenzen](https://koennig.de/zbee154-alte-preisschilder-als-zigbee-anzeige-mit-grenzen/) — *koennig.de*

## License & Credits

* Built on [ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc) / Telink Zigbee SDK — see [`NOTICE.md`](NOTICE.md) for upstream attributions.
* Project code and documentation are released under the [MIT License](LICENSE).
