# Menu themes

A menu theme changes the menu that opens over a running game with the controller's home button. Set `"kind": "menu"` and put the theme in
`~/.config/playrax/themes`. Menu themes don't contain code. Users can always switch to the next theme in the menu itself, under Power.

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

`extends` is one of the included themes: `runway`, `sidecar`, `mosaic`, `axis` or `porcelain`. Sizes are in pixels at a screen height of 1080
and scale with the screen. Ratios and opacities go from 0 to 1.

## layout

| Value | Description |
|---|---|
| `side` | Column of icons on the left with the selected panel next to it |
| `bar` | Row of icons at the bottom with the selected panel above it |
| `board` | Grid of cards that show the most important information and open when selected |
| `cross` | Horizontal row of icons with the contents of the selected one in a column below |

All layouts have the same panels, including those from extensions.

## colors

- `background`: panels
- `card`: elements on a panel
- `text`, `text_muted`, `text_faint`: text
- `accent`, `accent2`: accent colour, and the second colour for gradients in the focus ring
- `shade`: colour used to darken the game
- `playing`, `online`: status of friends
- `danger`: destructive actions

## Other values

| Key | Default | Description |
|---|---|---|
| `panel.opacity` | 0.95 | Opacity of panels |
| `panel.glass`, `panel.glass_opacity` | true, 0.82 | Blur the game behind panels if the desktop supports it (currently Hyprland), and the opacity in that case |
| `panel.radius`, `panel.border`, `panel.shadow` | 30, 0.10, 0.6 | Corner radius, border and shadow of panels |
| `panel.tint` | 0.20 | How strongly a panel is tinted by its image, such as an album cover |
| `panel.colors`, `panel.angle` | | Two or more colours for a gradient, and its angle |
| `cards.radius` | 18 | Corner radius of covers, badges, rows and cards |
| `focus.style` | `ring` | `ring`, `fill`, `glow` or `line` |
| `focus.width` | 4 | Line width of the focus |
| `rail.shape`, `rail.size` | `round`, 78 | Shape of the icons (`round`, `square` or `plain`) and their size |
| `rail.words` | `chosen` | `all` shows a label below every icon in the `bar` layout |
| `backdrop.dim`, `backdrop.art` | 0.62, 0 | How much the game is darkened, and the opacity of its artwork on top |
| `style.accent` | `own` | `game` takes the accent colour from the game's artwork |
| `style.light`, `style.capitals`, `style.clock` | false, false, `24` | Light theme, uppercase headings, clock format |

`fonts` works as in a [launcher theme](writing-themes.md). Add `"fallback": "mono"` to use a monospace font as the fallback.

The contrast ratio has to be at least 7:1 for text, 4.5:1 for muted text and 3:1 for faint text. `python3 tools/check_themes.py` checks it.
