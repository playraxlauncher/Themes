# Writing a theme for the keyboard's overlay

Shift+Tab over a running game brings up Playrax's overlay for a keyboard and a mouse (Playrax 2.57 and later). It has
themes of its own, with `"kind": "overlay"`. A controller's home menu has [others](menu-themes.md). They live in the same
folder, `~/.config/playrax/themes`. There is no code in one, and there cannot be. Under Overlays, "Its look" goes to the
next theme, whatever a theme says, so nobody is stuck with one.

```json
{
  "key": "ember",
  "kind": "overlay",
  "name": "Ember",
  "extends": "workbench",
  "colors": {"accent": "#ff8a4c"},
  "panel": {"radius": 6}
}
```

`extends` is one of Playrax's own: `workbench`, `ribbon`, `drawer`, `dashboard` or `station`.

## layout

| | |
|---|---|
| `windows` | Each thing is a window that is dragged about, over a taskbar |
| `ribbon` | The same windows under a small bar at the top |
| `drawer` | A panel down the right side, one thing at a time, the game left to be seen |
| `board` | Everything that matters at once, in tiles |
| `station` | The game over the top, a list of places, one large window, and friends beside it |

## Everything else

`colors`, `panel`, `cards`, `focus`, `backdrop`, `style` and `fonts` are the ones a [menu theme](menu-themes.md) has, and
the same contrast is asked of them. Not every one shows in every layout.
