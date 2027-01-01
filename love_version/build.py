#!/usr/bin/env python3
"""Build the LÖVE desktop archive and the manual ArkOS/PortMaster package.

Usage from the repository root: python love_version/build.py [--test]
Python 3.8+, only standard library. The optional smoke test needs Lua 5.1+ or LuaJIT.
The repository's shared_files/data is the one source of game assets.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SHARED = ROOT / "shared_files" / "data"
PORTMASTER = HERE / "portmaster"
DIST = HERE / "dist"
LAUNCHER = "It's Just a Hug.sh"
GAME_CODE = ("main.lua", "game.lua", "conf.lua")
PORT_FILES = ("README.md", "cover.png", "gameinfo.xml", "port.json")
TEST_FILES = ("smoke.lua",)


def validate_sources():
    needed = [
        SHARED / "fonts/monogram_extended.ttf",
        *[SHARED / ("maps/map" + str(n) + ext)
          for n in range(1, 11) for ext in (".txt", ".png")],
        *[SHARED / "titleScreen" / n for n in
          ("title.png", "only_background.png", "player_azul.png",
           "player_rojo.png", "bombAnimation.png")],
        SHARED / "sprites/teleport.png",
        *[SHARED / ("sprites/player0" + str(i) + suffix)
          for i in (1, 2) for suffix in
          ("_walking.png", "_bomb.png", "_bomb_Actived.png", "_skin.png")],
        *[SHARED / "sounds" / n for n in
          ("8bit-Smooth_Presentation_-_David_Fesliyan.mp3", "Never_Surrender.mp3",
           "pcmouseclick2.mp3", "explosion.mp3")],
        *[HERE / n for n in GAME_CODE],
        *[PORTMASTER / n for n in (*PORT_FILES, LAUNCHER)],
        *[HERE / "tests" / n for n in TEST_FILES],
        HERE / "VERSION",
    ]
    missing = [str(p.relative_to(ROOT)) for p in needed if not p.is_file()]
    if missing:
        raise FileNotFoundError("Missing project files:\n  " + "\n  ".join(missing))
    version = (HERE / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", version):
        raise ValueError("VERSION must be a semantic version, e.g. 0.4.0.")
    return version


def put_file(src, dst):
    """Keep shell launchers LF on Linux."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix == ".sh":
        dst.write_bytes(src.read_bytes().replace(b"\r\n", b"\n"))
    else:
        shutil.copyfile(src, dst)
    if dst.suffix == ".sh":
        dst.chmod(0o755)


def stage(root, version):
    """Produce exactly the tested port layout in a temporary folder."""
    port = root / "itsjustahug"
    game = port / "gamedata"
    game.mkdir(parents=True)
    for name in GAME_CODE:
        put_file(HERE / name, game / name)
    (game / "VERSION").write_text(version + "\n", encoding="utf-8")
    shutil.copytree(SHARED, game / "data",
                    ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "Thumbs.db"))
    put_file(PORTMASTER / LAUNCHER, root / LAUNCHER)
    for name in PORT_FILES:
        put_file(PORTMASTER / name, port / name)
    for name in TEST_FILES:
        put_file(HERE / "tests" / name, port / "tests" / name)
    if (ROOT / "README.md").is_file():
        put_file(ROOT / "README.md", port / "README-original.md")
    (port / "VERSION").write_text(version + "\n", encoding="utf-8")
    # Include documented distribution notices if the repo owner adds them.
    for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "NOTICE", "NOTICE.md"):
        if (ROOT / name).is_file():
            put_file(ROOT / name, port / name)
    return game


def zip_tree(source, out):
    """Stable archive names, order, permissions and timestamps."""
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as archive:
        for path in sorted(source.rglob("*")):
            if not path.is_file():
                continue
            name = path.relative_to(source).as_posix()
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | (0o755 if path.suffix == ".sh" else 0o644)) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED,
                             compresslevel=9)
    with zipfile.ZipFile(out) as archive:
        if archive.testzip() is not None:
            raise ValueError("Corrupt archive: " + str(out))


def check_port(out):
    with zipfile.ZipFile(out) as archive:
        names = set(archive.namelist())
        assert LAUNCHER in names
        assert archive.read(LAUNCHER).startswith(b"#!/bin/bash\n")
        assert b"\r\n" not in archive.read(LAUNCHER)
        assert (archive.getinfo(LAUNCHER).external_attr >> 16) & 0o111
        assert "itsjustahug/gamedata/main.lua" in names
        meta = json.loads(archive.read("itsjustahug/port.json"))
        assert meta["name"] == out.name
        assert meta["items"] == [LAUNCHER, "itsjustahug"]
        game = ET.fromstring(archive.read("itsjustahug/gameinfo.xml")).find("game")
        assert game.findtext("path") == "./" + LAUNCHER
        assert game.findtext("image").startswith("./")
        assert game.findtext("image")[2:] in names
        cover = archive.read("itsjustahug/cover.png")
        for src in SHARED.rglob("*"):
            if src.is_file() and not any(part in ("__pycache__", ".DS_Store", "Thumbs.db")
                                        for part in src.relative_to(SHARED).parts):
                assert archive.read("itsjustahug/gamedata/data/" +
                                    src.relative_to(SHARED).as_posix()) == src.read_bytes()


def run_tests(game):
    port = game.parent
    lua = next((p for name in ("luajit", "lua", "lua5.4", "lua5.3", "lua5.1")
                if (p := shutil.which(name))), None)
    if lua is None:
        raise RuntimeError("Lua/LuaJIT not found. Install one or run without --test; no simulated tests have been skipped silently.")
    subprocess.run([lua, "../tests/smoke.lua"], cwd=game, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="Run the Lua smoke test before packaging.")
    args = parser.parse_args()
    version = validate_sources()
    DIST.mkdir(exist_ok=True)
    # Create archives in scratch then move validated output into dist.
    with tempfile.TemporaryDirectory(prefix="ijah-build-", dir=DIST) as tmp:
        workspace = Path(tmp)
        root = workspace / "ports"
        root.mkdir()
        game = stage(root, version)
        if args.test:
            run_tests(game)
        desktop = workspace / "itsjustahug.love"
        port = workspace / "itsjustahug.zip"
        zip_tree(game, desktop)
        with zipfile.ZipFile(desktop) as z:
            assert set(GAME_CODE).issubset(z.namelist())
            assert z.read("VERSION").decode("utf-8").strip() == version
            assert "data/fonts/monogram_extended.ttf" in z.namelist()
        zip_tree(root, port)
        check_port(port)
        for artifact in (desktop, port):
            artifact.replace(DIST / artifact.name)
    print("Built v" + version + ":")
    print("  " + str(DIST / "itsjustahug.zip") + " (R36S / ArkOS)")
    print("  " + str(DIST / "itsjustahug.love") + " (desktop; LÖVE 11.5 required)")


if __name__ == "__main__":
    main()
