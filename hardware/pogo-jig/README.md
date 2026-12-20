# Solderless Pogo-Pin Programming Jig (ZBee213)

This two-part 3D-printed fixture programs Hanshow Stellar Pro-213R-N, Stellar-M3N@ (HS_EL5102_1M_62_04), and Stellar-MFN@-E31A (HS_EL5102_1FM_60_00) electronic shelf labels without soldering to the tag. Polaris Pro 230SN (HSEL3_02_30M_35) uses a different pad layout and does not fit this jig, so wire its `RST`, `SWS`, `VCC`, and `GND` pads as described in [`docs/FLASHING.md`](../../docs/FLASHING.md). The tag rests PCB-side up inside the tray, while a snap-over cap presses five spring-loaded `P75-E2` pogo pins onto the `2x4` pad header and wires them to an onboard **Waveshare RP2040-Zero**. You can also inspect the parts in interactive 3D in the Custom parts and enclosures section on `<HACKSTER_URL>` or watch the print simulation timelapse on Vimeo (`<VIMEO_URL>`).

## Files and Required Hardware

| File / Part | Qty | Purpose |
| :--- | :--- | :--- |
| `zbee213_pogo_tray.stl` | 1 | Main tag tray with snap-tab recesses, antenna-end chamfer key, finger notch, and rubber-band grooves |
| `zbee213_pogo_cap.stl` | 1 | Pre-flipped cap with battery-bay boss, `1.15 mm` bores, pin labels, and stepped `RP2040-Zero` pocket |
| `zbee213_pogo_tray_test.stl` | 1 | Quick 15-minute test slice to verify housing and snap-tab fit before printing the full fixture |
| `zbee213_pogo_calib.stl` | 1 | Minimal calibration cap without branding or `RP2040-Zero` pocket for marker-ink alignment testing |
| `P75-E2` pogo pins | 5 | `1.02 mm` brass barrel, `1.30 mm` conical tip, `~16.5 mm` length (buy 10 units for spares) |
| Waveshare `RP2040-Zero` | 1 | Bidirectional SWire programmer running `hanshow_pio_bridge.uf2` v1.6 |
| `1 kOhm` `0.25 W` resistor | 1 | Mandatory series resistor between `GP0` and `SWS` (`GP1` connects directly on the pin side) |
| Thin flexible wire (`28-30 AWG`) | 5 | Individual strands stripped from a USB or twisted-pair cable |
| Standard rubber bands | 2 | Clamp the cap evenly against pogo-pin spring force |
| Adhesives and drill bit | 1 | Two-part epoxy, hot melt glue, and a `1.05 to 1.1 mm` drill bit for hand-reaming bores |

## Stage 1. Printing and Fit Verification

Print all files in **PETG** using a `0.4 mm` nozzle, `0.16 mm` layer height, 3 to 4 perimeters, 25 to 30 percent infill, and supports disabled. `zbee213_pogo_cap.stl` is already rotated upside down so the flat top face sits on the build plate without supports. For high-contrast lettering on the `ZBEE213` and `steanlab` markings, insert a filament color change after layer 2 (`0.32 mm`).

https://github.com/user-attachments/assets/3a4db1b0-2247-421e-b15e-da1fabd34772

Always print `zbee213_pogo_tray_test.stl` and `zbee213_pogo_calib.stl` first. Remove the plastic battery cradle holding both `CR2450` cells from the tag, then place the bare housing PCB-side up into the test tray with the antenna end (crossed-out `Pb` logo and `+` mark) pointing toward the chamfered corner key and the `HS_EL5102` silkscreen facing the finger notch. The housing must sit flat without rocking and the snap tabs must slide cleanly into both side recesses.

## Stage 2. Bottom-Up P75-E2 Pins and Marker Alignment Test

Because `P75-E2` pins have a `1.30 mm` conical tip and a `1.02 mm` barrel while the printed bores are `1.15 mm`, they cannot be pushed in from the top. Insert all five pins **bottom-up** (tail first from the boss side), carefully reaming tight bores by hand with a `1.05 to 1.1 mm` drill bit so each barrel slides freely.

Place five pins bottom-up into `zbee213_pogo_calib.stl`, coat the tips lightly with marker ink, press the cap onto the tag in the test tray matching the chamfered corner key, and lift off. Confirm every ink mark lands centered on its pad before printing `zbee213_pogo_tray.stl` and `zbee213_pogo_cap.stl`.

## Stage 3. Securing Pins in the Final Cap

In `zbee213_pogo_cap.stl`, insert five bare `P75-E2` pins bottom-up from the boss side until the conical tips protrude exactly `2.5 mm` beyond the boss face (check with calipers or a `2.5 mm` spacer laid beside the boss, which provides `1.0 mm` of preload when seated and leaves `2.7 mm` of brass tail above the plate). Apply a minimal drop of two-part epoxy around each barrel where it exits the top face, keeping the upper `2.5 mm` soldering tail clean and keeping glue away from the internal spring and cone tip. Let the epoxy cure completely before soldering.

## Stage 4. RP2040-Zero Installation and Wiring

Flash `hanshow_pio_bridge.uf2` (v1.6 with `ENABLE_TAG_RESET=ON`) from `gerard780/hanshow-rp2040-programmer` onto the `RP2040-Zero`. Seat the board into the stepped top pocket (USB-C facing outward, underside SMD components inside the deeper center niche) and secure its edges with hot melt glue or thin double-sided tape. Rapidly solder short `28-30 AWG` wires and the `1 kOhm` resistor to the pin tails in under `0.5 s` per joint using flux so the PETG and epoxy do not soften.

| Cap Pin Label | RP2040-Zero Connection | Notes |
| :--- | :--- | :--- |
| `SWS` | `GP0` via `1 kOhm` resistor, plus direct wire to `GP1` | Solder the `GP1` sense wire on the pogo-pin side of the resistor |
| `RST` | `GP2` | Hardware reset (`NRST`) |
| `TX` | `GP5` | Optional `UART RX` for serial debug logging |
| `GND` | `GND` | Common ground reference |
| `VCC` | `3V3` | Strictly `3.3 V`, never solder to the adjacent `5V` pad |

Verify with a multimeter that no shorts exist between adjacent pins (especially `VCC` and `GND`), then secure the `1 kOhm` resistor and wires onto the cap surface with a dab of hot glue.

## Stage 5. Safe Flashing Procedure

Always remove the `CR2450` battery cradle before placing a tag in the tray. Seat the tag PCB-side up with the antenna end (`Pb` and `+` markings) toward the chamfered corner key (rotating 180 degrees shifts pad alignment by `4.6 mm`), fit the cap matching the chamfer, and wrap two rubber bands around the end grooves. Connect USB-C and run `python3 ../../tools/flash_zbee213.py` for the mandatory dual `512 KiB` factory backup before flashing with `--apply`, preserving factory panel configuration, serial data, and RF calibration above `0x78000`.
