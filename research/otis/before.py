"""Replay the unmodified first draft locally with its original neck pivot."""

import subprocess
import sys
import tempfile
from pathlib import Path

rev = "c42efc3e354265160ace1b56e5a0e2f32d773c41"


def original(name):
    return subprocess.check_output(["git", "show", f"{rev}:research/otis/{name}"])


with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    for file in (
        "portrait.glb",
        "light.glb",
        "viewer.js",
        "index.html",
        "baseline.json",
        "render.py",
    ):
        (d / file).write_bytes(original(file))
    assert original("baseline.json") == Path("baseline.json").read_bytes()
    # Every camera and light setting in both viewers is identical.
    assert (
        original("viewer.js").split(b"async function load")[0]
        == Path("viewer.js").read_bytes().split(b"async function load")[0]
    )
    (d / "node_modules").symlink_to(
        Path("node_modules").resolve(), target_is_directory=True
    )
    subprocess.run([sys.executable, "render.py"], cwd=d, check=True)
    for path in (d / "proof").glob("*.png"):
        (Path("proof") / ("before-" + path.name)).write_bytes(path.read_bytes())
