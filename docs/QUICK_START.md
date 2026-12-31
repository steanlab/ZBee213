# ZBee213 Quick Start Guide

**Hanshow Stellar 2.13" (Pro-213R-N, M3N@, MN@, MFN@) and Polaris Pro 230SQ-N 2.30"** · Zigbee 3.0 E-Paper Display

**Requires:** **Zigbee2MQTT** (recommended for all features including `custom_image`) or **Home Assistant ZHA** (text, layouts, icons, LED alerts, and NFC tap via custom quirk).

---

### 1. Add Support to Zigbee2MQTT or ZHA (First-Time Setup)

Skip the Zigbee2MQTT steps below if your installation already includes built-in `ZBee213` support via `zigbee-herdsman-converters 26.145.0+`, and remove any old `zbee213.mjs` from `external_converters/` unless you run Zigbee2MQTT `2.14.x` or older or want the `custom_image` field exposed directly in the UI.

**Zigbee2MQTT setup:**
1. Download `z2m/zbee213.mjs` from **`https://github.com/steanlab/ZBee213`**.
2. Place it in your Zigbee2MQTT `data/external_converters/` folder, and on Zigbee2MQTT `2.11.0+` make sure `advanced: enable_external_js: true` is set in `configuration.yaml`.
3. **Restart Zigbee2MQTT** before pairing, otherwise the tag will appear as unsupported.

**Home Assistant ZHA setup:**
Copy `zha/quirk_zbee213.py` into your `custom_zha_quirks` directory, point `zha: custom_quirks_path` to it in `configuration.yaml`, and restart Home Assistant before pairing.

---

### 2. Pair the Tag

1. Enable **Permit join** in Zigbee2MQTT (or **Add device** in ZHA).
2. Insert fresh `3.0 V` coin cells (`CR2450` on Pro-213R-N, M3N@, and Polaris 230SQ-N, or `CR2430` on Stellar-MFN@-E31A). A factory-new tag flashes **yellow** twice, displays **`ZBee213 / Waiting... / ID xxxx`** (`8213` JD79656, `8214` SSD1680, `8215` UC, `8216` MFN, `8217` Polaris 230SQ-N), and starts Zigbee pairing automatically.
3. If the startup pairing window expired before you enabled Permit join, **tap an NFC-enabled smartphone** against the tag. It will flash **yellow** twice and immediately restart Zigbee pairing (`sensorDevice_bdbNetworkSteerStart()`).
4. Wait **20-30 seconds** for pairing and interview to finish (a `60 s` fast-poll window stays active right after joining).

---

### 3. Everyday Use

**Display Refresh:** A full screen update takes ~15 to 25 seconds on BWR and BWRY panels and is faster on the 212x104 B/W Stellar-MFN@. Never remove batteries during an update. Firmware enforces a 30-second cooldown between refreshes and skips identical payloads using a content hash.

**NFC Wake and Actions:** When paired and online, tapping an NFC phone flashes **green** twice, sends a `toggle` command (`action: toggle` in Zigbee2MQTT or `zha_event` in ZHA), and keeps the tag awake for **30 seconds** so queued updates or `custom_image` frames upload right away. When factory-new, an NFC tap flashes **yellow** twice and restarts Zigbee network search immediately. When paired but disconnected from the coordinator, an NFC tap flashes **green** twice and triggers an immediate rejoin (`app_rejoinNow()`).

**Instant LED Alerts:** Use `notify_led` (`red`, `green`, `blue`, `yellow`) for a 5-second blink without spending energy on a screen refresh.

**Layouts and Accents:** `layout` supports `classic`, `sensor`, `alert`, `qr`, `chart`, `dashboard` (up to 4 `Label|Value` tiles), and `custom` (both full-screen LZ4 bitmaps and compact `ZBS1` 1–4 sensor 24h sparkline scenes via `custom_image`, e.g. `ha/zbee213_sparklines.yaml`). It also supports 32 inline icons such as `[thermometer] 23.5°C`, native yellow accent on `Polaris230-BWRY` (`0x8217`), and `0 / 90 / 180 / 270` degree rotation.

**OTA Updates:** Wireless firmware updates matching your `IMAGE_TYPE` are available directly through Zigbee2MQTT OTA.

---

### 4. Unpairing and Factory Reset (Moving to Another Network)

**Preferred method when the old coordinator is still running:**
1. In Zigbee2MQTT or ZHA, click **Remove** on the device (**do NOT use Force remove**).
2. Immediately **tap the tag with an NFC-enabled phone** to wake it so it receives the Zigbee `Leave` command and resets to pairing mode.

**Factory reset without the old coordinator (for example after `Force remove` or moving networks):**
Tap an NFC-enabled phone against the tag **5 times within 20 seconds** (available on `ZBee213 v0.6.0+`). Taps 1-2 flash **green** (normal wake or rejoin), taps 3-4 flash **yellow** (factory-reset warning), and tap 5 flashes **red**, erases Zigbee and saved display NV (`tl_bdbReset2FN()` and `nv_resetModule(NV_MODULE_APP)`), and reboots straight into **`ZBee213 / Waiting...`** in pairing mode.

**Pre-shipment verification check:** One quick NFC tap confirms state immediately. A double **yellow** flash means the tag is factory-new, while a double **green** flash means it is still bound to a Zigbee network.

---

### 5. Troubleshooting: Hardware Reboot (`RST / NRST + GND`)

Power-cycling or hardware reset does **not** unpair an already joined tag. If an unsealed tag freezes or needs a cold restart, remove and reinsert the coin cells or briefly touch **`RST`** (or **`NRST`**) to **`GND`** with tweezers, then release. The tag reboots, flashes **yellow** twice when factory-new (or **green** twice when paired), and resumes Zigbee pairing or normal operation.

---

### Battery and Care Notes

Power the tag only from fresh **non-rechargeable** `3.0 V` lithium coin cells (`CR2450` on Pro-213R-N, M3N@, and Polaris 230SQ-N, or `CR2430` on Stellar-MFN@-E31A) and never recharge primary batteries. To maximize battery life, avoid refreshing the e-paper more often than every **5-15 minutes** and use `notify_led` for frequent alerts. Below `2.55 V`, screen refreshes are safely skipped (`low_battery_skip`) until voltage recovers to `2.65 V`.

**Docs, Converters and Home Assistant Blueprints:**
`https://github.com/steanlab/ZBee213`
