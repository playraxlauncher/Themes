# Writing a theme for console mode

Console mode is one picture across a whole screen, read from a sofa, so its themes say other things than the
launcher's do. They live in the same folder, `~/.config/playrax/themes`, with `"kind": "console"`. There is no code in
one, and there cannot be. T on a keyboard and X on a controller go to the next theme whatever a theme says, so nobody is stuck
with one.

```json
{
  "key": "midnight-run",
  "kind": "console",
  "name": "Midnight Run",
  "extends": "carousel",
  "layout": "wheel",
  "colors": {"background": "#0c0618", "accent": "#ff3d9a"},
  "background": {"image": "city.jpg", "art": "none"},
  "cards": {"width": 284, "glow": 0.9}
}
```

`extends` is one of Playrax's own: `gallery`, `shelf`, `carousel`, `index` or `daylight`. Lengths are in the pixels of a
screen 1080 high and grow with the screen. Shares go from 0 to 1.

## layout

`grid`, a wall of covers · `shelf`, one row under the picture of the game · `wheel`, the chosen one large in the
middle · `list`, the names, with one cover beside them · `cross`, a column of games through a row of the parts of the
library: all of it, favourites, played last, and every collection. Left and right go from one to the next.

## colors

`background`, `text`, `text_muted`, `text_faint`, `accent`, `accent2`, `panel` behind the buttons' names, `shade` for
everything that darkens (or, in a light theme, lightens), `favorite`, `running`.

## background

| | | |
|---|---|---|
| `art` | `blur` | The chosen game's picture: `blur`, `hero` as it is, or `none` |
| `art_opacity` | 0.75 | |
| `tint` | | Two colours to have it in, for its darkest and its lightest |
| `colors`, `angle`, `glow`, `image`, `fit`, `opacity` | | Under it, as in a [launcher theme's backdrop](writing-themes.md#backdrop) |
| `shade` | `[0.67, 0.24, 0.47, 0.92]` | How dark, from top to bottom |
| `shade_left` | 0 | And on the left, behind the words |
| `pattern`, `pattern_opacity` | `none`, 0.12 | `scanlines`, `grid` or `dots` |
| `vignette` | 0 | Dark corners |
| `letterbox` | 0 | Black bars, as a share of the height. The clock and the buttons move into them |

## cards

| | | |
|---|---|---|
| `art` | `cover` | Or `hero`, for wide ones |
| `width`, `ratio`, `gap`, `radius` | 190, 1.5, 26, 12 | `ratio` is the height over the width |
| `grow` | 1.1 | How much larger the chosen one is |
| `dim` | 0.27 | How far the others are darkened |
| `outline`, `glow`, `shadow` | 4, 0, 0 | |
| `reflect` | 0 | In the floor, on a `wheel` |
| `names` | `none` | Under them: `none`, `chosen` or `all`. On a `shelf` also `above`, for the chosen one's over its card |
| `place` | `foot` | Where the row of a `shelf` is: `foot`, `middle` or `top` |
| `tint`, `levels`, `pixels` | | Two colours, how many steps between them, and how many squares across |

## header, details, motion, fonts

`header`: `title`, `size`, `clock` (`24`, `12` or `none`), `note` – the line about controllers.
`details`: `size`, `align` (`left` or `center`), `logo` for the game's own instead of its name, `info`, `hints`
(`pills`, `outline`, `plain` or `none`), `capitals`.
`motion`: `time`, in milliseconds.
`fonts`: as in a launcher theme.
