# ovos-PHAL-plugin-wallpaper-manager

This repository is an OVOS PHAL plugin that manages wallpaper providers and sets wallpapers.
The user documentation starts at `README.md` and `docs/index.md`.

## Map

| Path | Content |
|---|---|
| `ovos_PHAL_plugin_wallpaper_manager/__init__.py` | The whole plugin, class `WallpaperManager` |
| `ovos_PHAL_plugin_wallpaper_manager/wallpapers/` | The bundled images |
| `ovos_PHAL_plugin_wallpaper_manager/version.py` | The version, written by the release workflows |
| `pyproject.toml` | Metadata, dependencies and the `opm.phal` entry point |
| `docs/` | User pages and `check_examples.py` |
| `background-05-ATTRIBUTION` | Credit and license of `background-05.png` |

## Commands

The repository has no tests and no test workflow.

| Command | Where it comes from |
|---|---|
| `ruff check . --exclude _gh_automations` | `.github/workflows/lint.yml`, through the shared lint workflow |
| `uv build` | `.github/workflows/opm-check.yml`, which also checks that OPM finds the plugin |
| `python3 docs/check_examples.py` | Compares the documentation tables with the source. No workflow runs it |

## Rules

- Do not edit `version.py` or `CHANGELOG.md`. `release_workflow.yml` and `publish_stable.yml` write them.
- Open pull requests against `dev`. A merge to `dev` publishes an alpha release.
  The shared `publish-alpha.yml` makes no alpha for a pull request that changes only documentation
  pages, or for one from `allcontributors[bot]` or `pre-commit-ci[bot]`.
- The entry point name is the key under `PHAL` in `mycroft.conf`. A new name breaks user configurations.
- Skills depend on the bus topics. Keep the topic names.
- When you change a topic, a reply key, a config default or a bundled image, update the page that
  lists it. Then run `python3 docs/check_examples.py`.
- Keep the credit and license of `background-05.png`.
