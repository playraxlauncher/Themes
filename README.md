# Playrax Themes

The official themes for [Playrax](https://github.com/playraxlauncher), and the source its theme store reads. It also keeps
the list of other people's theme sources that Playrax offers. Those are marked **Unofficial**, and Playrax warns before it
installs anything from them.

Open **Settings → Appearance → Browse themes**, press **Install**, press **Use**. Nothing needs a restart, and
**Remove** puts everything back.

There are four kinds, and they have nothing to do with each other. A *launcher* theme dresses the window. A *console*
theme is the whole look of console mode. A *menu* theme is the look of the menu a controller's home button brings up over a
game, and an *overlay* theme that of what the keyboard brings up there (Shift+Tab). You choose one of each.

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

## Make one

A theme is a folder with a `theme.json` in it, and says only what it changes:

```json
{"key": "forest", "name": "Forest", "extends": "obsidian", "colors": {"accent": "#5fa777"}, "metrics": {"radius": 3}}
```

Put it in `~/.config/playrax/themes/forest/` and it is in **Settings → Appearance**.

* [docs/writing-themes.md](docs/writing-themes.md) – themes for the launcher
* [docs/console-themes.md](docs/console-themes.md) – themes for console mode
* [docs/menu-themes.md](docs/menu-themes.md) – themes for the menu over a game
* [docs/overlay-themes.md](docs/overlay-themes.md) – themes for the keyboard's overlay
* [docs/publishing.md](docs/publishing.md) – hosting a source of your own
* [CLAUDE.md](CLAUDE.md) – the same in short, for an AI that helps you
* [CONTRIBUTING.md](CONTRIBUTING.md) – getting a theme in here, or having your source listed

One rule comes before all the others: **Settings can always be seen and pressed**, whatever a theme does, so that anybody
can switch it off again. If a theme has locked you out, press Ctrl+, (unless you moved it to another key) or start `playrax --default-look`.

## What is where

```
themes/<key>/        one theme: theme.json, preview.jpg, and what it ships in assets/
index.json           the source Playrax reads      (generated)
dist/<key>-<v>.zip   what Playrax downloads        (generated)
sources.json         other people's sources, which Playrax offers as unofficial
tools/               build_index.py, check_themes.py, check_source.py, shoot.py for the previews, draw_art.py for the pictures
tests/               test_themes.py, and drive.py, which opens a theme's window and presses everything in it
```

## Made with AI

Playrax and the themes here are made with the help of AI. Today that is Claude, by Anthropic, through Claude Code. Before it, Grok (xAI) and
DeepSeek were used. They write code, texts and tests; Swight decides what is made and tries it out.

Since 22 December 2026 every commit an AI had a part in says so with a `Co-Authored-By` line. Older ones do not say it, and
AI was used for many of them as well.

## Licence

GPL-3.0-or-later. Every picture is drawn by `tools/draw_art.py`. The fonts are Noto and JetBrains Mono, cut down to the
letters Playrax needs, under the SIL Open Font License that is next to each of them. The game art in the previews
belongs to the games' publishers.
