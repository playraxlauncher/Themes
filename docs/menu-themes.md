# Writing a theme for the home menu

The home button of a controller brings up a menu over the game that is running. It has themes of its own, with
`"kind": "menu"`. They have nothing to do with console mode's, or with the [keyboard overlay's](overlay-themes.md). They live in the same folder, `~/.config/playrax/themes`.
There is no code in one, and there cannot be. The last entry but one under Power in the menu goes to the next theme, whatever a
theme says, so nobody is stuck with one.

```json
{
  "key": "hearth",
  "kind": "menu",
  "name": "Hearth",
  "extends": "sidecar",
  "colors": {"background": "#1c100b", "accent": "#ff8a4c"},
  "panel": {"radius": 10},
  "focus": {"style": "glow"}
}
```

`extends` is one of Playrax's own: `runway`, `sidecar`, `mosaic`, `axis` or `porcelain`. Lengths are in the pixels of a
screen 1080 high and grow with the screen. Shares go from 0 to 1.

## layout

| | |
|---|---|
| `side` | A column of signs at the left edge, and the panel of the chosen one beside it |
| `bar` | A row of signs along the foot, and the panel over the chosen one |
| `board` | A wall of cards with what is most worth knowing on each. One that is pressed opens |
| `cross` | A row of signs over the whole game, and what belongs to the chosen one in a column under it |

The panels are the same in all four, with whatever extensions add.

## colors

`background` of the panels, `text`, `text_muted`, `text_faint`, `accent`, `accent2` where a ring goes from one colour into
another, `card` for what lies on a panel, `shade` for what darkens the game, `playing` and `online` for friends, `danger`.

## The rest

| | | |
|---|---|---|
| `panel.opacity` | 0.95 | How solid a panel is |
| `panel.glass`, `panel.glass_opacity` | true, 0.82 | The game behind a panel is blurred where the desktop can do that (Hyprland today), and then this is how solid it is |
| `panel.radius`, `panel.border`, `panel.shadow` | 30, 0.10, 0.6 | |
| `panel.tint` | 0.20 | How much of a picture's colour is in a panel: the cover of a song, somebody's face, the game |
| `panel.colors`, `panel.angle` | | Two or more colours for the panel in place of one |
| `cards.radius` | 18 | Of covers, badges, lines and cards |
| `focus.style` | `ring` | `ring`, `fill`, `glow` or `line` |
| `focus.width` | 4 | |
| `rail.shape`, `rail.size` | `round`, 78 | Of the signs: `round`, `square` or `plain` |
| `rail.words` | `chosen` | `all` writes under every sign of a `bar` what it is |
| `backdrop.dim`, `backdrop.art` | 0.62, 0 | How dark the game is, and how much of its picture is laid over that |
| `style.accent` | `own` | `game` takes the accent from the game's picture |
| `style.light`, `style.capitals`, `style.clock` | false, false, `24` | |

`fonts` works as in a [launcher theme](writing-themes.md), and `"fallback": "mono"` in it has all letters of one width.

Words need a contrast of 7 with the background, muted ones 4.5 and faint ones 3. `python3 tools/check_themes.py` measures it.
