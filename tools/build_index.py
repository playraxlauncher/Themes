#!/usr/bin/env python3
"""Build ``index.json`` and the downloadable archives.

``index.json`` at the root of this repository is the official source of themes
for Playrax: Playrax fetches it over https and shows what is in it. Every theme
under ``themes/`` is listed with what the store needs, and a ``download``
pointing at its archive in ``dist/``, with the checksum Playrax verifies.

    python3 tools/build_index.py              # index.json and dist/*.zip
    python3 tools/build_index.py --check      # is everything up to date?

Paths in the index are relative, and Playrax resolves them against the index's
own address, so a copy of this folder anywhere is a source as well.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import locales  # noqa: E402 – beside this one

REPO = Path(__file__).resolve().parents[1]
THEMES = REPO / "themes"
DIST = REPO / "dist"
INDEX = REPO / "index.json"
SOURCES = REPO / "sources.json"

NAME = "Playrax Themes"
DESCRIPTION = "The official source of themes for Playrax: looks for the launcher, for console mode, and for what is laid over a game."
HOMEPAGE = "https://github.com/playraxlauncher/Themes"
#: Where ``tools/releases.py`` puts the archives, which is what counts the downloads. Empty for a source without releases.
RELEASES = f"{HOMEPAGE}/releases/download"


class OutOfDate(Exception):
    """``--check`` found something a build would change."""


def files_of(folder: Path) -> list[Path]:
    """Everything that belongs in a theme's archive, in a stable order.

    Not its preview: that is for the store, which fetches it by itself.
    """
    preview = json.loads((folder / "theme.json").read_text(encoding="utf-8")).get("preview")
    return [p for p in sorted(folder.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")
            and p.name != preview and p.suffix != ".pyc"]


def build_zip(folder: Path, version: str, *, check: bool = False) -> tuple[Path, str, int]:
    """Pack a theme. Returns ``(archive, sha256, size)``.

    An archive that already holds these very files is left alone: two versions
    of zlib pack the same file differently, and the checksum of a theme nobody
    touched would change with the machine it was built on.
    """
    archive = DIST / f"{folder.name}-{version}.zip"
    members = [(str(Path(folder.name) / p.relative_to(folder)), p.read_bytes()) for p in files_of(folder)]
    stale = [old for old in DIST.glob(f"{folder.name}-*.zip") if old != archive]
    if not _holds(archive, members) or stale:
        if check:
            raise OutOfDate(f"dist/{archive.name} is not what {folder.name} holds now")
        DIST.mkdir(parents=True, exist_ok=True)
        for old in stale:
            old.unlink()
        if not _holds(archive, members):
            with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
                for name, data in members:
                    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    info.compress_type = zipfile.ZIP_DEFLATED
                    info.external_attr = 0o644 << 16
                    zf.writestr(info, data)
    data = archive.read_bytes()
    return archive, hashlib.sha256(data).hexdigest(), len(data)


def _holds(archive: Path, members: list[tuple[str, bytes]]) -> bool:
    try:
        with zipfile.ZipFile(archive) as zf:
            return [(i.filename, i.CRC) for i in zf.infolist()] == [(n, zlib.crc32(d)) for n, d in members]
    except (OSError, zipfile.BadZipFile):
        return False


def entry_for(folder: Path, check: bool) -> dict:
    theme = json.loads((folder / "theme.json").read_text(encoding="utf-8"))
    archive, digest, size = build_zip(folder, str(theme["version"]), check=check)
    entry = {
        "id": theme["key"], "name": theme["name"], "version": theme["version"],
        "kind": theme.get("kind", "launcher"),
        "summary": theme.get("description", ""), "description": theme.get("description", ""),
        "author": theme.get("author", ""), "license": theme.get("license", "GPL-3.0-or-later"),
        "homepage": theme.get("homepage", HOMEPAGE), "tags": theme.get("tags") or [],
        "preview": f"themes/{folder.name}/{theme['preview']}" if theme.get("preview") else "",
        "playrax": theme.get("playrax", ""),
        "languages": locales.languages(folder),
        "translations": {code: {**said, **({"summary": said["description"]} if said.get("description") else {})}
                         for code, said in locales.about(folder).items()},
        # A theme that brings its own window brings Python, and the store says so.
        "code": (folder / str(theme.get("layout") or "layout.py")).is_file()
                if theme.get("kind", "launcher") == "launcher" else False,
        "download": f"dist/{archive.name}",
        # The same archive on the releases page. Playrax tries this one first, because GitHub counts it.
        "release": f"{RELEASES}/{archive.stem}/{archive.name}" if RELEASES else "", "sha256": digest, "size": size,
    }
    return {k: v for k, v in entry.items() if v not in ("", [], {}, None, False)}


def others() -> list[dict]:
    """The sources other people keep, from ``sources.json``. Playrax offers them, and calls them unofficial."""
    listed = json.loads(SOURCES.read_text(encoding="utf-8"))
    return [{k: str(s[k]) for k in ("name", "url", "homepage", "description")} for s in listed]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if anything is not what a build would write")
    args = ap.parse_args()
    entries = []
    try:
        for folder in sorted(p for p in THEMES.iterdir() if (p / "theme.json").is_file()):
            entries.append(entry_for(folder, args.check))
            e = entries[-1]
            print(f"  {e['id']:12} v{e['version']:8} {e['kind']:9} {e['size'] / 1024:7.0f} KiB")
        if not args.check:
            kept = {Path(e["download"]).name for e in entries}
            for old in DIST.glob("*.zip"):
                if old.name not in kept:
                    old.unlink()
    except OutOfDate as exc:
        print(f"\n{exc} – run: python3 tools/build_index.py")
        return 1
    text = json.dumps({"name": NAME, "description": DESCRIPTION, "homepage": HOMEPAGE, "downloads": "downloads.json",
                       "themes": entries, "sources": others()},
                      indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if not INDEX.exists() or INDEX.read_text(encoding="utf-8") != text:
            print("\nindex.json is out of date – run: python3 tools/build_index.py")
            return 1
        print(f"\nindex.json is up to date ({len(entries)} themes)")
        return 0
    INDEX.write_text(text, encoding="utf-8")
    print(f"\nindex.json – {len(entries)} themes, archives in dist/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
