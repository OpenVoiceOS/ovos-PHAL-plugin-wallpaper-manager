# Wallpapers, rotation and desktops

<!-- agent-hint
covers: set a wallpaper, storage folder, bundled images, next wallpaper, rotation, homescreen, desktop support
source: ovos_PHAL_plugin_wallpaper_manager/__init__.py, ovos_PHAL_plugin_wallpaper_manager/wallpapers/
generated: no
verify: python3 docs/check_examples.py
see: docs/bus-messages.md, docs/providers.md
-->

This page says where the manager keeps images, how it picks the next one, and where the wallpaper shows.

## Set a wallpaper

Send `ovos.wallpaper.manager.set.wallpaper` with a `url` value.
The value is a file path on the device, or a URL that starts with `http`.

The manager then does these steps:

1. It downloads a URL into the storage folder.
2. It sends `homescreen.wallpaper.set` with the file path.
3. It tries to set the desktop wallpaper.
4. It saves the path as `selected_wallpaper`.
5. It replies with `ovos.wallpaper.manager.set.wallpaper.response`.

The manager does not check that a file path exists.

### Downloads

- The file name is the last part of the URL.
- A name that contains no `.jpg`, `.jpeg`, `.png`, `.gif` or `.bmp` becomes `wallpaper-<MD5 of the URL>.jpg`.
- If a file with that name is in the storage folder, the manager uses it and downloads nothing.
  Give each image a different file name.
- The manager does not check the HTTP status or the content type of the download.
- If the request fails, the wallpaper path in the next steps is `null`.

## Storage folder

The storage folder is `$XDG_DATA_HOME/wallpapers`.
When `XDG_DATA_HOME` is not set, it is `~/.local/share/wallpapers`.

At start, the manager copies each bundled image that the folder does not have.
It does not replace a file that is there.

| Bundled image |
|---|
| `background-01.png` |
| `background-02.png` |
| `background-03.png` |
| `background-04.png` |
| `background-05.png` |
| `default.jpg` |

The manager is itself a provider, with the name `ovos-PHAL-plugin-wallpaper-manager`.
Its collection is each `.jpg`, `.jpeg`, `.png` and `.gif` file in the storage folder.
To add your images, copy them into the folder and restart `ovos-PHAL`.
The manager reads the folder at start only, and it does not read subfolders.

## Next wallpaper

Send `ovos.wallpaper.manager.change.wallpaper`.

- The manager takes the collection of the selected provider.
- It sets the item after the current wallpaper. After the last item, it sets the first item.
- If the current wallpaper is not in the collection, it sets the first item.
- If the collection is empty, it sends `<provider name>.get.new.wallpaper`.

The order of a collection is the order that the provider gives.
The order of the storage folder is the order that the file system returns, and it is not sorted.

## Rotation

To start the timer, send `ovos.wallpaper.manager.enable.auto.rotation`.
The optional `rotation_time` value is in seconds.
To stop the timer, send `ovos.wallpaper.manager.disable.auto.rotation`.

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()
bus.emit(Message("ovos.wallpaper.manager.enable.auto.rotation", {"rotation_time": 600}))
bus.close()
```

A running timer keeps its interval.
To change the interval, disable the rotation, then enable it with the new value.

The timer uses the OVOS event scheduler, which `ovos-core` runs.
With `ovos-core --disable-event-scheduler`, this scheduler is off.

The manager starts a saved rotation when it receives `mycroft.ready`.

## Homescreen

The manager sends `homescreen.wallpaper.set` for each wallpaper.
It also sends it when it receives `homescreen.metadata.get`.
[ovos-skill-homescreen](https://github.com/OpenVoiceOS/ovos-skill-homescreen) listens for this message.
It sends `ovos.wallpaper.manager.change.wallpaper` when the user swipes to change the wallpaper.

## Desktop wallpaper

The manager calls `set_wallpaper` of the `wallpaper_changer` module, from the `wallpaper-finder` package.
The library reads `DESKTOP_SESSION` or `XDG_CURRENT_DESKTOP` to find the desktop.
If the call raises an error, the manager ignores it.

`wallpaper-finder` 0.1.2 has a method for these desktops:

| Desktop | Method |
|---|---|
| GNOME, Unity, Cinnamon | Gio settings, or the `gsettings` command |
| MATE | `gsettings` |
| XFCE | `xfconf-query` and `xfdesktop` |
| KDE | A Plasma D-Bus call, which needs `dbus-python` |
| Trinity | `dcop` |
| LXDE | `pcmanfm` |
| Fluxbox, Openbox, JWM, AfterStep | `fbsetbg` |
| IceWM | `icewmbg` |
| Blackbox | `bsetbg` |
| WindowMaker | `wmsetbg` |

The library does not set the wallpaper on Windows or macOS.

---
[Home](index.md) · [Next →](providers.md)
