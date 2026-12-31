# Protocol: ZBee213 on Zigbee (250x122 BWR/BWRY & 212x104 B/W)

ZBee213 is a Zigbee 3.0 Sleepy End Device (`modelId`: `"ZBee213"`, `manufacturerName`: `"steanlab"`). Standard clusters handle Basic, Power Configuration (battery voltage and percentage via `PB3` on Stellar or `PB0` on Polaris), Identify (LED pulse-blink), Poll Control, Diagnostics, Zigbee OTA Upgrade, and an outgoing On/Off (`0x0006`) client cluster in `outClusterList` for NFC taps.

Display layouts, icons, QR/chart rendering, custom images, LED alerts, and panel telemetry live in custom cluster `0xFC00` (`MANUFACTURER_CODE_NONE`).

## OTA `IMAGE_TYPE`

| Binary | `IMAGE_TYPE` | Target Hardware |
| :--- | :--- | :--- |
| `ZBee213-Pro-JD79656` | `0x8213` | Hanshow Stellar Pro-213R-N-E4LW (JD79656 250x122 BWR, `PB7=0` enable, `PA1` active-low busy) |
| `ZBee213-SSD1680` | `0x8214` | Hanshow Stellar-M3N / MN@ (SSD1680 250x122 BWR, `PC5+PB7` enable, `PA1` active-high busy) |
| `ZBee213-UC` | `0x8215` | Hanshow Stellar 2.13" UC revisions (UC8151/UC8252 250x122 BWR, `PC5` enable, `PA1` active-low busy) |
| `ZBee213-MFN-SSD1680` | `0x8216` | Hanshow Stellar-MFN@-E31A (HS_EL5102_1FM_60_00, SSD1680 212x104 B/W freezer, `PB7=0` enable, `PA1` active-high busy) |
| `ZBee213-Polaris230-BWRY` | `0x8217` | Hanshow Polaris Pro 230SQ-N (HSEL3_02_30M_35, JD79667 250x122 4-color BWRY, `pinout_mode=1`, no `EPD_ENABLE`, `PB0` VBAT, NFC `0xA6`/`0xAE`) |

## Cluster `0xFC00` Attributes

| ID | Name | Type | Access | Details |
| :--- | :--- | :--- | :--- | :--- |
| `0x0000` | Line 1 | `CHAR_STR` (`0x42`) | R / W | UTF-8 text (120-B max stored/rendered, 256-B ZCL buffer), QR payload (<= 106 B), or `[icon] Key|Value` for `dashboard` |
| `0x0001` | Line 2 | `CHAR_STR` (`0x42`) | R / W | Title, QR caption, or `dashboard` tile 2 (120-B max) |
| `0x0002` | Line 3 | `CHAR_STR` (`0x42`) | R / W | Subtitle or `dashboard` tile 3 (120-B max) |
| `0x0003` | Line 4 | `CHAR_STR` (`0x42`) | R / W | Footer, up to 44 ASCII chart points `chr(32 + 0..92)`, or `dashboard` tile 4 (120-B max) |
| `0x0004` | Accent | `UINT8` (`0x20`) | R / W | `0` normal, `1` yellow (native yellow on Polaris `0x8217`, falls back to red on BWR or black/inverted on MFN B/W), `2` red |
| `0x0005` | Panel timeouts | `UINT8` (`0x20`) | R, Reportable | `0..255` BUSY timeout count |
| `0x0006` | Notify LED | `UINT8` (`0x20`) | R / W | `0` off, `1` red, `2` green, `3` blue, `4` yellow (5 s pulse-blink, resets to `0`) |
| `0x0007` | Panel temp raw | `UINT16` (`0x21`) | R, Reportable | Raw 16-bit panel temp (`CMD 0x40` on JD79656/JD79667, `0x1B` on SSD1680/MFN, `temp_c = signed_i16 / 256.0`, `0` on `ZBee213-UC`) |
| `0x0008` | Invert | `BOOLEAN` (`0x10`) | R / W | `0` light background, `1` dark background |
| `0x0009` | Icon | `UINT16` (`0x21`) | R / W | `0` none, `1..32` built-in 32x32 icons |
| `0x000A` | Layout | `UINT8` (`0x20`) | R / W | `0` classic, `1` sensor, `2` alert, `3` qr, `4` chart, `5` custom, `6` dashboard |
| `0x000B` | Refresh seq | `UINT16` (`0x21`) | R, Reportable | Increments on every completed refresh |
| `0x000C` | Panel status | `UINT8` (`0x20`) | R, Reportable | `0` ok, `1` refreshing, `2` low_battery_skip, `3` busy_timeout, `4` qr_error, `5` img_error |
| `0x000D` | Rotation | `UINT8` (`0x20`) | R / W | `0` = 0 deg, `1` = 90 deg, `2` = 180 deg, `3` = 270 deg |

## NFC Tap Behavior (`v0.6.0+`)

