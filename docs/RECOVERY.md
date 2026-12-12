# Recovering / Unbricking Hanshow Stellar 2.13" Tags

## Why Browser TX-Only Flashers Fail

1. **SPI Flash Deep Power-Down:** Halting the MCU immediately out of reset leaves newer flash chips (`0xEB6013`, `0x681013`) in Deep Power-Down until `0xAB` + `5 ms` is sent.
2. **16-bit Write Protection (`SR1+SR2`, `0x407C`):** Clearing only 8-bit `SR1` leaves `CMP`/`BP` active, causing silent write/erase failures.
3. **Rapid Deep Sleep & `PA7` (`SWS`) Sharing:** Keep `PA7` disconnected during battery operation, and remove the battery before wiring `SWS` + `NRST`.
4. **Boot Fallback (`0x00000` -> `0x20000` -> `0x40000`):** Erasing only sector `0` causes Boot ROM to fall back to leftover OTA images.

> **Warning:** Never run full Chip Erase (`0x60` / `0xC7`). Upper sectors (`0x7A000..0x7FFFF`) hold panel geometry (`0x7A000`), serial/barcode strings (`0x7D000`), and RF crystal calibration (`0x7F000`).

## Method 1 (Recommended): Bidirectional RP2040 (`tools/flash_zbee213.py`)

Follow [`docs/FLASHING.md`](FLASHING.md) with `tools/flash_zbee213.py --apply` (wakes flash with `0xAB`, unlocks 16-bit `SR1+SR2`, clears `NV_1`/`NV_2`, protects `>= 0x78000`, and verifies full `512 KiB` readback).

## Method 2 (Fallback): MicroPython Pico Unbrick (`tools/unlock_wipe.py`)

If you only have a Raspberry Pi Pico running MicroPython (`GP0 -> SWS`, `GP3 -> NRST`, `3V3 -> VCC`, `GND -> GND`, battery removed):

```bash
mpremote run tools/unlock_wipe.py
```

This wakes flash (`0xAB`), clears `SR1`/`SR2`, and erases the boot slots (`0x000000`, `0x020000`, `0x040000`) while leaving `>= 0x78000` untouched. After power-cycling `VCC`, flash `ZBee213` via Method 1.
