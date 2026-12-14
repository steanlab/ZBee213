# ZBee213

Native **Zigbee 3.0** End Device firmware and complete hardware documentation for **2.13" (`250x122` BWR)** Hanshow Stellar electronic shelf labels built on the **`HS_EL5102_1M_62_04`** PCB (`TLSR8359F512ET32`), including **Stellar Pro-213R-N-E4LW**, **Stellar-M3N-E31HA**, and **Stellar-MN@** (note: on some batches the `"1M"` silkscreen characters are covered with black marker).

<img width="3439" height="2058" alt="1A" src="https://github.com/user-attachments/assets/c7ab15c5-a3ca-4ac8-9ec9-714c83289499" />

Surplus 2.13-inch electronic shelf labels from Hanshow (such as Stellar Pro-213R-N and Stellar-M3N@) are among the most widely available e-paper tags on the maker market, often bought in packs of 10 to 50 from store liquidations and eBay. A large share of discussions and open issues in atc1441's ATC_TLSR_Paper (https://github.com/atc1441/ATC_TLSR_Paper/issues/40) and OpenEPaperLink (https://github.com/OpenEPaperLink/OpenEPaperLink) revolves around these exact Hanshow models, fueled by browser BLE flashing on older unlocked batches. However, most of that ecosystem locks users into either Bluetooth proxies or building and maintaining a dedicated ESP32 OpenEPaperLink access point just to drive a couple of room displays in Home Assistant. At the same time, makers who already own wired RP2040 programmers or pre-soldered tags still lack a drop-in native Zigbee 3.0 firmware that joins an existing Zigbee2MQTT or ZHA coordinator directly without extra bridges. ZBee213 fills this gap as part of the unified ZBee firmware family alongside ZBee154 (1.54-inch tags, covered on Hackster News at https://www.hackster.io/news/the-price-is-right-for-these-zigbee-displays-355e16c6c3db and Hackaday at https://hackaday.io/project/207483-zbee154) and ZBEE437 (4.37-inch tags at https://github.com/steanlab/ZBEE437).

**ZBee213** is a hybrid compilation combining the strongest parts of two sibling projects by the same author:
- **[steanlab/ZBee154](https://github.com/steanlab/ZBee154)** — the `TLSR8359` board layer, `PA7`/`SWS` coexistence, battery brownout protection, and bidirectional RP2040 verification workflow.
- **[steanlab/ZBEE437](https://github.com/steanlab/ZBEE437)** — the rectangular streaming UI engine, adaptive `dashboard` layout, runtime screen rotation, compressed LZ4/XOR `custom_image` streaming, `32x32` icons, packed multi-size fonts, and upper-flash protection map.

## Key Capabilities

- **Three panel/power variants covered out of the box:**
  - `ZBee213-Pro-JD79656` (`0x8213`) — Fitipower `JD79656` controller with `PB7` active-low power enable and `PA1` active-low `BUSY` (`Stellar Pro-213R-N-E4LW` and matching batches).
  - `ZBee213-SSD1680` (`0x8214`) — `SSD1680` controller with `PC5`/`PB7` enable and `PA1` active-high `BUSY`.
  - `ZBee213-UC` (`0x8215`) — `UC8151`/`UC8252` controller with `PC5` enable and `PA1` active-low `BUSY`.
- **Automatic hardware detection:** `tools/flash_zbee213.py` captures a verified `512 KiB` factory backup before flashing and automatically identifies which of the three builds matches your tag while blocking incompatible `212x104` (`MFN@`) labels.
- **7 ZCL `0xFC00` layouts:** `classic`, `sensor`, `alert`, `qr` (Versions 1–5 EC-L generated on-device), `chart` (up to 44 bars), `dashboard` (1–4 adaptive tiles with `Key|Value` alignment and inline `[icon]` tags), and `custom` (`250x122` BWR bitmaps streamed over Zigbee into `0x2E000..0x30FFF` via LZ4/XOR).
- **Orientation & typography:** Runtime `0° / 90° / 180° / 270°` rotation, 32 native `32x32` icons, and proportional UTF-8 DejaVu Sans fonts (Latin, Polish, Lithuanian, German, French, Russian/Ukrainian/Belarusian Cyrillic, UI symbols).
- **NFC tap & power safety:** Volatile `FM11NT083V` IRQ wake triggers a green LED double-flash and sends Zigbee `On/Off` `Toggle` (`0x0006`). Refreshes below `2550 mV` (`PB3` VBAT) are skipped to protect coin cells.

## Documentation

- [`docs/HARDWARE.md`](docs/HARDWARE.md) — `HS_EL5102_1M_62_04` PCB hardware reference, pinouts across controller batches, `JD79656` init sequence, `122`-in-`128` scanline packing, and `512 KiB` flash map.
- [`docs/FLASHING.md`](docs/FLASHING.md) — RP2040-Zero wiring, mandatory backup, variant auto-detection, and safe flashing.
- [`docs/PROTOCOL.md`](docs/PROTOCOL.md) — Zigbee `0xFC00` cluster attributes, layouts, icons, and `custom_image` commands.
- [`docs/RECOVERY.md`](docs/RECOVERY.md) — Flash lock (`SR1+SR2`), Deep Power-Down, and Raspberry Pi Pico unbricking.
