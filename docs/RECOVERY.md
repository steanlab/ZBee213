# Recovering / Unbricking Hanshow Stellar 2.13" & Polaris Pro 230SQ-N Tags

## Factory Reset Without Disassembly (NFC, `v0.6.0+`)

When a paired tag running `v0.6.0+` loses its old coordinator or was deleted with Force remove in Zigbee2MQTT, tap an NFC-enabled phone against the tag **5 times within 20 seconds**. Taps 1-2 flash **green** twice (normal `toggle` or `rejoin`), taps 3-4 flash **yellow** twice as a warning, and tap 5 flashes **red** twice, wipes Zigbee and saved display NV (`tl_bdbReset2FN()` and `nv_resetModule(NV_MODULE_APP)`), and reboots into `ZBee213 / Waiting...` in pairing mode.

On a factory-new tag, a single NFC tap flashes **yellow** twice and restarts Zigbee network steering (`sensorDevice_bdbNetworkSteerStart()`). Before closing or deploying a tag, test once with an NFC phone: a **yellow** double flash confirms factory-new state, while a **green** double flash means the tag is still bound to a network.

Shorting `NRST` to `GND` or removing batteries only performs a hardware reboot and does not clear Zigbee NV. Tags running older firmware (`<= v0.5.0`) that are still bound to an unreachable network must be reflashed by wire using `tools/flash_zbee213.py --apply` without `--no-wipe-nv` to clear `NV_1`/`NV_2` and upgrade to `v0.6.0+`.

## Why Browser TX-Only Flashers Fail

Halting the MCU immediately out of reset leaves newer SPI flash chips (`0xEB6013`, `0x681013`) in Deep Power-Down until `0xAB` + 5 ms is sent, and clearing only 8-bit `SR1` leaves 16-bit `SR1+SR2` (`0x407C`) `CMP`/`BP` protection active, causing silent write and erase failures. Always keep `PA7` (`SWS`) disconnected during battery operation, remove all batteries before wiring `SWS` + `NRST`, and never erase only sector `0` alone (Boot ROM falls back across `0x00000`, `0x20000`, `0x40000`).

Never run full Chip Erase (`0x60` / `0xC7`). Upper sectors (`0x7A000..0x7FFFF`) hold panel geometry (`0x7A000` on Stellar, `0x7E000` on Polaris Pro 230SQ-N), factory records (`0x7B000`), serial/barcode strings (`0x7D000`), and RF crystal calibration (`0x7F000`).

## Method 1 (Recommended): Bidirectional RP2040 (`tools/flash_zbee213.py`)

Follow [`docs/FLASHING.md`](FLASHING.md) with `tools/flash_zbee213.py --apply` to wake flash (`0xAB`), unlock 16-bit `SR1+SR2`, clear `NV_1`/`NV_2`, protect `>= 0x78000`, and verify full 512 KiB readback. If SWire fails to connect or halt via `GP2 -> NRST`, briefly tap `RST` to `GND` manually right when `Activate (...)` starts.

## Method 2 (Fallback): MicroPython Pico Unbrick (`tools/unlock_wipe.py`)

If you only have a Raspberry Pi Pico running MicroPython, remove all coin-cell batteries and wire it with a 1 kOhm series resistor on `GP0`:

| Pico Pin | Connection | Tag Pad |
| :--- | :--- | :--- |
| `GP0` | Through 1 kOhm resistor | `SWS` |
| `GP1` | Direct wire (tag side of resistor) | `SWS` |
| `GP3` | Direct wire | `NRST` / `RST` |
| `3V3` | Direct wire (3.3 V only) | `VCC` |
| `GND` | Direct wire | `GND` |

Then run:

```bash
mpremote run tools/unlock_wipe.py
