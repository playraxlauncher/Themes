# Publishing a theme

Whichever way you choose, [CONTRIBUTING.md](../CONTRIBUTING.md) has what is asked of a theme. The first of it: Settings can
always be seen and pressed.

## In this repository

This is for the official themes. New themes by other people normally go in [a source of your own](#in-a-source-of-your-own).

1. Put it in `themes/<key>/`. The folder has the key's name.
2. Say who made it and what it is: `version`, `author`, `description`, `tags`, `playrax` (`">=2.8"`), and
   `"preview": "preview.jpg"`.
3. Take the preview: `python3 tools/shoot.py <key>`. It needs Playrax next to this checkout; a screenshot of your own,
   1280 by 792, does as well.
4. `python3 tools/check_themes.py`, then `python3 tools/build_index.py`.

A theme that changes has to raise its `version`, or nobody is offered the change.

Ship only what you may: pictures you made or that are free to use, fonts with their licence next to them, and no
game's art.

## In a source of your own

A source is one JSON file at any address, with the archives wherever it says they are:

```json
{
  "name": "My themes",
  "themes": [
    {"id": "forest", "name": "Forest", "version": "1.0.0", "kind": "launcher", "author": "You",
     "summary": "One line for the card.", "preview": "forest/preview.jpg",
     "download": "dist/forest-1.0.0.zip", "sha256": "…", "playrax": ">=2.8"}
  ]
}
```

Paths are found next to the index. `kind` is `launcher`, `console`, `menu` or `overlay`. `sha256` is optional, and Playrax refuses an
archive that does not match it. People follow it from **Browse themes → Sources**; the path of an `index.json` on the
same machine works too, which is the way to try it.

Everything from a source that is not this one is marked **Unofficial**, and people are warned before they install it. An entry
with the key of an official theme is ignored. One with Python in it has to say `"code": true`, or Playrax refuses it.

### Download counts

Optional. If your archives are attached to releases on GitHub, GitHub counts the downloads, and Playrax and the website can show them
and sort by them.

- `release` in an entry is the address of the same archive on a releases page. Playrax tries it first and falls back to `download`.
  Both have to match `sha256`.
- `"downloads": "downloads.json"` at the top of the index names a file with the totals, next to the index:

  ```json
  {"counted": "2027-01-01", "items": {"forest": {"downloads": 128, "updated": "2026-12-30"}}}
  ```

`tools/releases.py publish` creates a release for every new version, and `tools/releases.py count` writes that file. The workflows in
`.github/workflows` run both. Updates count as downloads. For unofficial sources, Playrax says that the number comes from the source.

### An Install button on your own page

Link to `playrax://store/themes/<id>?source=<address of your index.json>`. Playrax opens its theme store there and asks before it installs
anything. If the user doesn't follow your source yet, this only works for listed sources.

### Being listed

To have your source offered in every Playrax, under **Sources**,
[ask for it to be listed](https://github.com/playraxlauncher/Themes/issues/new?template=add-a-source.yml). Run
`python3 tools/check_source.py <address>` on it first.

`tools/build_index.py` makes one from a folder of themes, so a copy of this repository with your themes in it is a
source already.
