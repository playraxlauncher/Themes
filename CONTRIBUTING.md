# Contributing a theme

You can put a theme in this repository, or keep your themes in your own and have them listed.

| | Put it in here | Have your source listed |
|---|---|---|
| Where it is | `themes/<key>/` in this repository | In your own repository |
| What Playrax calls it | **Official** | **Unofficial** |
| A warning before it is installed | No | Yes, every time |
| How to ask | A pull request | [An issue](https://github.com/playraxlauncher/Themes/issues/new?template=add-a-source.yml) |

## Settings always stays within reach

This is the one rule with no exceptions. Somebody who does not like a theme gets rid of it in **Settings → Appearance**. If
the theme took Settings away, they are stuck with it.

- The Settings button can be seen, has a readable icon, and does what it says when it is pressed.
- A stylesheet does not hide, shrink, cover or empty the buttons of the window.
- A `layout.py` shows Playrax's own `library_panel`, which has the button on it, everything in `host.entries()`, or a button
  of its own that calls `host.open("settings")`. That button is on the screen from the start and is not inside a menu.
- Nothing in a theme changes the settings, takes over Ctrl+, or puts the theme back on after somebody chose another.
- A console theme leaves T and X alone. They go to the next theme.

`tools/check_themes.py` looks for the usual ways this goes wrong, and somebody looks at the rest. If a theme from elsewhere
has locked you out: Ctrl+, opens Settings under any theme, there is a Settings entry in the tray menu, and
`playrax --default-look` starts Playrax in its own look.

## What is asked of every theme

**It can be recognised**

- A `preview.jpg` of Playrax with the theme on, 1280x792. `python3 tools/shoot.py <key>` takes it.
- A `name` of its own. A theme can be inspired by another program or a console. Then the description says so and the tags
  have its name in them, and the theme itself is called something else and ships none of its logos, sounds or fonts.
- One that is after another launcher has that launcher's window, with its own `layout.py`. Its colours on Playrax's window
  are not enough. One that is after a console uses that console's screen, and what moves behind it.
- A `description` of one or two sentences that says what it looks like.
- `version`, `author`, `license`, and `tags` people would search for: light or dark, the main colour, what it is after.

**It can be read**

- Text has a contrast of at least 7 against what is behind it, muted text 4.5 and faint text 3. The checker measures it.
- Look at a dialog, a menu, a disabled button, a game with no picture and an extension's page before you send it.

**It is safe**

- Colours, pictures and fonts are enough for nearly every theme. If yours brings a `layout.py`, that is Python and runs with
  no sandbox. It draws a window and does nothing else: no network, no files outside the theme, no other programs.
- A source says `"code": true` for a theme with Python in it. Playrax refuses the theme if it finds Python that was not
  mentioned.
- Pictures are yours or free to use. Fonts may be shipped, and have their licence next to them.
- No theme is larger than 5 MB.

## Putting a theme in here

1. Fork the repository and make `themes/<key>/theme.json`. [docs/writing-themes.md](docs/writing-themes.md) is about the
   launcher and [docs/console-themes.md](docs/console-themes.md) about console mode, and
   [docs/menu-themes.md](docs/menu-themes.md) about the home menu.
2. To try it, link the folder into `~/.config/playrax/themes/`. It is read again every time the theme changes.
3. Take the preview and run the check:

   ```bash
   python3 tools/shoot.py <key>
   python3 tools/check_themes.py
   ```

   Leave `index.json` and `dist/` alone. They are built after your change is in, and the one test that compares them with the
   themes fails until then.
4. Open a pull request with a screenshot in it.

Raise `version` when you change a theme that is here already, or nobody will be offered the change. If you draw a picture
with a script, put the script in `tools/draw_art.py`, so it can be drawn again at another size.

### How it is decided

Taste is not a reason to say no. A theme that keeps to this page, can be read and is different from the ones that are here gets in. You
get an answer with a reason, and can change it and ask again. The rules hold for our own themes too. You stay its author and are named
as that.

## Translating

`locales/<code>.json` in a theme's folder has its description (`about.description`) and the names of its settings
(`about.option.<key>`, `about.option.<key>.hint`, and `about.option.<key>.<value>` for a choice) in one language. Names of themes
stay as they are. [The page about translating](https://playraxlauncher.github.io/docs/translating.html) has the rest.

## Using AI

You may use it, and nobody is turned away for using it or for not using it. Three things are asked:

- Say so: name it in the commit with a `Co-Authored-By` line, or in the pull request.
- Read what it wrote, and be able to answer questions about it yourself.
- Try it. "It should work" from an AI is not a test.

`CLAUDE.md` in this repository has what an AI needs to know, whichever one it is.

## Having your source listed

1. Publish an `index.json`. A copy of this repository with your themes in it does that: `tools/build_index.py` builds the
   index, the archives and the checksums. [docs/publishing.md](docs/publishing.md) has the format.
2. Run the check on it:

   ```bash
   python3 tools/check_source.py https://raw.githubusercontent.com/you/yours/main/index.json
   ```

3. [Ask for it to be listed](https://github.com/playraxlauncher/Themes/issues/new?template=add-a-source.yml). The check runs
   on your request and writes down what it found. Edit the request and it looks again.
4. Somebody puts the themes on and looks for the way back to Settings. Then the source goes into
   [`sources.json`](sources.json) and is under **Sources** in every Playrax.

Being listed does not make a source official. We looked at it once and do not look at every update. A source comes off the
list when it breaks one of the rules above, changes hands without a word, or has been gone for a month. You are told first and have two
weeks to put it right. One that is harmful, or that takes Settings away, comes off at once. It can come back when the reason is gone.
