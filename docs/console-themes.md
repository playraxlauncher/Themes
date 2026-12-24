# Writing a theme for console mode

Console mode is one picture across a whole screen, read from a sofa, so its themes say other things than the
launcher's do. They live in the same folder, `~/.config/playrax/themes`, with `"kind": "console"`. There is no code in
one, and there cannot be. T on a keyboard goes to the next theme (unless that key was changed), and the menu button of a controller opens a menu with Settings in it, whatever a theme says, so nobody is stuck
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

`grid`, a wall of covers · `shelf`, one row under the picture of the game, with buttons for it · `wheel`, the chosen one
large in the middle · `list`, the names, with the cover of the chosen one and what there is to say about it beside them.
Along the top of all four are the parts of the library, and buttons for searching, downloads, notifications, the store,
Settings and the way out. `cards`, `header` and `details` are about these four.

These are whole screens, after a console:

| | |
|---|---|
| `cross` | PS3. A row of the parts of the library, and the games of the chosen one in a column through it |
| `tiles` | PS4. A row of squares, the chosen one large, with what there is to know below it and the system's icons above |
| `strip` | PS5. Small squares along the top, and the game's own picture over all of the screen |
| `home` | Xbox Series. The game's picture, a row of squares and a row of wide buttons |
| `blades` | Xbox 360. Coloured pages next to each other, one of them open |
| `dock` | Switch. Large squares in a row and round buttons under them |
| `channels` | Wii. Pages of twelve wide pictures, and a clock |
| `capsules` | Steam's Big Picture. What was played last in a wide row, and the whole library in tabs under it |

Each has a place for favourites, for what was played last and for every collection, and a button for Settings. LB and RB, or
Q and E, go from one part of the library to the next. The pictures are the size and shape of that console's. Playrax puts
them together from a game's hero and logo, and uses a square cover from SteamGridDB where there is one.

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
| `moves` | `none` | What moves behind everything: `ribbon`, `currents`, `motes`, `embers`, `glow`, `rings` or `lines` |
| `moves_speed`, `moves_strength` | 1, 1 | How fast, and how much of it can be seen |
| `moves_colors` | | Two colours for it. The text's and the accent's if you leave it out |

Nothing moves for somebody who has switched animations off, and a slow machine draws it half as often.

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

`header`: `title`, `size`, `clock` (`24`, `12` or `none`), `note` – how much is left in the
controller.
`details`: `size`, `align` (`left` or `center`), `logo` for the game's own instead of its name, `info`, `hints`
(`pills`, `outline`, `plain` or `none`), `capitals`.
`motion`: `time`, in milliseconds.
`fonts`: as in a launcher theme.

The symbols on the buttons are not up to a theme. They follow the controller in use, or what was chosen in Settings → Controls.

## What Playrax does with it

Settings, the stores, menus, downloads and the keyboard are shown in console mode as well, in your theme's colours and with
your `background`. How the chosen line looks goes with the `layout`: a glow on `cross`, a white bar on `capsules`, a ring on
`dock`. So look at the settings too before you publish one: `text`, `text_muted`, `accent`, `background` and `shade` have to
be readable together.

What moves (`background.moves`) is drawn by the graphics card at the rate of the screen, and by the processor where there is
none. All lengths are for a screen 1080 high and grow with it, up to 4K and beyond.
