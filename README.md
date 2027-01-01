# Playrax Themes

The official themes for [Playrax](https://github.com/playraxlauncher/Playrax), a game launcher for Linux.

Install them in Playrax under **Settings → Appearance → Browse themes**, or [browse them on the
website](https://playraxlauncher.github.io/themes.html). Changing a theme doesn't need a restart.

There are four kinds, and you choose one of each:

- **Launcher** themes change the window
- **Console** themes change console mode
- **Menu** themes change the menu that opens over a game with a controller's home button
- **Overlay** themes change the overlay that opens over a game with Shift+Tab

## Themes by other people

Anyone can publish themes from their own repository. Sources that follow [the rules](CONTRIBUTING.md) can be listed here, and then show
up in Playrax and on the website. They are marked **Unofficial**, and Playrax shows a warning before it installs anything from them.

- [How to publish a source](docs/publishing.md)
- [Ask for your source to be listed](https://github.com/playraxlauncher/Themes/issues/new?template=add-a-source.yml)

The themes in this repository are maintained by Swight, who decides what is added. New themes normally belong in a repository of their
own. [CONTRIBUTING.md](CONTRIBUTING.md) explains why.

## For the launcher

| | | |
|---|---|---|
| ![Paper](themes/paper/preview.jpg) | ![Fjord](themes/fjord/preview.jpg) | ![Graphite](themes/graphite/preview.jpg) |
| **Paper** – ink, hairlines and a serif | **Fjord** – cold water, a floating library | **Graphite** – compact and colourless |
| ![Afterglow](themes/afterglow/preview.jpg) | ![Phosphor](themes/phosphor/preview.jpg) | ![Blossom](themes/blossom/preview.jpg) |
| **Afterglow** – violet into embers | **Phosphor** – a green screen, nothing round | **Blossom** – spring, and everything round |
| ![Fern](themes/fern/preview.jpg) | | |
| **Fern** – green and brass, library on the right | | |

### Like something you know

These change the whole window and not only its colours: where the library is, what a cover does, where Play is. Each brings
a `layout.py` for that, and Playrax tells you so before it installs one.

| | | |
|---|---|---|
| ![Bazaar](themes/bazaar/preview.jpg) | ![Frostgate](themes/frostgate/preview.jpg) | ![Monolith](themes/monolith/preview.jpg) |
| **Bazaar**, after itch.io | **Frostgate**, after Battle.net | **Monolith**, after the Epic Games Store |
| ![Nebula](themes/nebula/preview.jpg) | ![Otter](themes/otter/preview.jpg) | ![Valhalla](themes/valhalla/preview.jpg) |
| **Nebula**, after GOG Galaxy | **Otter**, after Lutris | **Valhalla**, after Heroic |
| ![Vapour](themes/vapour/preview.jpg) |  |  |
| **Vapour**, after Steam |  |  |

## For console mode

| | | |
|---|---|---|
| ![Arcade](themes/arcade/preview.jpg) | ![Cinema](themes/cinema/preview.jpg) | ![Terminal](themes/terminal/preview.jpg) |
| **Arcade** – a neon horizon | **Cinema** – black bars and stills | **Terminal** – covers in the tube's one colour |
| ![Cartridge](themes/cartridge/preview.jpg) | ![Aurora](themes/aurora/preview.jpg) | |
| **Cartridge** – four shades, 48 pixels | **Aurora** – northern lights, names under covers | |

### Like a console you know

Each has a screen of its own, with the console's way of getting about, square or wide pictures made for it, and what moves
in the background.

| | | |
|---|---|---|
| ![Big Screen](themes/bigscreen/preview.jpg) | ![Blades](themes/blades/preview.jpg) | ![Channels](themes/channels/preview.jpg) |
| **Big Screen**, after Steam's Big Picture | **Blades**, after the Xbox 360 | **Channels**, after the Wii |
| ![Crossbar](themes/crossbar/preview.jpg) | ![Dock](themes/dock/preview.jpg) | ![Jade](themes/jade/preview.jpg) |
| **Crossbar**, after the PS3 | **Dock**, after the Switch | **Jade**, after the Xbox Series X |
| ![Lumen](themes/lumen/preview.jpg) | ![Undertow](themes/undertow/preview.jpg) |  |
| **Lumen**, after the PS5 | **Undertow**, after the PS4 |  |

They are drawn from scratch, after the look of the thing they are named with. None of them is made or approved by those
companies, and none has their logos, sounds or fonts in it.

In console mode, **T** on a keyboard tries the next one, and the store for them is in its menu (**M**, or the menu button on a controller). Both keys can be changed in Settings → Controls.
In the window, **Ctrl+T** opens a list of the installed ones.

## For the home menu

The menu over a running game. Playrax brings five of these itself: Runway, Sidecar, Mosaic, Axis and Porcelain.

| | | |
|---|---|---|
| ![Harbourlight](themes/harbourlight/preview.jpg) | ![Sidestep](themes/sidestep/preview.jpg) | ![Beacon](themes/beacon/preview.jpg) |
| **Harbourlight**, after the PS5 | **Sidestep**, after the Steam Deck | **Beacon**, after the Xbox Series X |
| ![Longwave](themes/longwave/preview.jpg) | ![Pocket](themes/pocket/preview.jpg) | ![Nightmarket](themes/nightmarket/preview.jpg) |
| **Longwave**, after the PS3 | **Pocket**, after the Switch | **Nightmarket** – neon on ink |
| ![Teletype](themes/teletype/preview.jpg) | ![Sundial](themes/sundial/preview.jpg) | |
| **Teletype** – green letters of one width | **Sundial** – warm paper, for a bright room | |

## For the keyboard's overlay

Playrax brings five itself, each laid out differently: Workbench, Ribbon, Drawer, Dashboard and Station. None are in this
repository yet; [docs/overlay-themes.md](docs/overlay-themes.md) says how to write one.

## Making a theme

A theme is a folder with a `theme.json`. It only contains what it changes:

```json
{"key": "forest", "name": "Forest", "extends": "obsidian", "colors": {"accent": "#5fa777"}, "metrics": {"radius": 3}}
```

Put it in `~/.config/playrax/themes/forest/` and it shows up in **Settings → Appearance**.

- [Launcher themes](docs/writing-themes.md)
- [Console themes](docs/console-themes.md)
- [Menu themes](docs/menu-themes.md)
- [Overlay themes](docs/overlay-themes.md)
- [CLAUDE.md](CLAUDE.md), notes for AI tools

Every theme has to keep the Settings button visible and working, so people can switch it off again. If a theme has locked you out, press
Ctrl+, or start `playrax --default-look`.

## Repository layout

```
themes/<key>/        one folder per theme
tests/, tools/       tests, checks, the preview tool and the release script
sources.json         listed sources by other people
index.json           what Playrax reads                 (generated)
dist/                archives                           (generated)
downloads.json       download counts                    (generated)
```

After every push, a workflow rebuilds the generated files and publishes [a
release](https://github.com/playraxlauncher/Themes/releases) for each new version. Download counts are updated once a day from those
releases.

## Made with AI

Playrax and the themes are made with the help of AI: Claude (Anthropic) today, and Grok (xAI) and DeepSeek before it. They write code,
texts and tests. Swight decides what gets made and tests it. Since 22 December 2026, commits that AI worked on have a `Co-Authored-By`
line. Many older ones had AI help too, without the line.

## Licence

GPL-3.0-or-later. The pictures are drawn by `tools/draw_art.py`. The fonts are Noto and JetBrains Mono under the SIL Open Font License.
Game art in the previews belongs to the games' publishers.
