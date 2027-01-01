"""Reproduce the public SOUL distribution from tracked source assets."""
from pathlib import Path
import shutil, subprocess, sys
root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
if dist.exists():
    shutil.rmtree(dist)
shutil.copytree(root / 'source/public', dist)
subprocess.run([sys.executable, str(root/'source/build.py')], check=True)
subprocess.run([sys.executable, str(root/'scripts/version_assets.py')], check=True)
subprocess.run([sys.executable, str(root/'source/manifest.py')], check=True)
