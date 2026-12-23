# ZHA Custom Quirk (`ZBee213`)

Copy `quirk_zbee213.py` into Home Assistant's configured ZHA custom quirks directory, restart Home Assistant, and pair or reconfigure the ZBee213 device.

It exposes `Layout` (`Classic`, `Sensor`, `Alert`, `QR`, `Chart`, `Custom`, `Dashboard`), `Icon ID` (`0..32`), `Accent` (`Normal`, `Yellow` for native yellow on Polaris `0x8217`, `Red`), `Notify LED`, `Invert`, `Rotation` (0..270 deg), and diagnostic sensors (`Panel status`, `Panel timeouts`, `Panel temp raw` where `temp_c = signed_i16 / 256.0` and `0` on `ZBee213-UC`, `Refresh seq`). Text lines (`0x0000..0x0003`) are written via `zha.set_zigbee_cluster_attribute` on cluster `0xFC00`. NFC taps arrive as standard `zha_event` (`command: toggle`) on outgoing cluster `0x0006`, while 1 tap on a factory-new tag restarts pairing (double yellow flash) and 5 taps within 20 s reset a paired tag.
