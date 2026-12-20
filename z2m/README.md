# Zigbee2MQTT External Converter (`ZBee213`)

`zbee213.mjs` adds full ZBee213 support to Zigbee2MQTT 2.x, covering `0xFC00` panel layouts, 32 native 32x32 icons, inline `[icon]` prefixes, 0/90/180/270 rotation, `dashboard`, LZ4/XOR `custom_image` upload, native yellow accent on `Polaris230-BWRY`, `notify_led`, `battery`, `identify`, `action: toggle` on NFC tap, and OTA.

## Install

1. Copy `zbee213.mjs` into Zigbee2MQTT's `external_converters` directory (for example `data/external_converters/zbee213.mjs`).
2. Add external JS and optional OTA index entries to `configuration.yaml`:
   ```yaml
   advanced:
     enable_external_js: true

   ota:
     zigbee_ota_override_index_location: https://github.com/steanlab/ZBee213/releases/latest/download/ota_index.json
   ```
3. Restart Zigbee2MQTT, pair the tag (or wake with an NFC tap and click Reconfigure).

## Examples (`zigbee2mqtt/<friendly_name>/set`)

Dashboard with 4 tiles and inline icons (use `"accent": "yellow"` for native yellow on Polaris Pro 230SN `0x8217` or `"red"` on BWR):

```json
{"layout": "dashboard", "rotation": "0", "line1": "[thermometer] Living|23.5°C", "line2": "[humidity] RH|48%", "line3": "[air] CO2|580ppm", "line4": "[energy] Grid|1.4kW", "accent": "red"}
```

Sensor hero:

```json
{"layout": "sensor", "icon": "thermometer", "line1": "23.4°C", "line2": "Bedroom", "line3": "[humidity] 48%", "line4": "14:20"}
```

Custom image (`250x122` BWR by default, `212x104` for Stellar-MFN@ via `tools/img_to_zbee213.py --panel mfn`, or `250x122` 4-color BWRY for Polaris Pro 230SN via `tools/img_to_zbee213.py --panel polaris`):

```json
{"custom_image": {"data": "<base64>", "compressed": true, "format": 2}}
```