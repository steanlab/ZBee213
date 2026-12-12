# Zigbee2MQTT External Converter (`ZBee213`)

`zbee213.mjs` adds full ZBee213 support to Zigbee2MQTT 2.x (`0xFC00` panel layouts, 32 native `32x32` icons, inline `[icon]` prefixes, `0/90/180/270` rotation, `dashboard`, LZ4/XOR `custom_image` upload, `notify_led`, `battery`, `identify`, `action: toggle` on NFC tap, and OTA).

## Install

1. Copy `zbee213.mjs` into Zigbee2MQTT's `external_converters` directory (e.g. `data/external_converters/zbee213.mjs`).
2. In `configuration.yaml`:
   ```yaml
   advanced:
     enable_external_js: true
   ```
   *(Optional OTA index)*:
   ```yaml
   ota:
     zigbee_ota_override_index_location: https://github.com/<your-user>/213stellar-src/releases/latest/download/ota_index.json
   ```
3. Restart Zigbee2MQTT, pair the tag (or wake with NFC tap and click **Reconfigure**).

## Examples (`zigbee2mqtt/<friendly_name>/set`)

Dashboard (4 tiles with inline icons):
```json
{"layout": "dashboard", "rotation": "0", "line1": "[thermometer] Living|23.5°C", "line2": "[humidity] RH|48%", "line3": "[air] CO2|580ppm", "line4": "[energy] Grid|1.4kW", "accent": "red"}
```

Sensor hero:
```json
{"layout": "sensor", "icon": "thermometer", "line1": "23.4°C", "line2": "Bedroom", "line3": "[humidity] 48%", "line4": "14:20"}
```

Custom 250x122 image (generated with `tools/img_to_zbee213.py` or `tools/make_cover_213.py`):
```json
{"custom_image": {"data": "<base64>", "compressed": true, "format": 2}}
```
