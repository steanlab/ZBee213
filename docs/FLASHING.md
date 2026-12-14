# Flashing, Backup, and Variant Detection Guide (ZBee213 / Stellar 2.13")

Wired flashing and backup guide for **Hanshow Stellar Pro-213R-N-E4LW**, **Stellar-M3N-E31HA**, and compatible 2.13" `250x122` TLSR8359 tags using the bidirectional RP2040-Zero SWire programmer ([`gerard780/hanshow-rp2040-programmer`](https://github.com/gerard780/hanshow-rp2040-programmer) v1.6) and [`tools/flash_zbee213.py`](../tools/flash_zbee213.py).

---

## Why `tools/flash_zbee213.py` is Required (Do Not Use `ZBee154`'s `flash_zbee.py` or WebSerial)

1. **Unidirectional browser WebSerial flashers give false `"Done"` messages:** Newer Hanshow SPI flash chips (`0xEB6013`, `0x681013`) stay in **Deep Power-Down** if CPU Stop (`0x0602 = 0x05`) halts the MCU before `0xAB` is sent, and have **16-bit `SR1+SR2` (`0x407C`, `BP` + `CMP`)** write protection enabled. TX-only flashers have no readback and report `"Done"` even when every erase/write fails.
2. **Stock `0x34000..0x3FFFF` bytes break `ZBee213` cold boot (`NV_1` collision):** Unlike `ZBee154`, `ZBee213` uses `0x34000..0x3FFFF` for Zigbee `NV_1` and `0x6E000..0x77FFF` for reset counter, `NV_2`, and Zigbee `MAC/F_Cfg`. On stock `Stellar Pro-213R-N-E4LW` tags, `0x34000..0x3CFFF` is filled with `0x00`, and `0x3D000..0x3F620` contains active factory image/driver data. Using `flash_zbee.py` from `ZBee154` (which only writes `0x00000..len` without wiping `0x34000..0x41FFF`) leaves stale non-erased bytes inside `NV_1`, causing `nv_init()` and Zigbee pairing to fail.
3. **Never run Chip Erase (`0x60` / `0xC7`):** Factory panel configuration (`0x7A000`), serial/barcode strings (`0x7D000`), and RF crystal load-capacitor calibration (`0x7F000 = 0x50`) live above `0x78000`. `tools/flash_zbee213.py` enforces a hard guard refusing any write or erase `>= 0x78000`.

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

Before flashing an unfamiliar tag (such as `Stellar-M3N-E31HA`), run `flash_zbee213.py` **without `--apply`** to capture a dual-verified `512 KiB` factory backup (`before-1.bin`) and auto-detect the display controller:

```bash
sudo python3 tools/flash_zbee213.py
```

*(Pass `-p /dev/ttyACM0` if auto-port selection does not pick `if00`, or `-b 460800` if SWire calibration struggles on noisy jumper wires.)*

### Expected Duration (Do Not Disconnect Mid-Run)

At `921600` baud, bidirectional verified readback and sector verification take:
- **Single `512 KiB` read:** ~`50 s` (`before-1.bin`, `before-2.bin`, or `after.bin`)
- **Backup-only run** (two reads): ~`1 min 45 s`
- **Write phase** (~59 sectors from stock): ~`4 min 20 s`
- **Full verified `--apply` run** (`before-1` + `before-2` + write + `after` verify): **~`6 min 30 s`**

### Variant Detection Results & Hardware Realities

The tool inspects `before-1.bin` and reports the detected controller and confidence level:

| Detected Controller / Signature in `before-1.bin` | Recommended Firmware (`IMAGE_TYPE`) | Target Hardware |
| :--- | :--- | :--- |
| **`JD79656`** (`PB7` + `0x4D/0xF3/0xAA/0xA8`) | **`ZBee213-Pro-JD79656.bin`** (`0x8213`) | `Stellar Pro-213R-N-E4LW` and `Stellar-M3N@` `JD79656` batches |
| **`SSD1680`** (`01 F9 00` / `44 00 0F` / `45 F9 00` / `22 C7`) | **`ZBee213-SSD1680.bin`** (`0x8214`) | `SSD1680` `Stellar-M3N` / `MN@` batches |
| **`UC8151 / UC8252`** (`61 80 00 FA` / `61 7A 00 FA`) | **`ZBee213-UC.bin`** (`0x8215`) | `UC` `Stellar 213` batches |
| **`212x104` (`0x7A000` / `0x7E000` dimensions `104x212`)** | **Aborted (Incompatible)** | Older `Stellar-MFN@` (`212x104`) hardware |

