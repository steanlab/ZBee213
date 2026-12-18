# ZBee213: Zigbee 3.0 Firmware for 2.13" Hanshow Stellar E-Ink Price Tags

[![Release](https://img.shields.io/github/v/release/steanlab/ZBee213)](https://github.com/steanlab/ZBee213/releases)
[![License](https://img.shields.io/github/license/steanlab/ZBee213)](LICENSE)
![Zigbee](https://img.shields.io/badge/Zigbee-3.0-EB0443?logo=zigbee&logoColor=white)
![Z2M](https://img.shields.io/badge/Zigbee2MQTT-supported-blue)
![ZHA](https://img.shields.io/badge/Home%20Assistant-ZHA-18BCF2?logo=homeassistant&logoColor=white)
![Tag](https://img.shields.io/badge/Hanshow-2.13%22%20250x122%20BWR-lightgrey)
![SoC](https://img.shields.io/badge/SoC-Telink%20TLSR8359-orange)

Native **Zigbee 3.0** End Device firmware and complete hardware documentation for **2.13" (`250x122` BWR and `212x104` B/W)** Hanshow Stellar e-ink / e-paper electronic shelf labels built on the **`HS_EL5102_1M_62_04`** and **`HS_EL5102_1FM_60_00`** PCBs (`TLSR8359`) for **Home Assistant (ZHA)** and **Zigbee2MQTT**, targeting **Stellar Pro-213R-N-E4LW**, **Stellar-M3N-E31HA** (`Stellar-M3N@`, note that on some batches the `"1M"` silkscreen characters are covered with black marker), and **Stellar-MFN@-E31A**.

Project pages: [Hackaday.io](https://hackaday.io/project/207733-zbee213-zigbee-30-for-hanshow-stellar-213-esl) | [Hackster.io](https://www.hackster.io/steanlab/zbee213-zigbee-3-0-firmware-for-2-13-e-ink-esls-54de19) | [Releases & OTA](https://github.com/steanlab/ZBee213/releases)

<img width="3439" height="2058" alt="1A" src="https://github.com/user-attachments/assets/c7ab15c5-a3ca-4ac8-9ec9-714c83289499" />

Surplus 2.13-inch electronic shelf labels from Hanshow (such as Stellar Pro-213R-N and Stellar-M3N@) are among the most widely available e-paper tags on the maker market, often bought in packs of 10 to 50 from store liquidations and eBay. A large share of discussions and open issues in atc1441's [ATC_TLSR_Paper](https://github.com/atc1441/ATC_TLSR_Paper/issues/40) and [OpenEPaperLink](https://github.com/OpenEPaperLink/OpenEPaperLink) revolves around these exact Hanshow models, fueled by browser BLE flashing on older unlocked batches. However, most of that ecosystem locks users into Bluetooth proxies or building and maintaining a dedicated ESP32 OpenEPaperLink access point just to drive a couple of room displays in Home Assistant. At the same time, makers who already own wired RP2040 programmers or pre-soldered tags still lack a drop-in native Zigbee 3.0 firmware that joins an existing Zigbee2MQTT or ZHA coordinator directly without extra bridges. ZBee213 fills this gap as part of the unified ZBee firmware family alongside [ZBee154](https://github.com/steanlab/ZBee154) (1.54-inch tags featured on [Hackster News](https://www.hackster.io/news/the-price-is-right-for-these-zigbee-displays-355e16c6c3db) and [Hackaday](https://hackaday.io/project/207483-zbee154)) and [ZBEE437](https://github.com/steanlab/ZBEE437) (4.37-inch tags).

**ZBee213** is a hybrid compilation combining the strongest parts of both sibling projects by the same author. From [steanlab/ZBee154](https://github.com/steanlab/ZBee154) it takes the `TLSR8359` board layer, `PA7`/`SWS` coexistence, battery brownout protection, and bidirectional RP2040 verification workflow. From [steanlab/ZBEE437](https://github.com/steanlab/ZBEE437) it takes the rectangular streaming UI engine, adaptive `dashboard` layout, runtime screen rotation, compressed LZ4/XOR `custom_image` streaming, `32x32` icons, packed multi-size fonts, and upper-flash protection map.

## Firmware Targets

| Firmware | OTA `IMAGE_TYPE` | Target Hardware |
| :--- | :--- | :--- |
| **`ZBee213-Pro-JD79656`** | `0x8213` | Fitipower `JD79656` controller, `PB7` active-low enable, `PA1` active-low `BUSY` (`Stellar Pro-213R-N` and `Stellar-M3N@` batches) |
| **`ZBee213-SSD1680`** | `0x8214` | `SSD1680` controller, `PC5`+`PB7` enable, `PA1` active-high `BUSY` |
| **`ZBee213-UC`** | `0x8215` | `UC8151`/`UC8252` controller, `PC5` enable, `PA1` active-low `BUSY` |
| **`ZBee213-MFN-SSD1680`** | `0x8216` | `Stellar-MFN@-E31A` (`HS_EL5102_1FM_60_00`), `SSD1680` `212x104`, `PB7` active-low enable, `PA1` active-high `BUSY` |

## Key Capabilities

`tools/flash_zbee213.py` captures a mandatory dual-verified `512 KiB` factory backup before flashing, inspects the dump to detect the display controller and panel size (`250x122` vs `212x104` `MFN@`), and blocks mismatched firmware variants.

Custom ZCL cluster `0xFC00` provides seven built-in layouts: `classic`, `sensor`, `alert`, `qr` (Versions 1 to 5 EC-L generated on-device), `chart` (up to 44 bars), `dashboard` (1 to 4 adaptive tiles with `Key|Value` alignment and inline `[icon]` tags), and `custom` (`250x122` BWR bitmaps streamed over Zigbee into `0x2E000..0x30FFF` via LZ4/XOR).

The display engine supports runtime `0 / 90 / 180 / 270` degree rotation, 32 native `32x32` pixel-art icons, and proportional UTF-8 DejaVu Sans fonts covering Latin, Polish, Lithuanian, German, French, and Russian/Ukrainian/Belarusian Cyrillic plus UI symbols.

Volatile `FM11NT083V` IRQ wakeup triggers a green LED double-flash, opens a 30-second Zigbee fast-poll window, and sends Zigbee `On/Off` `Toggle` (`0x0006`) on NFC tap. Refreshes below `2550 mV` (`PB3` VBAT) are skipped to protect coin cells, and Zigbee OTA updates are supported natively.

## Home Assistant & Zigbee2MQTT Setup

### Zigbee2MQTT

Copy [`z2m/zbee213.mjs`](z2m/zbee213.mjs) into your Zigbee2MQTT `data/external_converters/` directory. Enable external JS converters in `configuration.yaml` (required on Zigbee2MQTT 2.11.0+), and optionally point OTA updates to the release index:

```yaml
advanced:
  enable_external_js: true

ota:
  zigbee_ota_override_index_location: https://github.com/steanlab/ZBee213/releases/latest/download/ota_index.json
```

Restart Zigbee2MQTT, enable **Permit join**, and insert fresh 3.0 V CR2450 batteries. The green LED blinks twice within 1 s, and the screen shows `ZBee213 / Waiting...` within 15-25 s. Tap a smartphone via NFC at any time to wake Zigbee for 30 s and emit `action: toggle`.

Example MQTT payload sent to `zigbee2mqtt/YOUR_TAG/set`:

```json
{
  "layout": "dashboard",
  "rotation": "0",
  "accent": "red",
  "line1": "[thermometer] Living|23.5°C",
  "line2": "[humidity] RH|48%",
  "line3": "[air] CO2|580ppm",
  "line4": "[energy] Grid|1.4kW"
}
```

### Home Assistant ZHA

Copy [`zha/quirk_zbee213.py`](zha/quirk_zbee213.py) into your ZHA custom quirks directory (for example `/config/custom_zha_quirks/`) and enable quirks in Home Assistant's `configuration.yaml`:

```yaml
zha:
  enable_quirks: true
  custom_quirks_path: /config/custom_zha_quirks/
```

Restart Home Assistant and pair the tag via **Permit join**. Built-in layouts, icons, rotation, RGB LED alerts, diagnostics, and NFC `toggle` events work in ZHA. Compressed LZ4 `custom_image` streaming requires Zigbee2MQTT.

### Home Assistant Blueprints

Ready-to-import YAML blueprints for dashboards, sensor cards, alert banners, and NFC automations are in [`ha/`](ha/).

## Documentation

| Document | Contents |
| :--- | :--- |
| [`docs/HARDWARE.md`](docs/HARDWARE.md) | `HS_EL5102_1M_62_04` PCB hardware reference, pinouts across controller batches, `JD79656` init sequence, `122`-in-`128` scanline packing, and `512 KiB` flash map |
| [`docs/FLASHING.md`](docs/FLASHING.md) | RP2040-Zero wiring, mandatory backup, variant auto-detection, measured timings, and safe flashing |
| [`docs/PROTOCOL.md`](docs/PROTOCOL.md) | Zigbee `0xFC00` cluster attributes, layouts, icons, and `custom_image` commands |
| [`docs/RECOVERY.md`](docs/RECOVERY.md) | Flash lock (`SR1+SR2`), Deep Power-Down, and Raspberry Pi Pico unbricking |
| [`hardware/pogo-jig/`](hardware/pogo-jig/README.md) | Optional solderless 3D-printed pogo-pin programming fixture (STL files + P75-E2 assembly guide) |
| [`z2m/zbee213.mjs`](z2m/zbee213.mjs) | Zigbee2MQTT external converter (7 layouts, LZ4 `custom_image`, OTA, NFC) |
| [`zha/quirk_zbee213.py`](zha/quirk_zbee213.py) | Home Assistant ZHA custom quirk (`0xFC00` display controls, diagnostics, NFC) |
| [`ha/`](ha/) | Home Assistant YAML blueprints (dashboard, sensor, alert, NFC tap) |

## Press & Media

| Publication / Platform | Article / Page | Date |
|---|---|---|
| **Reddit Discussion (r/homeassistant)** | [Everyone bought cheap 2.13" Hanshow price tags and got blank screens, so I built them native Zigbee 3.0 firmware](https://www.reddit.com/r/homeassistant/comments/1yld09r/everyone_bought_cheap_213_hanshow_price_tags_and/) | Dec 2026 |
| **Community Home Assistant** | [ZBee213: Using 2.13” Hanshow Stellar price tags directly over Zigbee 3.0 (Z2M, ZHA, NFC tap)](https://community.home-assistant.io/t/zbee213-using-2-13-hanshow-stellar-price-tags-directly-over-zigbee-3-0-z2m-zha-nfc-tap/1039811) | Dec 2026 |
| **koennig.de** | [ZBee213: Preisschilder werden Displays für Home Assistant)](https://koennig.de/zbee154-alte-preisschilder-als-zigbee-anzeige-mit-grenzen/) | Dec 2026 |

## License & Credits

Released under the [MIT License](LICENSE). Built on top of the Telink Zigbee stack and `pvvx/ZigbeeTLc`.
