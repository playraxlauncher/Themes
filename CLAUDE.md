# Playrax Themes, for AI assistants

This is the official source of themes for [Playrax](https://github.com/playraxlauncher), a game launcher for Linux. A theme is a
folder with a `theme.json` that says only what it changes.

There are four kinds, and they share nothing but the file's name. Read the document of the kind you are making first:

| `kind` | What it dresses | Document |
|---|---|---|
| `launcher` (or none) | The window | [docs/writing-themes.md](docs/writing-themes.md) |
| `console` | Console mode | [docs/console-themes.md](docs/console-themes.md) |
| `menu` | The menu a controller's home button opens over a game | [docs/menu-themes.md](docs/menu-themes.md) |
| `overlay` | The overlay for a keyboard over a game | [docs/overlay-themes.md](docs/overlay-themes.md) |

Only use keys that are in those documents. `tools/check_themes.py` has the full lists and refuses any other.

## Rules

1. **Settings can always be seen and pressed.** No stylesheet hides, covers or shrinks it, and no layout leaves it out.
2. Text has a contrast of at least 7 against what is behind it, muted text 4.5, faint text 3. The checker measures it.
3. Prefer `theme.json` to code. A `layout.py` is for a launcher theme that changes the shape of the window. It draws and does
   nothing else: no network, no files outside the theme, no other programs.
4. A theme after another program or a console has its whole layout, has a name of its own, and ships none of its logos, sounds or
   fonts.
5. Fonts come with their licence next to them. Pictures are drawn by `tools/draw_art.py` or free to use.
6. Raise `version` with every change.

## Trying it

```bash
ln -s "$PWD/themes/<key>" ~/.config/playrax/themes/      # Playrax reads it again when a file changes
python3 tools/check_themes.py
python3 tools/shoot.py <key>                             # the preview. Open it and look at it
python3 -m pytest -k "<key>"                             # opens its window and presses everything
```

`shoot.py` gives every theme other games, from the list in it. The artwork is fetched into `tools/.art` and never committed. Keep the games
varied, and do not use Luanti in pictures.

Look at the picture before you say a theme is done. A dialog, a menu, a disabled button and a game without a cover are where
most of them go wrong.

`locales/<code>.json` in a theme's folder translates its description (`about.description`) and its own settings
(`about.option.<key>`). `index.json`, `dist/` and `downloads.json` are generated. Never edit them by hand. Every new version also
becomes a release on GitHub.

New themes by other people belong in a repository of their own, which can be listed as a source. Do not open a pull request that
adds one here unless Swight has agreed to it in an issue.

AI may be used, and is named in the commit with a `Co-Authored-By` line. The rest of the rules are in
[CONTRIBUTING.md](CONTRIBUTING.md).
