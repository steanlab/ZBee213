# Flashing, Backup, and Variant Detection Guide (ZBee213 / Stellar 2.13" & Polaris 230SQ-N)

Wired flashing and backup guide for Hanshow Stellar Pro-213R-N-E4LW, Stellar-M3N-E31HA (250x122), Stellar-MFN@-E31A (212x104), and Polaris Pro 230SQ-N (250x122 BWRY) TLSR8359 tags using the bidirectional RP2040-Zero SWire programmer ([gerard780/hanshow-rp2040-programmer](https://github.com/gerard780/hanshow-rp2040-programmer) v1.6) and [`tools/flash_zbee213.py`](../tools/flash_zbee213.py).

---

## Why `tools/flash_zbee213.py` is Required

Unidirectional browser WebSerial flashers give false "Done" messages because newer Hanshow SPI flash chips (`0xEB6013`, `0x681013`) stay in Deep Power-Down if CPU Stop (`0x0602 = 0x05`) halts the MCU before `0xAB` is sent, and have 16-bit `SR1+SR2` (`0x407C`, `BP` + `CMP`) write protection enabled. TX-only flashers have no readback and report success even when every erase and write fails.

Existing bytes in `0x34000..0x3FFFF` also break ZBee213 cold boot (`NV_1` collision). Unlike ZBee154, ZBee213 uses `0x34000..0x3FFFF` for Zigbee `NV_1` and `0x6E000..0x77FFF` for reset counter, `NV_2`, and Zigbee `MAC/F_Cfg`. Leaving pre-existing bytes in `0x34000..0x41FFF` (or `0x46000..0x47FFF` and `0x4C000..0x4DFFF` on Polaris) breaks `nv_init()` and Zigbee pairing.

Never run Chip Erase (`0x60` / `0xC7`). Factory panel configuration (`0x7A000` on Stellar, `0x7E000` on Polaris), factory records (`0x7B000`), serial/barcode strings (`0x7D000`), and RF crystal load-capacitor calibration (`0x7F000`) live above `0x78000`. `tools/flash_zbee213.py` enforces a hard guard refusing any write or erase `>= 0x78000`.

---

## 1. Prepare the RP2040-Zero Programmer

1. Download `dist/hanshow_pio_bridge.uf2` (v1.6, `ENABLE_TAG_RESET=ON`) from [gerard780/hanshow-rp2040-programmer v1.6](https://github.com/gerard780/hanshow-rp2040-programmer/releases/tag/v1.6).
2. Hold `BOOT` on the RP2040-Zero while plugging in USB and copy `hanshow_pio_bridge.uf2` onto the `RPI-RP2` drive.
3. On Linux, run `flash_zbee213.py` with `sudo` or install a `udev` rule (`ATTRS{idVendor}=="cafe", ATTRS{idProduct}=="4012", MODE="0666"`) so `pyusb` can open the bridge.
4. Install Python dependencies, after which `flash_zbee213.py` automatically detects a local checkout or fetches the pinned programmer commit (`6a044d631763308db7dfca55a9e2ec87ba63513b`) into `zbee213-cache/`:
   ```bash
   python3 -m pip install pyserial pyusb libusb-package
   ```

---

## 2. Wiring (Mandatory Safety Rules)

Remove all coin-cell batteries from the tag first and disconnect USB while changing wires. Power the tag only from RP2040 `3V3` (never 5 V).

| RP2040-Zero Pin | Connection | Tag Pad |
| :--- | :--- | :--- |
| `GND` | Direct wire | `GND` |
| `3V3` | Direct wire (3.3 V only) | `VCC` |
| `GP0` | Through 1 kOhm resistor | `SWS` |
| `GP1` | Direct wire (tag side of resistor) | `SWS` |
| `GP2` | Direct wire (reset) | `NRST` / `RST` |

Automatic reset via `GP2 -> NRST/RST` requires `hanshow_pio_bridge.uf2` with `ENABLE_TAG_RESET=ON`. If `flash_zbee213.py` or `probe_213.py` fails to connect or halt the CPU, briefly tap `RST` to `GND` manually right when `Activate (...)` starts.

On Polaris Pro 230SQ-N (HSEL3_02_30M_35), remove both parallel CR2450 cells. The Stellar 3D pogo-jig does not fit this board. The 4-pad group exposes `RST`, `TXD`, `RXD`, and `SWS` (`SWS` sits directly above `RXD`), while `VCC` and `GND` connect separately at the battery terminals or labeled `VCC`/`GND` test points near the booster section.

---

## 3. Step 1: Mandatory Backup & Automatic Variant Detection

Before flashing an unfamiliar tag, run `flash_zbee213.py` without `--apply` to capture a dual-verified 512 KiB backup (`before-1.bin`) and auto-detect the display controller (pass `-p /dev/ttyACM0` if auto-port selection does not pick `if00`, or `-b 460800` if SWire fails on noisy wires):

```bash
sudo python3 tools/flash_zbee213.py
```

Measured at 921600 baud with full readback verification, a single 512 KiB read takes ~50 s, a backup-only run takes ~1 min 45 s, writing ~59 sectors takes ~4 min 20 s, and a full verified `--apply` run takes ~6 min 33 s. Do not disconnect mid-run.

| Detected Controller / Signature in `before-1.bin` | Recommended Firmware (`IMAGE_TYPE`) | Target Hardware |
| :--- | :--- | :--- |
| JD79656 (`0x3D000` + `0x4D/0xF3/0xAA/0xA8` + `PB7`) | `ZBee213-Pro-JD79656.bin` (`0x8213`) | Stellar Pro-213R-N-E4LW and Stellar-M3N@ JD79656 batches (250x122 BWR) |
| MFN SSD1680 (`0x7A000` 104x212 + `01 D3 00` / `44 00 0C` / `45 D3 00` / `21 00 80` + `PB7`) | `ZBee213-MFN-SSD1680.bin` (`0x8216`) | Stellar-MFN@-E31A (HS_EL5102_1FM_60_00, 212x104 B/W) |
| SSD1680 (`01 F9 00` / `44 00 0F` / `45 F9 00` / `22 C7`) | `ZBee213-SSD1680.bin` (`0x8214`) | SSD1680 Stellar-M3N / MN@ batches (250x122 BWR) |
| UC8151 / UC8252 (`61 80 00 FA` / `61 7A 00 FA`) | `ZBee213-UC.bin` (`0x8215`) | UC Stellar 213 batches (250x122 BWR) |
| Polaris Pro 230SQ-N (`0x7A000` empty + `0x7E000` 122x250 `size=230` `pinout_mode=1` `panel_code=0x26`) | `ZBee213-Polaris230-BWRY.bin` (`0x8217`) | Polaris Pro 230SQ-N (HSEL3_02_30M_35, 250x122 4-color BWRY) |
| 212x104 non-SSD1680 | Aborted (Unsupported) | Unsupported 212x104 controller variants |

Label markings and the `0x7A000` `type` byte are not decisive on 122x250 tags: retail Stellar-M3N@ (`type=0x03`) and Stellar Pro-213R-N (`type=0x04`) samples were both verified to use JD79656 (`0x8213`). Stellar-MFN@-E31A (104x212, 111 DPI) uses `type=0x02`, while Polaris Pro 230SQ-N leaves `0x7A000` erased (`0xFF`) and stores `122x250 size=230 pinout_mode=1 panel_code=0x26` at `0x7E000`. Never flash `ZBee213-Pro-JD79656.bin` onto Polaris Pro 230SQ-N because `pinout_mode=1` swaps SPI pins, removes `EPD_ENABLE`, moves VBAT to `PB0`, and uses 2-bpp BWRY frames. On some Pro-213R-N backups without a `0x3D000` signature, heuristic detection (`medium` confidence) can falsely suggest SSD1680, so only `high`-confidence detections and explicit dimension/`pinout_mode` checks lock flashing. For `medium`/`low` guesses on 122x250 Stellar tags, start with `ZBee213-Pro-JD79656.bin`.

You can also run offline auto-detection on an existing 512 KiB backup without hardware connected:

```bash
python3 tools/flash_zbee213.py --analyze-file before-1.bin
```

---

## 4. Step 2: Flash `ZBee213` (Verified)

Download the `.bin` matching your tag and flash with `--apply`:

```bash
sudo python3 tools/flash_zbee213.py --apply ZBee213-Pro-JD79656.bin
```

For Stellar-MFN@-E31A (212x104 B/W), pass `ZBee213-MFN-SSD1680.bin`. For Polaris Pro 230SQ-N (250x122 4-color BWRY), pass `ZBee213-Polaris230-BWRY.bin`:

```bash
sudo python3 tools/flash_zbee213.py --apply ZBee213-Polaris230-BWRY.bin
```

1. Captures two identical 512 KiB snapshots (`before-1.bin` and `before-2.bin`) before touching flash.
2. Refuses to flash if panel dimensions, Polaris vs Stellar hardware, or a `high`-confidence detection do not match the selected `.bin` (override with `--force` when switching variants).
3. Wakes flash (`0xAB`), clears 16-bit `SR1+SR2` (`0x40FC`), erases stale `0x2E000..0x33FFF`, `NV_1`/`NV_2` (`0x34000..0x41FFF`, `0x6E000..0x77FFF`), and Polaris image slots (`0x46000..0x47FFF`, `0x4C000..0x4DFFF`), writes firmware with sector `0` last, and verifies full 512 KiB readback plus `after[0x78000:] == before[0x78000:]`.
4. Automatically rolls back touched sectors from `before-1.bin` if any verification error occurs.

When re-flashing an existing ZBee213 tag by wire and you want to preserve Zigbee pairing and saved display state, append `--no-wipe-nv` (omit `--no-wipe-nv` if upgrading an old `<= v0.5.0` tag stuck on an unreachable network so `NV_1`/`NV_2` are cleared). Once ZBee213 is running, send future updates over Zigbee OTA using the `.zigbee` file matching your `IMAGE_TYPE`.

---

## 5. Step 3: After Flashing & Troubleshooting

1. Wait for `Verified OK! Full flash matches expected image` (~6 min 33 s total).
2. Disconnect `SWS` and `3V3` from the tag (`PA7` shares `SWS` with the active-low blue LED, so leaving `SWS` wired interferes with blue flashes and deep sleep).
3. Insert fresh 3.0 V batteries. Within 1 second the status LED blinks **yellow** twice (confirming factory-new pairing mode, or **green** if NV was preserved), and within ~15 to 25 seconds the e-paper shows the `ZBee213 / Waiting... / ID 8213` (`8216` on MFN, `8217` on Polaris Pro 230SQ-N) splash screen. Tapping an NFC phone confirms state anytime: double **yellow** restarts pairing on a factory-new tag, while 5 taps within 20 s reset a paired tag.

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| LED blinks twice on battery, but screen stays blank/static | Wrong controller or `EPD_ENABLE` build (e.g., SSD1680 drives `PB7=1`, leaving JD79656/MFN unpowered, or JD79656 flashed onto Polaris 230SQ-N) | Power off, reconnect RP2040, and flash the matching `.bin` with `--apply --force`. Switching variants is non-destructive because `>= 0x78000` is protected |
| `SW-CLK ~16-22 MHz`, `SWS calibration failed`, or `CPU halt` mismatch | Cold-boot RC runs at ~16-22 MHz, `PA7` shares `LED_BLUE`, or running 48 MHz firmware enters deep sleep before `activate` catches it | Ensure `GP2 -> NRST` is connected (if it still fails to connect, briefly tap `RST` to `GND` manually during `Activate`), remove batteries, and retry with `-b 460800` |
