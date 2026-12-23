# Bus messages

<!-- agent-hint
covers: each message that the manager receives and sends, with data and replies
source: ovos_PHAL_plugin_wallpaper_manager/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/providers.md, docs/wallpapers.md
-->

This page lists the messages of the manager.
A reply has the name of the request plus `.response`.
In a topic, `{provider}` is the name of a provider.

## Messages the manager receives

| Topic | Data it reads | Reply data | Effect |
|---|---|---|---|
| `ovos.wallpaper.manager.register.provider` | `provider_name`, `provider_display_name` | none | Adds the provider and requests its collection |
| `ovos.wallpaper.manager.get.registered.providers` | none | `registered_providers` | Lists the providers |
| `ovos.wallpaper.manager.set.active.provider` | `provider_name`, `provider_image` | none | Saves the selected provider. `provider_image` has no effect |
| `ovos.wallpaper.manager.get.active.provider` | none | `active_provider` | Gives the selected provider |
| `ovos.wallpaper.manager.collect.collection.response` | `provider_name`, `wallpaper_collection` | none | Stores the collection of a registered provider |
| `ovos.wallpaper.manager.get.collection` | none | `wallpaper_collection` | Gives the collection of the selected provider |
| `ovos.wallpaper.manager.get.collection.from.provider` | `provider_name` | `provider_name`, `wallpaper_collection` | Gives one collection. An unknown name gets no reply |
| `ovos.wallpaper.manager.update.collection` | `provider_name` | none | Requests the collection from the provider |
| `ovos.wallpaper.manager.set.wallpaper` | `url` | `wallpaper` | Sets a wallpaper. Without `url`, it only logs an error |
| `ovos.wallpaper.manager.get.wallpaper` | none | `url` | Gives the current wallpaper |
| `ovos.wallpaper.manager.change.wallpaper` | none | none | Sets the next wallpaper, with a `set.wallpaper.response` |
| `ovos.wallpaper.manager.enable.auto.rotation` | `rotation_time` (optional) | none | Starts the rotation |
| `ovos.wallpaper.manager.disable.auto.rotation` | none | none | Stops the rotation |
| `ovos.wallpaper.manager.get.auto.rotation` | none | `auto_rotation`, `rotation_time` | Gives the rotation settings |
| `homescreen.metadata.get` | none | none | Sends the current wallpaper to the homescreen |
| `mycroft.ready` | none | none | Starts a saved rotation |

Each entry in `registered_providers` has `provider_name`, `provider_display_name`,
`wallpaper_collection`, `default_wallpaper` and `previous_wallpaper`.

## Messages the manager sends

| Topic | Data | When |
|---|---|---|
| `ovos.wallpaper.manager.loaded` | none | The plugin starts |
| `ovos.phal.wallpaper.manager.provider.registered` | none | A provider name registers for the first time |
| `{provider}.get.wallpaper.collection` | none | A provider registers, or `update.collection` arrives |
| `{provider}.get.new.wallpaper` | none | A change finds an empty collection |
| `homescreen.wallpaper.set` | `url` | A wallpaper is set, or `homescreen.metadata.get` arrives |
| `ovos.wallpaper.manager.auto.rotation.enabled` | none | The rotation starts |
| `ovos.wallpaper.manager.auto.rotation.disabled` | none | The rotation stops |

The timer and the settings also send messages of the OVOS event scheduler and `configuration.patch`.

---
[← Prev](providers.md) · [Home](index.md)
