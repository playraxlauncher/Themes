"""The checker catches what it is there for, the index is what is in the folders, and Playrax agrees with both."""

from __future__ import annotations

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
        assert not [n for n in names if n.endswith(("preview.jpg", ".py", ".pyc"))]
        assert (REPO / entry["preview"]).is_file()


# ── and with Playrax itself, where there is a checkout of it next to this one ──
ASK = """
import json, sys
sys.path.insert(0, sys.argv[1])
from PySide6.QtWidgets import QApplication
app = QApplication([])
from pathlib import Path
from playrax.core import paths
from playrax.ui import console_theme, theme, themepack
paths.THEMES_DIR = Path(sys.argv[2])
looks, consoles = theme.all_presets(), console_theme.everything()
print(json.dumps({
    "colors": [c for c in theme.COLOURS], "metrics": list(theme.DEFAULT_METRICS),
    "styles": {k: list(v) for k, v in theme.STYLES.items()},
    "console": {k: list(v) for k, v in console_theme.DEFAULTS.items()}, "layouts": list(console_theme.LAYOUTS),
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


def test_playrax_reads_every_one_of_them(playrax):
    assert sorted(playrax["launcher"] + playrax["consoles"]) == THEMES
    assert len(playrax["launcher"]) >= 5 and len(playrax["consoles"]) >= 5
