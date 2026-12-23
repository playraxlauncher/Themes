# Playrax Themes

The official themes for [Playrax](https://github.com/playraxlauncher), and the source its theme store reads.

Open **Settings → Appearance → Browse themes**, press **Install**, press **Use**. Nothing needs a restart, and
**Remove** puts everything back.

There are two kinds, and they have nothing to do with each other. A *launcher* theme dresses the window. A *console*
theme is the whole look of console mode. You choose one of each.

## For the launcher

| | | |
|---|---|---|
| ![Paper](themes/paper/preview.jpg) | ![Fjord](themes/fjord/preview.jpg) | ![Graphite](themes/graphite/preview.jpg) |
| **Paper** – ink, hairlines and a serif | **Fjord** – cold water, a floating library | **Graphite** – compact and colourless |
| ![Afterglow](themes/afterglow/preview.jpg) | ![Phosphor](themes/phosphor/preview.jpg) | ![Blossom](themes/blossom/preview.jpg) |
| **Afterglow** – violet into embers | **Phosphor** – a green screen, nothing round | **Blossom** – spring, and everything round |
| ![Fern](themes/fern/preview.jpg) | | |
| **Fern** – green and brass, library on the right | | |

## For console mode

| | | |
|---|---|---|
| ![Arcade](themes/arcade/preview.jpg) | ![Cinema](themes/cinema/preview.jpg) | ![Terminal](themes/terminal/preview.jpg) |
| **Arcade** – a neon horizon | **Cinema** – black bars and stills | **Terminal** – covers in the tube's one colour |
| ![Cartridge](themes/cartridge/preview.jpg) | ![Aurora](themes/aurora/preview.jpg) | |
| **Cartridge** – four shades, 48 pixels | **Aurora** – northern lights, names under covers | |

In console mode, **T** on a keyboard or **X** on a controller tries the next one.

## Make one

A theme is a folder with a `theme.json` in it, and says only what it changes:

```json
{"key": "forest", "name": "Forest", "extends": "obsidian", "colors": {"accent": "#5fa777"}, "metrics": {"radius": 3}}
```

Put it in `~/.config/playrax/themes/forest/` and it is in **Settings → Appearance**.

* [docs/writing-themes.md](docs/writing-themes.md) – themes for the launcher
* [docs/console-themes.md](docs/console-themes.md) – themes for console mode
* [docs/publishing.md](docs/publishing.md) – getting yours in here, or hosting a source of your own

## What is where

```
themes/<key>/        one theme: theme.json, preview.jpg, and what it ships in assets/
index.json           the source Playrax reads      (generated)
dist/<key>-<v>.zip   what Playrax downloads        (generated)
tools/               build_index.py, check_themes.py, shoot.py for the previews, draw_art.py for the pictures
```

## Licence

GPL-3.0-or-later. Every picture is drawn by `tools/draw_art.py`. The fonts are Noto and JetBrains Mono, cut down to the
letters Playrax needs, under the SIL Open Font License that is next to each of them. The game art in the previews
belongs to the games' publishers.
