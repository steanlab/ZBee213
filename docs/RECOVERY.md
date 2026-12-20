# Recovering / Unbricking Hanshow Stellar 2.13" & Polaris Pro 230SQ-N Tags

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
```

This wakes flash (`0xAB`), clears `SR1`/`SR2`, and erases the boot slots (`0x000000`, `0x020000`, `0x040000`) while leaving `>= 0x78000` untouched. After power-cycling `VCC`, flash ZBee213 via Method 1.
