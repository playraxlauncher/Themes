# Contributing

Made a theme? Keep it in a repository of your own and have it listed here as a source. That is how nearly all themes by other
people reach Playrax.

1. Your themes stay in your repository. You decide what goes in and when to release.
2. You publish an `index.json`, which makes your repository a *source*.
3. You ask for it to be listed. If it follows the rules below, it is added.
4. From then on everyone can find it in Playrax under **Browse themes → Sources**, and on
   [the website](https://playraxlauncher.github.io/themes.html).

Listed sources are marked **Unofficial**, and Playrax shows a warning before it installs something from one. You can also skip
the list and just give people the address of your source.

## The official themes

The themes in this repository are the ones Swight maintains. Following the rules does not get a theme in here. Swight decides
that case by case, based on whether they like the theme, whether it adds something to the ones that are here, and whether they
know and trust the person behind it.

Most themes are better off in their own repository, where their author has full control. If you still think yours belongs here,
[open an issue](https://github.com/playraxlauncher/Themes/issues/new/choose) with a screenshot before you open a pull request. A
no is not a judgement of your work, and you can always have your source listed instead.

Fixes to the themes that are already here are welcome. See [Changing an official theme](#changing-an-official-theme).

## Rules for listed sources

**Settings always stays within reach**

People who don't like a theme switch it off in **Settings → Appearance**, so a theme must never get in the way of that. There are
no exceptions to this rule.

- The Settings button is visible, has a readable icon and works.
- A stylesheet doesn't hide, shrink, cover or empty the buttons of the window.
- A `layout.py` shows either Playrax's own `library_panel`, which includes the button, everything from `host.entries()`, or its
  own button that calls `host.open("settings")`. That button is visible from the start and not hidden in a menu.
- A theme doesn't change settings, take over Ctrl+, or turn itself back on.
- A console theme doesn't use T and X, which switch to the next theme.

`tools/check_themes.py` catches the common mistakes. If you are locked out by a theme, Ctrl+, always opens Settings. You can also
use the tray menu or start Playrax with `playrax --default-look`.

**Presentation**

- A `preview.jpg`, 1280x792, showing Playrax with the theme. `python3 tools/shoot.py <key>` creates it.
- A name of its own. If it is inspired by another program or console, say so in the description and the tags, and don't use that
  product's name, logos, sounds or fonts.
- A theme modelled on another launcher recreates its layout with a `layout.py`. One modelled on a console uses that console's
  screen and background.
- A one or two sentence `description`, plus `version`, `author`, `license` and `tags`.

**Readability**

- Text contrast is at least 7:1, muted text 4.5:1 and faint text 3:1. The checker measures this.
- Look at a dialog, a menu, a disabled button, a game without artwork and an extension page before you submit it.

**Security**

- Most themes only need colours, images and fonts. A `layout.py` is Python code and isn't sandboxed. It may draw the window and
  nothing else: no network access, no files outside the theme, no other programs.
- A theme that contains Python has `"code": true` in the index. Playrax refuses it otherwise.
- Images are your own or free to use. Fonts come with their licence.
- No theme is larger than 5 MB.

## Having your source listed

1. Publish an `index.json`. The simplest way is to copy the tools from this repository: `tools/build_index.py` creates the
   index, the archives and the checksums. [docs/publishing.md](docs/publishing.md) explains the format.
2. Check it:

   ```bash
   python3 tools/check_source.py https://raw.githubusercontent.com/you/yours/main/index.json
   ```

3. [Ask for it to be listed](https://github.com/playraxlauncher/Themes/issues/new?template=add-a-source.yml). A bot runs the same
   check and posts the result. If something needs fixing, fix it and edit the issue to run the check again.
4. Someone tries the themes and makes sure Settings can still be reached. Then your source is added to
   [`sources.json`](sources.json).

If a source is turned down, you are told which rule is the reason, and you can ask again once that is fixed.

We look at a source once, when it is added, and don't review every update. A source is removed if it breaks the rules, changes
owner without notice, or has been offline for a month. You get two weeks to fix the problem first, unless the source is harmful or
blocks Settings.

## Changing an official theme

1. Fork this repository and edit the theme in `themes/<key>/`. To try it, link that folder into `~/.config/playrax/themes/`. It is
   reloaded every time the theme changes. The guides are [docs/writing-themes.md](docs/writing-themes.md),
   [docs/console-themes.md](docs/console-themes.md), [docs/menu-themes.md](docs/menu-themes.md) and
   [docs/overlay-themes.md](docs/overlay-themes.md).
2. Raise `version` in `theme.json`. Without that, nobody gets the update.
3. Take a new preview and run the checks:

   ```bash
   python3 tools/shoot.py <key>
   python3 tools/check_themes.py
   ```

   Don't commit `index.json` or `dist/`. They are rebuilt after the merge. Until then, the test that compares them with the
   themes fails, which is expected.
4. Open a pull request with a screenshot.

## Translating

`locales/<code>.json` in a theme's folder holds its description (`about.description`) and the names of its settings
(`about.option.<key>`, `about.option.<key>.hint` and `about.option.<key>.<value>`). Theme names are not translated. More on
[the translation page](https://playraxlauncher.github.io/docs/translating.html).

## Using AI

AI tools are allowed. Please:

- say so, either in the pull request or with a `Co-Authored-By` line in the commit
- read and understand the code before you submit it
- test it yourself

[CLAUDE.md](CLAUDE.md) has the project notes for AI tools.