**Important field notes:**
- **Label sticker & `0x7A000` `type` byte are not decisive:** Both `Stellar-M3N@` (`0x7A000 type=0x03`, `122x250`) and `Stellar Pro-213R-N` (`0x7A000 type=0x04`, `122x250`) units have been observed running **`JD79656`** (`0x8213`). Byte `type=0x04` is also used on `122x250` panels, not just `104x212`.
- **`medium confidence` / `unknown` caveat:** If a tag revision does not contain an explicit driver block or raw init table, heuristic `opcode_window` detection (`medium` confidence) can occasionally misclassify a `JD79656` tag as `SSD1680`. When confidence is not `high`, try **`ZBee213-Pro-JD79656.bin`** (`0x8213`) first.

You can also run offline auto-detection on an existing `512 KiB` dump file without hardware connected:

```bash
python3 tools/flash_zbee213.py --analyze-file before-1.bin
```

---

## 4. Step 2: Flash `ZBee213` (Verified)

Download the build artifact `.bin` matching your tag from GitHub Releases and flash with `--apply`:

```bash
sudo python3 tools/flash_zbee213.py --apply ZBee213-Pro-JD79656.bin
```

What `--apply` enforces automatically:
1. Captures two identical `512 KiB` snapshots (`before-1.bin` and `before-2.bin`) before touching flash.
2. Refuses to flash if a `high`-confidence detection mismatches the selected `.bin` (override with `--force` when switching firmware variants).
3. Wakes flash (`0xAB`), clears 16-bit `SR1+SR2` (`0x40FC`), erases stale `0x2E000..0x30FFF` and `NV_1`/`NV_2` (`0x34000..0x41FFF`, `0x6E000..0x77FFF`), writes the firmware with sector `0` last, and verifies full `512 KiB` readback plus `after[0x78000:] == before[0x78000:]`.
4. Automatically rolls back touched sectors from `before-1.bin` if any verification error occurs.

*(If re-flashing an already-installed `ZBee213` tag by wire and you want to preserve its Zigbee pairing and saved display state, append `--no-wipe-nv`. Once `ZBee213` is running, future firmware updates should be sent over **Zigbee OTA** using the `.zigbee` file matching your `IMAGE_TYPE`.)*

---

## 5. Step 3: After Flashing & Troubleshooting

1. Wait for `Verified OK! Full flash matches expected image` (~`6 min 30 s` total).
2. **Disconnect `SWS` and `3V3`** from the tag (`PA7` shares `SWS` with the active-low blue LED; leaving `SWS` wired interferes with blue flashes and deep sleep).
3. Insert a fresh `3.0 V` battery:
   - Within 1 second, the green LED (`PD3`) blinks twice.
   - Within ~15 to 25 seconds, the e-paper displays the `ZBee213 / Waiting... / ID 8213` splash screen.

### Troubleshooting

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| **Green LED blinks twice on battery, but screen stays completely blank/static** | Wrong display controller / `EPD_ENABLE` variant (e.g. `ZBee213-SSD1680.bin` drives `PB7=1`, leaving a `JD79656` panel unpowered while MCU & radio run normally) | Power off, reconnect RP2040, and flash the next `.bin` with `--apply --force` (start with `ZBee213-Pro-JD79656.bin`, then `UC`, then `SSD1680`). Because `SWS`, `LED`, `VBAT`, and `>= 0x78000` protection are identical across all 3 builds, switching variants is safe |
| **`SW-CLK ~16–22 MHz`, `SWS calibration failed`, or `CPU halt` mismatch** | Out of reset, TLSR8359 boots on its uncalibrated RC oscillator (`~16–22 MHz`) and `PA7` (`SWS`) shares `LED_BLUE` | Use this repo's `flash_zbee213.py` (which preserves `set_sws_auto_speed`), verify `GP2 -> NRST` wiring, remove battery, and retry with `-b 460800` |
