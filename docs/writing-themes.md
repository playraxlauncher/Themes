# Writing a theme for the launcher

A theme is a folder in `~/.config/playrax/themes` with a `theme.json` in it. It is read again every time the theme
changes, so pick another one and yours again to see what you did. If colours are all you want, a single
`forest.json` in that folder is enough.

```
forest/
├── theme.json
├── style.qss       a stylesheet of its own, if it needs one
├── assets/         the pictures and fonts it ships
└── layout.py       a whole window, if it goes that far
```

Say only what you change. `extends` names the built-in theme to start from: `obsidian`, `midnight`, `ember`, `emerald`,
`rose`, `nord`, `amoled` or `daylight`.

```json
{
  "key": "forest",
  "name": "Forest",
  "extends": "emerald",
  "dark": true,
  "colors": {"accent": "#5fa777"},
  "metrics": {"radius": 3},
  "style": {"rows": "line", "tabs": "underline"},
  "backdrop": {"colors": ["#13211a", "#0e1712"], "angle": 90},
  "fonts": {"display": ["Noto Serif"], "files": ["NotoSerif-Bold.ttf"]}
}
```

## colors

`#rrggbb`, or `rgba(r, g, b, a)`.

| | |
|---|---|
| `base` | Behind everything |
| `surface` | The library. With some `a` left out of it, the backdrop shows through |
| `raised` | Dialogs and cards |
| `elevated` | Menus and tooltips |
| `input` | Text fields and lists |
| `accent` | The one colour that is yours. People can choose another for your theme, and it stays with your theme |
| `accent2` | The other end of a gradient. A darker accent if you leave it out |
| `play`, `play2` | The big button on a game's page, where it is another colour than everything else that is pressed. With both it is a gradient. The accent if you leave them out |
| `text`, `text_muted`, `text_faint` | Words, in the order they matter |
| `border` | Hairlines |
| `success`, `warning`, `danger` | What they say |

Hover, pressed, and the colour of the words on your accent are worked out from these.

## metrics

Type is in points, the rest in pixels.

| | | |
|---|---|---|
| `radius` · `radius_small` · `radius_large` | 7 · 5 · 10 | Corners: buttons and fields, rows, dialogs |
| `border_width` | 1 | |
| `padding_x` · `padding_y` · `control_height` | 14 · 7 · 18 | Inside a button, and the least it may be |
| `row_height` | 36 | A game in the library |
| `font_size` · `font_size_small` · `font_size_title` | 10 · 8 · 15 | |
| `letter_spacing` | 1.2 | On the small captions |
| `icon_weight` | 1.8 | The lines of the icons |
| `scrollbar` | 10 | |
| `hero_height` | 560 | A game's picture, at its tallest |
| `sidebar_width` | 288 | Until somebody drags it |
| `hero_margin` · `sidebar_margin` | 14 · 10 | Round a framed picture, and a floating library |

## style

Where there is a choice instead of a number. The first is what Playrax does by itself.

| | |
|---|---|
| `sidebar` | `panel` · `floating`, a card with room round it · `plain`, no surface of its own |
| `side` | `left` · `right` |
| `navigation` | Where the pages of extensions are: `library`, beside the logo · `top`, in a bar over the page (Playrax 2.59) |
| `rows` | What being chosen looks like in a list: `tint` · `solid` · `outline` · `line` |
| `buttons` | `soft` · `outline` · `flat` · `raised` |
| `primary` | The button that matters, and Play: `solid` · `gradient` · `outline` |
| `tabs` | `pills` · `underline` · `segments` |
| `hero` | `full` · `framed` |
| `headings` | The small captions: `upper` · `plain` |
| `rule` | The line under a heading: `fade` · `line` · `short` · `none` |

## backdrop

What is behind everything, instead of the flat `base`.

| | |
|---|---|
| `colors`, `angle` | A gradient. 0 goes to the right, 90 goes down |
| `glow` | Lights: `[{"color": "accent", "x": 0.1, "y": 0, "size": 0.6, "opacity": 0.2}]` |
| `image` | A file in `assets/` |
| `fit` | `cover`, `tile`, `top` or `bottom` |
| `opacity` | The image's |

Words are written straight on it, so keep it quiet. `base` should be close to what the backdrop looks like: contrast is
measured against it.

## fonts

