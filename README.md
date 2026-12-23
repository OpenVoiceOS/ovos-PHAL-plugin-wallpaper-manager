# OVOS PHAL Plugin Wallpaper Manager

<!-- agent-hint
covers: what the plugin does, install, PHAL config keys, one bus example
source: ovos_PHAL_plugin_wallpaper_manager/__init__.py, pyproject.toml, background-05-ATTRIBUTION
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin manages the wallpaper of a device.
It keeps a list of wallpaper providers, and it sets a wallpaper from a file path or a URL.
It can change the wallpaper on a timer.
It sends each wallpaper to the homescreen over the messagebus, and it tries to set the desktop wallpaper too.

## Install

```bash
uv pip install ovos-PHAL-plugin-wallpaper-manager
```

Run this command in the environment that runs `ovos-PHAL`, then restart `ovos-PHAL`.
The PHAL service loads the plugin.

The stable release does not accept `ovos-plugin-manager` 3 or `ovos-bus-client` 2.
For an environment with one of these versions, use
`uv pip install --prerelease=allow ovos-PHAL-plugin-wallpaper-manager`.

## Configuration

The plugin needs no configuration.
To change a setting, add it to `mycroft.conf`:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-wallpaper-manager": {
      "wallpaper_rotation": true,
      "wallpaper_rotation_time": 600
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `enabled` | `true` | With `false`, the PHAL service does not load the plugin. |
| `selected_provider` | `"ovos-PHAL-plugin-wallpaper-manager"` | The provider that supplies the next wallpaper. |
| `selected_wallpaper` | `"<storage folder>/default.jpg"` | The current wallpaper. |
| `wallpaper_rotation` | `false` | With `true`, the manager starts the timer when it receives `mycroft.ready`. |
| `wallpaper_rotation_time` | `30` | The seconds between two wallpapers. |

The manager writes the last four keys to the user `mycroft.conf` when it sets them.
The [storage folder](docs/wallpapers.md#storage-folder) is `~/.local/share/wallpapers` by default.

## Example

This script sets a wallpaper on a running system. Change the path to an image on the device.

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()

reply = bus.wait_for_response(
    Message("ovos.wallpaper.manager.set.wallpaper",
            {"url": "/home/ovos/Pictures/beach.jpg"}))
print(reply.data["wallpaper"] if reply else "no reply")
bus.close()
```

## Documentation

| Page | What you get there |
|---|---|
| [Wallpapers, rotation and desktops](docs/wallpapers.md) | Where the images are, how the next one is picked, and which desktops work |
| [Write a wallpaper provider](docs/providers.md) | A skill that supplies its own wallpapers |
| [Bus messages](docs/bus-messages.md) | Each message that the manager receives and sends |
| [PHAL in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | The service that loads this plugin |

## Related projects

- [OpenVoiceOS/wallpaper_changer](https://github.com/OpenVoiceOS/wallpaper_changer): the library that sets the desktop wallpaper.
- [OpenVoiceOS/ovos-skill-homescreen](https://github.com/OpenVoiceOS/ovos-skill-homescreen): the homescreen skill that receives the wallpaper.
- [OpenVoiceOS/ovos-skill-wallpapers](https://github.com/OpenVoiceOS/ovos-skill-wallpapers): a skill that is a wallpaper provider.

## Credits

The package author is Aiix.

The bundled image `background-05.png` is a derivative work of "Window to the past" by ESA/CaSSIS,
under CC BY-SA 3.0 IGO. See [background-05-ATTRIBUTION](background-05-ATTRIBUTION).

## License

The code is under the Apache License 2.0. See [LICENSE](LICENSE).