On a factory-new tag, a single NFC tap flashes the **yellow** LED twice and immediately restarts Zigbee network steering (`sensorDevice_bdbNetworkSteerStart()`). On a paired tag, taps 1-2 flash **green** twice and send On/Off `Toggle` (`0x0006`) with a 30 s fast-poll window when online, or call `app_rejoinNow()` when disconnected. Taps 3-4 within 20 s flash **yellow** twice as a reset warning without sending `Toggle`. Tap 5 within 20 s flashes **red** twice, waits for any active EPD refresh to finish safely, clears Zigbee and panel NV (`tl_bdbReset2FN()` and `nv_resetModule(NV_MODULE_APP)`), and reboots into factory-new pairing mode.

## Custom Image Upload Commands (`0xFC00`, Flash Slot `0x2E000..0x33FFF` A/B)

Upload uses four cluster commands: `0x10` (`CMD_IMG_BEGIN`: `[totalLen:u32 LE][crc32:u32 LE][format:u8]`, format `1` = LZ4 2048-B ring, format `2` = per-scanline XOR + LZ4, max 12,032 B; or UTF-8 `ZBS1` scene <= 512 B), `0x11` (`CMD_IMG_DATA`: `[offset:u32 LE][bytes...]`, contiguous chunks <= 44 B that trigger a 15 s fast-poll window and block sleep up to 30 s), `0x12` (`CMD_IMG_END`: verifies CRC-32/ISO-HDLC and runs `zbs1_validate` for `ZBS1` or `lz_check` for bitmaps, commits to the inactive A/B slot `0x2E000` or `0x31000`, and refreshes), and `0x13` (`CMD_IMG_ABORT`: cancels active upload).

Uncompressed bitmap geometry is 250 physical scanlines x 32 bytes/scanline (8,000 bytes, active pixels `0..121` with 6 trailing pad bits) on 250x122 tags, or 212 physical scanlines x 26 bytes/scanline (5,512 bytes, 104 active pixels exact) on Stellar-MFN@ (`0x8216`, B/W where `2/3` maps to Black), both 2-bpp MSB-first (`0`=Black, `1`=White, `2`=Yellow on `0x8217` or Red on BWR, `3`=Red).

## Compact Scene Format: `ZBS1` (Multi-Sensor 24h Sparklines)

`ZBS1` delivers 1 to 4 sensor cards (icons, titles, current/min/max values, and up to 48-hour sparklines) as a compact ~220–300 B UTF-8 payload (`8..512` B max) through `custom_image` (`format = 2`) instead of a full bitmap:

    ZBS1,<count>,<hours>
    <icon_id>|<title>|<cur>|<min>|<max>|<spark>
    ...

- **Header:** `count` (`1..4`), `hours` (`1..48`), `\n` or `\r\n` line endings. Firmware also accepts one optional leading `\n`/`\r` before `ZBS1,` so unmodified Z2M `26.146`/`26.147` does not misinterpret `"ZB"` (`0x5A 0x42`) as a binary 7-byte header (upstream fix merged in `zigbee-herdsman-converters` #14311).
- **Sensor lines:** `icon_id` (`0..32` matching built-in `panel_icons.h`), `cur` including unit (e.g. `22.8°C`), and `spark` (`1..48` points: `0..9` = levels `0..9`, `A..V` / `a..v` = levels `10..31`, `.` = missing hour).
- **On-tag behavior:** `CMD_IMG_END` validates the payload, switches `layout` to `5` (`custom`) automatically, and skips physical e-paper refreshes when the scene CRC + `rotation` + `invert` + `accent` match `last_rendered_hash`. Unlike pre-rotated LZ4 bitmaps, `ZBS1` renders procedurally and honors all 4 rotations, `invert`, and display-appropriate `accent` (yellow bars + dark contour on `0x8217`, red peak/latest bars on BWR/Polaris red, monochrome on `0x8216`). Built-in `32x32` icons draw only when tile `tw >= 170 && th >= 104`, and `min`/`max` labels appear left of the sparkline only when `gw >= 2 * spark_len` and `gh >= 2 * sm_h + 2`.

## Built-in Icons (`0x0009` and Inline `[icon]` Prefix)

Available IDs: `0` `none`, `1` `thermometer`, `2` `humidity`, `3` `door_open`, `4` `door_closed`, `5` `window_open`, `6` `lock`, `7` `unlock`, `8` `sun`, `9` `cloud`, `10` `rain`, `11` `snow`, `12` `trash`, `13` `washer`, `14` `water_drop`, `15` `flame`, `16` `wifi`, `17` `battery_low`, `18` `alert`, `19` `check`, `20` `cross`, `21` `bell`, `22` `lightbulb`, `23` `plug`, `24` `home`, `25` `battery_full`, `26` `motion`, `27` `garage`, `28` `fan`, `29` `air`, `30` `moon`, `31` `mail`, `32` `energy`.

Prefix any `line1..line4` string with `[icon_name] ` in Zigbee2MQTT (`0x1C, 0x40 + id` on the wire) or `Key|Value` in `dashboard` and `classic` layouts.