`sans`, `mono` and `display` – which is for headings – are lists of families, best first. `files` are fonts in
`assets/`, loaded before they are asked for. Ship the licence next to them.

## style.qss

Added to the stylesheet Playrax makes, so it wins. It is
[Qt Style Sheets](https://doc.qt.io/qt-6/stylesheet-reference.html), and `url(…)` is found in `assets/`.

```css
QPushButton[variant="primary"] { letter-spacing: 1px; }
QLabel[role="section"]         { color: #5fa777; }
```

## Extensions

They follow your theme without anybody doing anything: their pages, tabs, strips and dialogs are made of the same
parts. Each is marked with whose it is, for a theme that wants to say something about one:

```css
QWidget[extension="achievements"] QLabel[role="title"] { color: #d6b166; }
```

An extension can say in its manifest that it keeps a look of its own. Then your theme leaves it alone.

## options

A theme can have settings of its own. They are behind a gear on its card in **Settings → Appearance**, and need no code:
each one says what it changes of `style`, `metrics` and `colors`. This needs Playrax 2.59.

```json
"options": [
  {"key": "corners", "name": {"en": "Corners", "es": "Esquinas"}, "default": "round",
   "choices": [
     {"value": "round", "name": "Round"},
     {"value": "square", "name": "Square", "set": {"metrics": {"radius": 0, "radius_small": 0, "radius_large": 0}}}
   ]},
  {"key": "right", "name": "Library on the right", "hint": "For a screen that is looked at from the right.",
   "default": false, "set": {"style": {"side": "right"}}}
]
```

A setting with `choices` is a list to choose from. One without is a switch, and `set` is what turning it on changes. A
name or a hint is one string, or one for each language.

A theme without a `layout.py` is Playrax's own window in other colours. It has the settings of that window as well, for the bar
along the top and how it looks, and need not write them down. If its pages are to stay beside the logo, `"style": {"navigation": "side"}`
turns the bar off until somebody turns it on. This needs Playrax 2.77, and so does what follows.

A `layout.py` asks for what was chosen with `h.option("right", False)`, and is built again when it changes. Two more kinds are for it:
`"kind": "text"` is a line to type in, with `"most"` as its longest, and `"kind": "picture"` is a file of somebody's own.
[Vapour](../themes/vapour/theme.json) has both. A setting with the key `covers` and the values `small`, `medium` and `large` needs no
code: every wall of covers follows it.

`h.remember("size", 180)` keeps something small that is set on the page itself, and `h.remembered("size", 160)` has it back.

## The drawing in Settings

Settings shows every theme as a small drawing of Playrax's own window in the theme's colours. A theme with a `layout.py`
looks different from that, so it can bring a drawing of its own: `"sketch"`, a list of shapes `[x, y, width, height, colour, radius]`
on a card of 150 by 100. A colour is `#rrggbb`, `rgba(r, g, b, a)`, one of the theme's own like `"accent"`, or two in a list for a
gradient. Use a few large shapes, and leave the lowest quarter free on the left: the theme's name is written there.
[Vapour](../themes/vapour/theme.json) has one. Needs Playrax 2.13.1.

## layout.py

Replaces the window outright, and is Python: `build(window, parent)` returns the widget to show. Only the theme in use
has its layout loaded. The store tells people when a theme has one, because it runs like an extension does.
[Replacing the layout](https://playraxlauncher.com/docs/layout.html) has the rest.

Playrax shows what is downloaded in a line along the bottom. A layout with a place of its own for that says so with
`h.shows_work()`, or it is there twice, and gives people a way to pause and stop: `h.open_work()` opens one. A job has
`job.percent`, and `job.pace` is its speed and the time left in words.

`playrax.api.layout` has the pieces: a wall of covers, shelves, a search box, the Play button, and buttons you paint
yourself. This is a whole window:

```python
from PySide6.QtWidgets import QWidget

from playrax.api.layout import Covers, Look, Press, column, host, row, shelves, write


def build(window, parent):
    h = host(window)
    page = QWidget(parent)

    # The covers, and what a click on one does.
    wall = Covers(h, card=lambda c: write(c.p, c.foot, c.game.name, 14, "#ffffff"))
    wall.opened.connect(h.open_game)
    wall.started.connect(h.play)
    wall.asked.connect(h.game_menu)
    h.set_home(wall)

    # They follow the search, the filters and the order.
    def fill():
        wall.show_sections(shelves(h, h.visible(), Look(width=170, ratio=1.5, foot=30)))
    h.on_games(fill, until=page)
    fill()

    # Everything Playrax's own buttons do. Settings is always one of them.
    def button(words, run):
        return Press(lambda p, box, b: write(p, box, words, 14, "#ffffff" if b.near else "#aaaaaa"), run, width=170, height=36)
    side = column(button("Library", h.show_home), *(button(words, run) for _name, _icon, words, run in h.entries()), None)
    row((side, 0), (h.page_area, 1), parent=page)
    return page
```

What else there is, since Playrax 2.11:

* `shelves(host, games, look)` makes two sections, what is installed and what is not. A click on a heading folds its games
  away. Please use it for the page with all the games: somebody with a store or two has hundreds that are not installed.
  Needs Playrax 2.15, like the two below.
* `Covers` puts a small sign on a game that is not installed, has an update or has lost its files. `Look(marks="left")` moves
  it to the other corner and `marks=""` leaves it out. Then paint one yourself with `mark(p, middle, c.standing)`.
* `host.sources()` is where the games are from, stores included, and `host.source(game)` says which of them one belongs to.
* `news(host, games, done, until=self)` asks Steam what was written about some games lately. `done` gets a list with `title`,
  `when`, `words`, `url`, `game` and `picture`, a file that `c.file(box, picture)` paints on a `Canvas`. Needs Playrax 2.13.
* `activity(host, game, done, until=self)` gives everything posted about one game: `done` gets a list with `title`, `when`,
  `words`, `body`, `url`, `kind` and `picture`, an address that `activity_picture(post, done, until=self)` turns into a
  file. `activity_view(host, game)` is the launcher's own list of it as a widget, for your own game page. Needs Playrax 2.61.
* `Section(title, [], heading=200, alone=True)` is a part of a wall that is only its heading, painted by you.
* `Canvas(host, paint)` is a page that is one painting, for a game's page mostly: `host.set_game_page(canvas)`. In `paint(c)`
  use `c.picture(box, "hero")`, `c.para(box, words, 14, "#fff")` and `c.hot(box, run)` for what can be pressed, and return
  how tall it came out. `c.words`, `c.mode` and `c.share` are what the game's button says.
* `c.prose(box, 14, "#fff", link="#6cf")` writes the game's description, with its headings and with links that can be pressed.
* `host.menu(button, [Row("Name", run, on=True), None, ...])` opens a menu. Set `host.menu_look = MenuLook(...)` once and
  all of them look like your window.
* `host.filter_menu(button)` is every filter Playrax has, extensions' included. `host.filters()` gives them to you to draw,
  and `host.filtering()` says how many are on. Please do not make filters of your own next to them.
* `recently(host, games, look)` makes sections of what was played lately, by day.
* `brand(p, box, "#ffffff")` draws the Playrax logo in one colour, and without a colour the whole of it.

`h.page_area` is where the covers, the game's page and the extensions' screens are shown. Put that in the window and the
filters and messages over it go on working. `h.set_game_page(widget)` shows a game on a page of yours: it needs a
`show_game(game)`. [Valhalla](../themes/valhalla/layout.py) and [Frostgate](../themes/frostgate/layout.py) have one.

The store, Settings and the logs open in `h.page_area` as well. There is one button for the store: extensions, themes
and the shops are all in it. `h.looking_at` is `"store"`, `"settings"` or `"logs"` then, so a button can show where somebody
is, and `page_changed` says when that changes. `h.at_place` is true for all three. Hide a list of games beside the page while
it is, because a shop needs the room. `h.go_back()` leads out again.

`python3 tests/drive.py <folder>` opens your window without showing it, presses everything in it and says what went wrong.

**It has to show the way to Settings.** That is where somebody switches your theme off. Put `host.library_panel` in the
window, which has the button on it, draw a button of your own that calls `host.open("settings")`, or show everything in
`host.entries()`. A stylesheet may not make the window's buttons disappear either. A theme that does is not taken here and
not listed.

## Before you show it to anybody

Look at a dialog, a menu, a disabled button, a game with no picture, and an extension's page. Then
`python3 tools/check_themes.py`, which measures whether it can be read.
