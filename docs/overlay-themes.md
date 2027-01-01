# Overlay themes

An overlay theme changes the overlay that opens over a running game with Shift+Tab. Set `"kind": "overlay"` and put the theme in
`~/.config/playrax/themes`. Overlay themes need Playrax 2.57 or newer and don't contain code. Users can always switch to the next theme in the
overlay itself, under **Overlays → Its look**. The controller's menu has [its own themes](menu-themes.md).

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

`extends` is one of the included themes: `workbench`, `ribbon`, `drawer`, `dashboard` or `station`.

## layout

| Value | Description |
|---|---|
| `windows` | Movable windows with a taskbar |
| `ribbon` | Movable windows with a small bar at the top |
| `drawer` | Panel on the right that shows one thing at a time |
| `board` | Tiles with everything at a glance |
| `station` | Game information at the top, navigation, one large window and a friends list |

## Other values

`colors`, `panel`, `cards`, `focus`, `backdrop`, `style` and `fonts` work as in a [menu theme](menu-themes.md), with the same contrast
requirements. Some values have no effect in some layouts.
