# Flashing, Backup, and Variant Detection Guide (ZBee213 / Stellar 2.13")

Wired flashing and backup guide for **Hanshow Stellar Pro-213R-N-E4LW**, **Stellar-M3N-E31HA** (`250x122`), and **Stellar-MFN@-E31A** (`212x104`) TLSR8359 tags using the bidirectional RP2040-Zero SWire programmer ([`gerard780/hanshow-rp2040-programmer`](https://github.com/gerard780/hanshow-rp2040-programmer) v1.6) and [`tools/flash_zbee213.py`](../tools/flash_zbee213.py).

---

## Why `tools/flash_zbee213.py` is Required (Do Not Use `ZBee154`'s `flash_zbee.py` or WebSerial)

1. **Unidirectional browser WebSerial flashers give false `"Done"` messages:** Newer Hanshow SPI flash chips (`0xEB6013`, `0x681013`) stay in **Deep Power-Down** if CPU Stop (`0x0602 = 0x05`) halts the MCU before `0xAB` is sent, and have **16-bit `SR1+SR2` (`0x407C`, `BP` + `CMP`)** write protection enabled. TX-only flashers have no readback and report `"Done"` even when every erase/write fails.
2. **Stock `0x34000..0x3FFFF` bytes break `ZBee213` cold boot (`NV_1` collision):** Unlike `ZBee154`, `ZBee213` uses `0x34000..0x3FFFF` for Zigbee `NV_1` and `0x6E000..0x77FFF` for reset counter, `NV_2`, and Zigbee `MAC/F_Cfg`. On stock tags, `0x34000..0x3CFFF` is filled with `0x00`, and `0x3D000..0x3F620` contains active factory driver data. Leaving stale non-erased bytes inside `NV_1` causes `nv_init()` and Zigbee pairing to fail.
3. **Never run Chip Erase (`0x60` / `0xC7`):** Factory panel configuration (`0x7A000`), serial/barcode strings (`0x7D000`), and RF crystal calibration (`0x7F000`) live above `0x78000`. `tools/flash_zbee213.py` enforces a hard guard refusing any write or erase `>= 0x78000`.

---

## 1. Prepare the RP2040-Zero Programmer

1. Download **`dist/hanshow_pio_bridge.uf2`** (v1.6, `ENABLE_TAG_RESET=ON`) from [`gerard780/hanshow-rp2040-programmer`](https://github.com/gerard780/hanshow-rp2040-programmer/releases/tag/v1.6).
2. Hold `BOOT` on the RP2040-Zero while plugging in USB and copy `hanshow_pio_bridge.uf2` onto the `RPI-RP2` drive.
3. On Linux, run `flash_zbee213.py` with `sudo` or install a `udev` rule (`ATTRS{idVendor}=="cafe", ATTRS{idProduct}=="4012", MODE="0666"`) so `pyusb` can open the bridge.
4. Install Python dependencies:
   ```bash
   python3 -m pip install pyserial pyusb libusb-package
   ```
   On first run, `flash_zbee213.py` automatically locates a local `hanshow-rp2040-programmer` checkout or fetches the pinned `gerard780/hanshow-rp2040-programmer` helpers into `zbee213-cache/`.

---

## 2. Wiring (Mandatory Safety Rules)

For a solderless alternative to soldering wires directly to the tag pads, see the 3D-printed pogo-pin fixture in [`hardware/pogo-jig/`](../hardware/pogo-jig/README.md).

**Remove the coin-cell battery from the tag first** and disconnect USB while changing wires. Power the tag **only** from RP2040 `3V3` (never `5 V`).

| RP2040-Zero Pin | Connection | Tag Pad |
| :--- | :--- | :--- |
| `GND` | Direct wire | `GND` |
| `3V3` | Direct wire (`3.3 V` only) | `VCC` |
| `GP0` | **Through `1 kOhm` resistor** | `SWS` |
| `GP1` | **Direct wire** (tag side of resistor) | `SWS` |
| `GP2` | Direct wire (reset) | `NRST` / `RST` |

---

## 3. Step 1: Mandatory Backup & Automatic Variant Detection

Before flashing an unfamiliar tag (such as `Stellar-M3N-E31HA` or `Stellar-MFN@-E31A`), run `flash_zbee213.py` **without `--apply`** to capture a dual-verified `512 KiB` factory backup (`before-1.bin`) and auto-detect the display controller:

```bash
sudo python3 tools/flash_zbee213.py
```

*(Pass `-p /dev/ttyACM0` if auto-port selection does not pick `if00`, or `-b 460800` if SWire calibration struggles on noisy jumper wires.)*

### Expected Duration (Do Not Disconnect Mid-Run)

At `921600` baud, bidirectional verified readback and sector verification take ~`50 s` per `512 KiB` read (~`1 min 45 s` for backup-only mode, ~`4 min 20 s` for writes, and **~`6 min 30 s`** for a full verified `--apply` run).

### Variant Detection Results & Hardware Realities

| Detected Controller / Signature in `before-1.bin` | Recommended Firmware (`IMAGE_TYPE`) | Target Hardware |
| :--- | :--- | :--- |
| **`JD79656`** (`PB7` + `0x4D/0xF3/0xAA/0xA8`) | **`ZBee213-Pro-JD79656.bin`** (`0x8213`) | `Stellar Pro-213R-N-E4LW` and `Stellar-M3N@` `JD79656` batches (`250x122`) |
| **`MFN SSD1680`** (`0x7A000` `104x212` + `01 D3 00` / `44 00 0C` / `45 D3 00` / `21 00 80` + `PB7`) | **`ZBee213-MFN-SSD1680.bin`** (`0x8216`) | `Stellar-MFN@-E31A` (`HS_EL5102_1FM_60_00`, `212x104`) |
| **`SSD1680`** (`01 F9 00` / `44 00 0F` / `45 F9 00` / `22 C7`) | **`ZBee213-SSD1680.bin`** (`0x8214`) | `SSD1680` `Stellar-M3N` / `MN@` batches (`250x122`) |
| **`UC8151 / UC8252`** (`61 80 00 FA` / `61 7A 00 FA`) | **`ZBee213-UC.bin`** (`0x8215`) | `UC` `Stellar 213` batches (`250x122`) |
| **`212x104` non-SSD1680** (`UC` / `JD` signatures on `104x212`) | **Aborted (Unsupported)** | Unsupported `212x104` controller variants |

**Important field notes:**
- **Label sticker & `0x7A000` `type` byte are not decisive on `122x250`:** Both `Stellar-M3N@` (`0x7A000 type=0x03`, `122x250`) and `Stellar Pro-213R-N` (`0x7A000 type=0x04`, `122x250`) units run **`JD79656`** (`0x8213`). `Stellar-MFN@-E31A` (`104x212`, `111 DPI`) uses `type=0x02`.
- **`medium confidence` / `unknown` caveat:** If a `122x250` tag revision lacks an explicit driver block or raw init table, heuristic `opcode_window` detection (`medium` confidence) can occasionally suggest `SSD1680` on a `JD79656` unit. When confidence is not `high` on `122x250`, try **`ZBee213-Pro-JD79656.bin`** (`0x8213`) first.

Offline analysis on an existing `512 KiB` dump:

```bash
python3 tools/flash_zbee213.py --analyze-file before-1.bin
```

---

## 4. Step 2: Flash `ZBee213` (Verified)

Flash the matching `.bin` with `--apply`:

```bash
sudo python3 tools/flash_zbee213.py --apply ZBee213-Pro-JD79656.bin
```

For `Stellar-MFN@-E31A` (`HS_EL5102_1FM_60_00`, `212x104`):

```bash
sudo python3 tools/flash_zbee213.py --apply ZBee213-MFN-SSD1680.bin
```

What `--apply` enforces automatically:
1. Captures two identical `512 KiB` snapshots (`before-1.bin` and `before-2.bin`) before touching flash.
2. Refuses to flash if panel dimensions (`212x104` vs `250x122`) or a `high`-confidence detection mismatch the selected `.bin` (override with `--force` when switching variants).
3. Wakes flash (`0xAB`), clears 16-bit `SR1+SR2` (`0x40FC`), erases stale `0x2E000..0x33FFF` and `NV_1`/`NV_2` (`0x34000..0x41FFF`, `0x6E000..0x77FFF`), writes the firmware with sector `0` last, verifies full `512 KiB` readback plus `after[0x78000:] == before[0x78000:]`, and rolls back touched sectors on error.

*(Append `--no-wipe-nv` when re-flashing an existing `ZBee213` tag by wire to keep Zigbee pairing. Future updates should use **Zigbee OTA** with the matching `.zigbee` file.)*

---

## 5. Step 3: After Flashing & Troubleshooting

1. Wait for `Verified OK! Full flash matches expected image` (~`6 min 30 s` total).
2. **Disconnect `SWS` and `3V3`** from the tag (`PA7` shares `SWS` with the active-low blue LED, so leaving `SWS` wired interferes with blue flashes and deep sleep).
3. Insert a fresh `3.0 V` battery: green LED (`PD3`) blinks twice within 1 second, and the `ZBee213 / Waiting... / ID 8213` (or `ID 8216` on MFN) splash appears in ~15 to 25 seconds.

### Troubleshooting

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| **Green LED blinks twice on battery, but screen stays completely blank/static** | Wrong display controller / `EPD_ENABLE` variant (e.g. `ZBee213-SSD1680.bin` drives `PB7=1`, leaving a `JD79656` or `MFN` panel unpowered while MCU & radio run normally) | Power off, reconnect RP2040, and flash the matching `.bin` with `--apply --force`. Because `SWS`, `LED`, `VBAT`, and `>= 0x78000` protection are identical across all builds, switching variants is safe |
| **`SW-CLK ~16-22 MHz`, `SWS calibration failed`, or `CPU halt` mismatch** | Out of reset, TLSR8359 boots on its uncalibrated RC oscillator (`~16-22 MHz`) and `PA7` (`SWS`) shares `LED_BLUE` | Use this repo's `flash_zbee213.py` (with `set_sws_auto_speed`), verify `GP2 -> NRST` wiring, remove battery, and retry with `-b 460800` |
