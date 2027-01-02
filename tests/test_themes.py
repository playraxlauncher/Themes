"""The checker catches what it is there for, the index is what is in the folders, and Playrax agrees with both."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
WINDOWS = sorted(p.parent.name for p in (REPO / "themes").glob("*/layout.py"))
sys.path.insert(0, str(REPO / "tools"))

import check_themes  # noqa: E402

PLAYRAX = REPO.parent / "Playrax" / "src"
THEMES = sorted(p.parent.name for p in (REPO / "themes").glob("*/theme.json"))


@pytest.mark.parametrize("key", THEMES)
def test_every_theme_is_in_order(key):
    assert check_themes.check(REPO / "themes" / key) == []


@pytest.mark.parametrize("key, change, complaint", [
    ("paper", {"colors": {"base": "#f4efe6", "text": "#b0a898"}}, "contrast"),
    ("arcade", {"colors": {"background": "#0c0618", "text_muted": "#40304a"}}, "contrast"),
    ("paper", {"style": {"rows": "zebra"}}, "rows is one of"),
    ("paper", {"metrics": {"roundness": 4}}, "no metric"),
    ("arcade", {"cards": {"wobble": 1}}, "no part of cards"),
    ("arcade", {"layout": "pile"}, "layout is one of"),
    ("crossbar", {"background": {"moves": "jelly"}}, "moves is one of"),
    ("paper", {"backdrop": {"image": "gone.png"}}, "gone.png is not there"),
    ("paper", {"colors": {"accent": "red"}}, "which is not #rrggbb"),
    ("paper", {"version": "1"}, "is not a version"),
    ("paper", {"key": "papier"}, "its key is"),
])
def test_what_is_wrong_is_found(tmp_path, key, change, complaint):
    folder = tmp_path / key
    shutil.copytree(REPO / "themes" / key, folder)
    said = json.loads((folder / "theme.json").read_text(encoding="utf-8"))
    (folder / "theme.json").write_text(json.dumps({**said, **change}))
    assert any(complaint in problem for problem in check_themes.check(folder))


@pytest.mark.parametrize("files, complaint", [
    ({"style.qss": "QToolButton { max-width: 0; }"}, "makes buttons disappear"),
    ({"style.qss": "/* sorry */ QWidget#top, QPushButton:hover { font-size: 0px }"}, "makes buttons disappear"),
    ({"layout.py": "def build(window, parent):\n    return None\n"}, "no way to Settings"),
    ({"layout.py": "def build(w, p):\n    host.open('settings')\n"}, ""),
    ({"layout.py": "def build(w, p):\n    row.addWidget(host.library_panel)\n"}, ""),
    ({"layout.py": "def build(w, p):\n    for name, icon, words, run in host.entries():\n        add(icon, words, run)\n"}, ""),
    ({"style.qss": "QToolButton::menu-indicator { width: 0; } QToolButton { min-width: 10px; }"}, ""),
    ({"style.qss": 'QWidget[extension="x"] QPushButton { max-height: 0 }'}, ""),
])
def test_settings_stays_within_reach(tmp_path, files, complaint):
    folder = tmp_path / "paper"
    shutil.copytree(REPO / "themes" / "paper", folder)
    for name, text in files.items():
        (folder / name).write_text(text)
    found = check_themes.check(folder)
    assert any(complaint in p for p in found) if complaint else found == []


def test_somebody_elses_source_is_looked_over(tmp_path):
    import check_source
    folder = tmp_path / "copy"
    shutil.copytree(REPO / "themes" / "paper", folder)
    said = json.loads((folder / "theme.json").read_text(encoding="utf-8"))
    said.update(key="parchment", name="Parchment", author="Someone")
    archive = tmp_path / "parchment.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        for path in folder.rglob("*"):
            if path.is_file() and path.name not in ("theme.json", "preview.jpg"):
                zf.write(path, f"parchment/{path.relative_to(folder)}")
        zf.writestr("parchment/theme.json", json.dumps(said))
        zf.writestr("parchment/layout.py", "PANEL = 'library_panel'\n")
    entry = {"id": "parchment", "name": "Parchment", "version": said["version"], "kind": "launcher", "author": "Someone",
             "license": "MIT", "description": said["description"], "tags": ["Light"], "preview": "copy/preview.jpg",
             "repository": "https://example.com/x", "download": "parchment.zip",
             "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}
    index = tmp_path / "index.json"
    for extra, wrong in (({}, ['parchment: brings Python, and its entry has to say "code": true']), ({"code": True}, [])):
        index.write_text(json.dumps({"name": "Mine", "description": "x", "homepage": "https://example.com",
                                     "themes": [{**entry, **extra}]}))
        assert check_source.check(str(index)).wrong == wrong


def test_both_repositories_check_sources_the_same_way():
    other = REPO.parent / "Extensions" / "tools" / "check_source.py"
    if not other.is_file():
        pytest.skip("no Extensions next to this")
    assert other.read_bytes() == (REPO / "tools" / "check_source.py").read_bytes()


def test_the_index_is_up_to_date():
    done = subprocess.run([sys.executable, str(REPO / "tools" / "build_index.py"), "--check"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stdout


def test_an_archive_has_the_theme_and_not_its_preview():
    index = json.loads((REPO / "index.json").read_text(encoding="utf-8"))
    assert [e["id"] for e in index["themes"]] == THEMES
    for entry in index["themes"]:
        with zipfile.ZipFile(REPO / entry["download"]) as zf:
            names = zf.namelist()
        assert f"{entry['id']}/theme.json" in names
        assert not [n for n in names if n.endswith(("preview.jpg", ".pyc"))]
        # Python is only ever in one that says so: Playrax tells people before they install it.
        assert [n for n in names if n.endswith(".py")] == ([f"{entry['id']}/layout.py"] if entry.get("code") else [])
        assert (REPO / entry["preview"]).is_file()


# ── and with Playrax itself, where there is a checkout of it next to this one ──
ASK = """
import json, sys
sys.path.insert(0, sys.argv[1])
from PySide6.QtWidgets import QApplication
app = QApplication([])
from pathlib import Path
from playrax.core import paths
from playrax.ui import console_theme, menu_theme, overlay_theme, theme, themepack
paths.THEMES_DIR = Path(sys.argv[2])
looks, consoles = theme.all_presets(), console_theme.everything()
print(json.dumps({
    "colors": [c for c in theme.COLOURS], "metrics": list(theme.DEFAULT_METRICS),
    "styles": {k: list(v) for k, v in theme.STYLES.items()},
    "console": {k: list(v) for k, v in console_theme.DEFAULTS.items()}, "layouts": list(console_theme.LAYOUTS),
    "menu": {k: list(v) for k, v in menu_theme.DEFAULTS.items()}, "menu_layouts": list(menu_theme.LAYOUTS), "menus": sorted(set(menu_theme.everything()) - set(menu_theme.PRESETS)),
    "overlay_layouts": list(overlay_theme.LAYOUTS), "overlays": sorted(set(overlay_theme.everything()) - set(overlay_theme.PRESETS)),
    "launcher": sorted(set(looks) - set(theme.PRESETS)), "consoles": sorted(set(consoles) - set(console_theme.PRESETS)),
}))
"""


@pytest.fixture(scope="module")
def playrax():
    if not PLAYRAX.is_dir():
        pytest.skip("no Playrax next to this")
    pytest.importorskip("PySide6")
    with tempfile.TemporaryDirectory() as home:
        env = {**os.environ, "PLAYRAX_HOME": home, "XDG_CACHE_HOME": f"{home}/.cache", "QT_QPA_PLATFORM": "offscreen"}
        done = subprocess.run([sys.executable, "-c", ASK, str(PLAYRAX), str(REPO / "themes")], env=env,
                              capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout.splitlines()[-1])


def test_the_checker_knows_what_playrax_knows(playrax):
    assert set(playrax["colors"]) == check_themes.COLORS
    assert set(playrax["metrics"]) == check_themes.METRICS
    assert {k: set(v) for k, v in playrax["styles"].items()} == check_themes.STYLES
    assert {k: set(v) for k, v in playrax["console"].items()} == check_themes.CONSOLE
    assert set(playrax["layouts"]) == check_themes.LAYOUTS
    assert {k: set(v) for k, v in playrax["menu"].items()} == check_themes.MENU
    assert set(playrax["menu_layouts"]) == check_themes.MENU_LAYOUTS
    assert set(playrax["overlay_layouts"]) == check_themes.OVERLAY_LAYOUTS


def test_playrax_reads_every_one_of_them(playrax):
    assert sorted(playrax["launcher"] + playrax["consoles"] + playrax["menus"] + playrax["overlays"]) == THEMES
    assert len(playrax["launcher"]) >= 5 and len(playrax["consoles"]) >= 5 and len(playrax["menus"]) >= 5


# ── the ones that draw the whole window ──
@pytest.fixture(scope="module")
def driven(tmp_path_factory):
    """Each of them opened in Playrax and used, all at once: see ``drive.py``."""
    if not PLAYRAX.is_dir() or not (REPO.parent / "Extensions").is_dir():
        pytest.skip("no Playrax and Extensions next to this")
    pytest.importorskip("PySide6")
    # And the one in the documentation, which people start from.
    example = tmp_path_factory.mktemp("docs") / "example"
    example.mkdir()
    guide = (REPO / "docs" / "writing-themes.md").read_text(encoding="utf-8")
    (example / "layout.py").write_text(guide.partition("```python\n")[2].partition("```")[0], encoding="utf-8")
    (example / "theme.json").write_text(json.dumps({"key": "example", "name": "Example", "version": "1.0.0", "extends": "obsidian"}))
    running = {key: subprocess.Popen([sys.executable, str(REPO / "tests" / "drive.py"), where], stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True)
               for key, where in (*((key, key) for key in WINDOWS), ("example", str(example)))}
    said = {}
    for key, process in running.items():
        try:
            out, err = process.communicate(timeout=100)
        except subprocess.TimeoutExpired:
            process.kill()
            out, err = "", "it hung"
        said[key] = json.loads(out.splitlines()[-1]) if process.returncode == 0 and out.strip() else {"problems": [err[-2000:]]}
    return said


@pytest.mark.parametrize("key", [*WINDOWS, "example"])
def test_a_window_can_be_used(driven, key):
    found = driven[key]
    assert found["problems"] == []
    assert found["shell"] == f"theme:{key}" and found["cards"] == found["games"] > 0
    assert found["settings"], "nothing in it opens Settings"
    assert found["ways"] == ["open store"], "extensions, themes and the shops are one page, and there is one button for it"
    assert found["played"] and found["menu_on_cover"]
    assert found["search"] or key == "example"
    assert found["stock"], "Playrax's own window did not come back whole"


def test_the_ones_after_a_launcher_have_its_window():
    """A launcher's colours on Playrax's own window is not what somebody installs one of these for."""
    assert {"vapour", "valhalla", "monolith", "nebula", "otter", "frostgate", "bazaar"} <= set(WINDOWS)


@pytest.mark.parametrize("key", WINDOWS)
def test_a_window_has_settings_and_listens_to_every_one(key):
    """A switch that does nothing is worse than none. ``covers`` is followed by the wall of covers itself."""
    import re
    said = json.loads((REPO / "themes" / key / "theme.json").read_text()).get("options") or []
    asked = set(re.findall(r"""option\("(\w+)\"""", (REPO / "themes" / key / "layout.py").read_text()))
    assert said and {o["key"] for o in said} - {"covers"} == asked
    for one in said:
        assert isinstance(one["name"], str) and one["name"].startswith("themeopt_") or {"en", "es"} <= set(one["name"]), one["key"]


def test_what_is_downloaded_is_in_a_window_once():
    """Vapour and Monolith have it along the bottom as the launchers they are after do, and Playrax had its own line under that."""
    for key in WINDOWS:
        code = (REPO / "themes" / key / "layout.py").read_text()
        assert ("def foot(self) -> QWidget" in code) == ("shows_work(" in code), key

