# Write a wallpaper provider

<!-- agent-hint
covers: register a provider, send a collection, supply one wallpaper on request, select a provider
source: ovos_PHAL_plugin_wallpaper_manager/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/bus-messages.md, docs/wallpapers.md
-->

A provider is a skill or a service that supplies wallpapers to the manager.
This page shows the two kinds of provider.

## Provider with a collection

```python
import os

from ovos_bus_client.message import Message
from ovos_workshop.skills import OVOSSkill


class FolderWallpapers(OVOSSkill):
    def initialize(self):
        self.add_event("ovos.wallpaper.manager.loaded", self.register_provider)
        self.add_event(f"{self.skill_id}.get.wallpaper.collection", self.send_collection)
        self.register_provider()

    def register_provider(self, message=None):
        self.bus.emit(Message("ovos.wallpaper.manager.register.provider",
                              {"provider_name": self.skill_id,
                               "provider_display_name": "Folder Wallpapers"}))

    def send_collection(self, message):
        folder = os.path.expanduser("~/Pictures")
        files = [os.path.join(folder, name) for name in os.listdir(folder)
                 if name.lower().endswith((".jpg", ".png"))]
        self.bus.emit(Message("ovos.wallpaper.manager.collect.collection.response",
                              {"provider_name": self.skill_id,
                               "wallpaper_collection": files}))
```

The steps are:

1. The skill registers when it starts, and again when it receives `ovos.wallpaper.manager.loaded`.
   The second case covers a manager that starts after the skill.
2. The manager sends `<provider name>.get.wallpaper.collection`.
3. The skill sends its collection in `ovos.wallpaper.manager.collect.collection.response`.

To ask the manager to request the collection again, send `ovos.wallpaper.manager.update.collection`
with `provider_name`.

Give file paths in a collection, not URLs.
The manager saves the local path of a downloaded file.
That path is not in a list of URLs, so each change goes back to the first item.

## Provider without a collection

This provider supplies one wallpaper each time the manager asks for one.

```python
from ovos_bus_client.message import Message
from ovos_workshop.skills import OVOSSkill


class OnlineWallpapers(OVOSSkill):
    def initialize(self):
        self.add_event("ovos.wallpaper.manager.loaded", self.register_provider)
        self.add_event(f"{self.skill_id}.get.new.wallpaper", self.send_wallpaper)
        self.counter = 0
        self.register_provider()

    def register_provider(self, message=None):
        self.bus.emit(Message("ovos.wallpaper.manager.register.provider",
                              {"provider_name": self.skill_id,
                               "provider_display_name": "Online Wallpapers"}))

    def send_wallpaper(self, message):
        self.counter += 1
        url = f"https://example.com/wallpaper-{self.counter}.jpg"
        self.bus.emit(message.forward("ovos.wallpaper.manager.set.wallpaper",
                                      {"url": url}))
```

The manager sends `<provider name>.get.new.wallpaper` when it gets
`ovos.wallpaper.manager.change.wallpaper` and the collection of the selected provider is empty.
A URL needs a file name that the storage folder does not have. See [Downloads](wallpapers.md#downloads).

## Select the provider

The manager uses one provider at a time. Send the two messages in this order:

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()
bus.emit(Message("ovos.wallpaper.manager.set.active.provider",
                 {"provider_name": "my-wallpaper-skill.me"}))
bus.emit(Message("ovos.wallpaper.manager.change.wallpaper"))
bus.close()
```

`set.active.provider` saves the provider and clears the saved wallpaper.
`get.wallpaper` then gives `default.jpg`.
`set.active.provider` does not change the wallpaper on the screen.
`change.wallpaper` then sets the first wallpaper of the provider, or asks the provider for one.

The built-in provider, `ovos-PHAL-plugin-wallpaper-manager`, is different.
Its collection contains `default.jpg`, so the manager sets the item after `default.jpg`.
See [Next wallpaper](wallpapers.md#next-wallpaper).

Send the name of a registered provider only.
An unknown name stays saved, and the handler then stops with an error.

## Rules

- Give both `provider_name` and `provider_display_name`.
  If one is missing, the manager logs an error, but it still adds the entry.
- The manager keeps providers and collections in memory. Register again after the manager restarts.
- The manager ignores an empty collection. The old collection stays.
- A second registration with the same name keeps the first display name.

[ovos-skill-wallpapers](https://github.com/OpenVoiceOS/ovos-skill-wallpapers) is a skill that registers as a provider.

---
[← Prev](wallpapers.md) · [Home](index.md) · [Next →](bus-messages.md)
