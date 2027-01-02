# ZBee213: Zigbee 3.0 Firmware for 2.13" Hanshow Stellar & Polaris 230SQ-N E-Ink Price Tags

> **Project home:** [zbee.ink](https://zbee.ink) · **Organization:** [github.com/zbee-ink](https://github.com/zbee-ink) *(unified monorepo coming soon — this repo remains active until migration completes).*

[![GitHub release](https://img.shields.io/github/v/release/steanlab/ZBee213?style=flat-square)](https://github.com/steanlab/ZBee213/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Zigbee 3.0](https://img.shields.io/badge/Zigbee-3.0-red.svg?style=flat-square&logo=zigbee)](https://csa-iot.org/)
[![Zigbee2MQTT](https://img.shields.io/badge/Zigbee2MQTT-26.146.0%2B_built--in-brightgreen?style=flat-square)](https://github.com/Koenkk/zigbee-herdsman-converters/pull/14238)
[![Home Assistant ZHA](https://img.shields.io/badge/Home%20Assistant-ZHA-41BDF5.svg?style=flat-square&logo=home-assistant)](zha/quirk_zbee213.py)
[![Tag](https://img.shields.io/badge/Tag-Hanshow%202.13%22%20BWR%2FBW%20%26%202.30%22%20BWRY-orange.svg?style=flat-square)](#firmware-targets)
[![SoC](https://img.shields.io/badge/SoC-Telink%20TLSR8359-purple.svg?style=flat-square)](docs/HARDWARE.md)

Standalone Zigbee 3.0 custom firmware for surplus Hanshow Stellar 2.13" electronic shelf labels (Pro-213R-N-E4LW / Stellar-M3N@, 250x122 BWR, HS_EL5102_1M_62_04 PCB, and Stellar-MFN@-E31A, 212x104 B/W freezer, HS_EL5102_1FM_60_00 PCB) and Hanshow Polaris Pro 230SQ-N (250x122 4-color BWRY, HSEL3_02_30M_35 PCB, HS9118 SiP), based on the Telink TLSR8359 SoC.

> **Project pages:** [Hackaday.io](https://hackaday.io/project/207733-zbee213-zigbee-30-for-hanshow-stellar-213-esl) | [Hackster.io](https://www.hackster.io/steam/zbee213-custom-zigbee-3-0-firmware-for-hanshow-2-13-tags-4e5476) | [HA Community](https://community.home-assistant.io/t/zbee-open-source-zigbee-3-0-firmware-for-15-hanshow-e-ink-price-tags-1-54-to-4-37-native-z2m-merged-zha-blueprints/1040825) | [Reddit](https://www.reddit.com/r/homeassistant/comments/1yqxkcw/a_comment_here_convinced_me_to_finish_the_42/) | [Releases & OTA](https://github.com/steanlab/ZBee213/releases)

<img src="docs/images/zbee213.jpg" alt="Hanshow Stellar 2.13&quot; tag running ZBee213 Zigbee 3.0 firmware" width="100%">

## Why ZBee213 Exists

Surplus Hanshow 2.13" Stellar and Polaris tags are widely available, yet existing community projects either rely on vendor or AP-dependent protocols ([OpenEPaperLink](https://github.com/OpenEPaperLink/OpenEPaperLink) or custom BLE bridges) or target earlier TLSR825x hardware ([ATC_TLSR_Paper](https://github.com/atc1441/ATC_TLSR_Paper)). ZBee213 turns these tags into native, battery-powered Zigbee 3.0 End Devices that pair directly with Zigbee2MQTT or Home Assistant ZHA over your existing Zigbee mesh with no ESP32 AP, BLE scanner, or Hanshow base station required.

As the reference project in the unified ZBee firmware family, it combines the TLSR8359 board layer, `PA7`/`SWS` coexistence, battery brownout protection, and bidirectional RP2040 verification from [steanlab/ZBee154](https://github.com/steanlab/ZBee154) with the rectangular streaming UI engine, adaptive `dashboard` layout, runtime rotation, compressed LZ4/XOR `custom_image` streaming, 32x32 icons, packed UTF-8 fonts, and upper-flash protection map from [steanlab/ZBee437](https://github.com/steanlab/ZBee437).

## ZBee Firmware Family

| Repository | Size | Resolution & Colors | SoC | Supported Tag Models | Protocol Engine |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[ZBee154](https://github.com/steanlab/ZBee154)** | 1.54" / 1.60" | `200×200` (BWRY / BWR) | `TLSR8359` | Nebular 154Q-N / Plus / Pro, Nebular 154R-N, Stellar Pro-154R-N, Polaris 160SQ-NP | `0xFC00` v1 (5 layouts, 24 icons) |
| **[ZBee213](https://github.com/steanlab/ZBee213)** *(this repo)* | 2.13" / 2.30" | `250×122` BWR/BWRY, `212×104` BW | `TLSR8359` | Stellar Pro-213R-N, Stellar-M3N@ (`JD79656`/`SSD1680`/`UC`), Stellar-MN@, Stellar-MFN@, Polaris Pro 230SQ-N | `0xFC00` v2 (7 layouts, `dashboard`, LZ4 + `ZBS1`, 32 icons) |
| **[ZBee350](https://github.com/steanlab/ZBee350)** | 3.50" | `480×232` (BWRY) | `TLSR8258` / `TLSR8359` | Polaris Pro 350EQ-HN (`HSEL40_03_50M_46`) | `0xFC00` v2 (7 layouts, `dashboard`, 20 KiB LZ4 + `ZBS1`, 32 icons) |
| **[ZBee420](https://github.com/steanlab/ZBee420)** | 4.20" | `400×300` (BWR / BWRY) | `TLSR825x` / `TLSR8359` | Stellar-XL-3N@ E31PA *(reed switch)*, Stellar Pro 420R-N D5LW, Polaris Pro 420 QN (`HSEL3_04_20M_32`) | `0xFC00` v2 (7 layouts, `dashboard`, 16 KiB LZ4 + `ZBS1`, 32 icons) |
| **[ZBee437](https://github.com/steanlab/ZBee437)** | 4.37" | `480×176` (BWRY) | `TLSR8258` | Nebular Pro 437Q-N (`HSEL4Q_04_37M_32`) | `0xFC00` v2 (7 layouts, `dashboard`, 12 KiB LZ4 + `ZBS1`, 32 icons) |

Flash memory layouts and SWire/UART unlock sequences differ between tag families, so always use the binary and flashing tool matching your exact hardware model.

## Firmware Targets

| Firmware Target | OTA `IMAGE_TYPE` | Display Controller | Resolution / Colors | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `ZBee213-Pro-JD79656` | `0x8213` | Fitipower JD79656 | 250x122 BWR | Hardware-verified on Stellar Pro-213R-N-E4LW and Stellar-M3N-E31HA (`PB7=0` enable) |
| `ZBee213-SSD1680` | `0x8214` | Solomon SSD1680 | 250x122 BWR | For Stellar-M3N@ / MN@ SSD1680 panel batches (`PC5+PB7` enable, `PA1` active-high busy) |
| `ZBee213-UC` | `0x8215` | UltraChip UC8151 / UC8252 | 250x122 BWR | For Stellar 213 UC revisions (`PC5` enable, `PA1` active-low busy) |
| `ZBee213-MFN-SSD1680` | `0x8216` | Solomon SSD1680 | 212x104 B/W | Hardware-verified on Stellar-MFN@-E31A freezer tag (`PB7=0` enable, `PA1` active-high busy) |
| `ZBee213-Polaris230-BWRY` | `0x8217` | Fitipower JD79667 | 250x122 BWRY | Hardware-verified boot & EPD on Polaris Pro 230SQ-N (`pinout_mode=1`, no `EPD_ENABLE`, `PB0` VBAT, native yellow) |

## Key Capabilities

ZBee213 streams 250x122 BWR/BWRY (and 212x104 B/W on MFN) directly to panel SRAM with zero full-screen framebuffer RAM overhead. It ships with `tools/flash_zbee213.py` for dual-verified 512 KiB backup, 16-bit `SR1+SR2` unlock, automatic variant detection across all 5 targets, and a strict `< 0x78000` write guard that preserves factory calibration and ZBee213 NV/pairing state on upgrades. For Stellar 2.13" PCBs, a 3D-printable pogo-pin jig is included in [`hardware/pogo-jig/`](hardware/pogo-jig/README.md), while Polaris Pro 230SQ-N uses wired pads as documented in [`docs/FLASHING.md`](docs/FLASHING.md).

Custom cluster `0xFC00` provides 7 built-in layouts (`classic`, `sensor`, `alert`, `qr`, `chart`, adaptive 1-4 tile `dashboard` with inline `[icon]` tags, and `custom` dual-slot LZ4/XOR bitmaps or compact ~220–300 B `ZBS1` 1–4 sensor 24h sparkline scenes via `custom_image`), runtime orientation (0/90/180/270 deg), 32 sharp 32x32 icons, and packed UTF-8 fonts (Cyrillic, Latin Extended, Polish, Lithuanian, German, and French). Integrated NFC triggers Zigbee `Toggle` (`0x0006`) on phone tap, restarts pairing with a double yellow flash on factory-new tags, and performs a full 5-tap factory reset within 20 s, alongside a 2550 mV EPD brownout guard and standard Zigbee OTA updates.

## Home Assistant & Zigbee2MQTT Setup

### Zigbee2MQTT (Recommended)

> **Native support merged ([#14205](https://github.com/Koenkk/zigbee-herdsman-converters/pull/14205), [#14238](https://github.com/Koenkk/zigbee-herdsman-converters/pull/14238)):** `ZBee213` (including `Polaris Pro 230SQ-N`, `custom_image` UI expose, and `"ZB"`-framed payloads) is built into `zigbee-herdsman-converters >= 26.146.0` (live on Z2M `dev` and arriving in the next stable Z2M release). If your Z2M build already includes it, skip step 1 and `enable_external_js` below (keep `ota:` if you want OTA override).

1. On older Zigbee2MQTT releases, copy [`z2m/zbee213.mjs`](z2m/zbee213.mjs) into your Zigbee2MQTT `external_converters/` directory.
2. Enable external converters (for older Z2M builds) and the OTA index in `configuration.yaml`:
   ```yaml
   advanced:
     enable_external_js: true

   ota:
     zigbee_ota_override_index_location: https://github.com/steanlab/ZBee213/releases/latest/download/ota_index.json
   ```
3. Restart Zigbee2MQTT, pair the tag, and publish display updates to `zigbee2mqtt/<friendly_name>/set` (use `"accent": "yellow"` for native yellow on Polaris Pro 230SQ-N `0x8217`):
   ```json
   {
     "layout": "dashboard",
     "rotation": "0",
     "line1": "[thermometer] Living|23.5°C",
     "line2": "[humidity] RH|48%",
     "line3": "[air] CO2|580ppm",
     "line4": "[energy] Grid|1.4kW",
     "accent": "red",
     "notify_led": "green"
   }
   ```

### Home Assistant ZHA & Blueprints

Copy [`zha/quirk_zbee213.py`](zha/quirk_zbee213.py) into your ZHA `custom_zha_quirks` directory and set `zha: custom_quirks_path` in `configuration.yaml`. ZHA supports all built-in text, sensor, QR, chart, and dashboard layouts and attributes, while `custom_image` streaming (LZ4 bitmaps and `ZBS1` 24h sparkline scenes) requires Zigbee2MQTT (built-in on `26.146.0+` with PR `#14311` for unprefixed `ZBS1`, or `zbee213.mjs` / `\nZBS1,` compatibility). Ready-to-use automation blueprints for 24h sparklines (`ha/zbee213_sparklines.yaml`), dashboards, sensors, binary alerts, and NFC-tap actions live in [`ha/`](ha/), with a quick CLI generator in `tools/zbs1_test.py`.

## Documentation

| Document | Contents |
| :--- | :--- |
| [Quick Start Guide](docs/QUICK_START.md) | Pairing, everyday NFC wake and actions, 5-tap factory reset, hardware reboot, and battery care |
| [Hardware & Pinouts](docs/HARDWARE.md) | TLSR8359 pinouts, HS_EL5102_1M_62_04 / 1FM_60_00 / HSEL3_02_30M_35 pad maps, panel driver differences, `PA7`/`SWS` coexistence, NFC, battery monitoring |
| [Flashing & Backup](docs/FLASHING.md) | RP2040 bridge setup, backup verification, 16-bit flash unlock, `< 0x78000` safety map, manual `RST -> GND` fallback, flashing all 5 variants, OTA updates |
| [Cluster `0xFC00` Protocol](docs/PROTOCOL.md) | Attribute IDs, layout specifications, adaptive `dashboard` `[icon]` tags, LZ4 & `ZBS1` `custom_image` framing, `notify_led`, NFC tap |
| [Recovery & Troubleshooting](docs/RECOVERY.md) | Bricked or silent tag recovery, `SWS` lock-out fixes, manual `RST -> GND` tap recovery, brownout troubleshooting |
| [Pogo-Pin Flashing Jig](hardware/pogo-jig/README.md) | 3D-printable OpenSCAD / STL jig for solderless RP2040 flashing (Stellar 2.13" PCBs) |
| [Z2M Converter](z2m/zbee213.mjs) | Zigbee2MQTT external converter for older Z2M builds (`26.146.0+` includes native built-in support) |
| [ZHA Quirk](zha/quirk_zbee213.py) | Home Assistant ZHA quirk |
| [HA Blueprints](ha/) | Home Assistant automation blueprints |

## Press & Media

Read more about the ZBee project on [Hackster.io](https://www.hackster.io/steam/zbee213-custom-zigbee-3-0-firmware-for-hanshow-2-13-tags-4e5476), [Hackaday.io](https://hackaday.io/project/207733-zbee213-zigbee-30-for-hanshow-stellar-213-esl), [koennig.de](https://koennig.de/zbee154-alte-preisschilder-als-zigbee-anzeige-mit-grenzen/) and [LockerGnome](https://lockergnome.com/zbee213-hanshow-price-tags-home-assistant-zigbee-displays/)

## License & Credits

Built on [ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc) and the Telink Zigbee SDK (see [`NOTICE.md`](NOTICE.md) for upstream attributions). Project code and documentation are released under the [MIT License](LICENSE).
