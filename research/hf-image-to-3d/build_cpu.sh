#!/usr/bin/env bash
set -euo pipefail
umask 022
HERE=$(cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
WORK=${1:-$(mktemp -d)}
mkdir -p "$WORK"; WORK=$(cd "$WORK" && pwd)
RES=$(python3 - "$HERE/build-request.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1])); assert set(r)=={'character','resolution','request'} and r['character']=='otis' and r['resolution'] in (128,256) and isinstance(r['request'],str) and len(r['request'])<=80, 'invalid build request'; print(r['resolution'])
PY
)
check(){ printf '%s  %s\n' "$1" "$2" | sha256sum --check --strict; }
fetch(){ curl --fail --location --silent --show-error --retry 2 --connect-timeout 20 --max-time 240 "$1" -o "$2"; }
check 41ec9adfa80027a0b9ae3eb2a0511be1fc42cc36cf7822a97d9d7037b564b9c4 "$ROOT/references/otis-reference.jpg"
cp "$HERE"/{prepare,mask_direct,pilot}.py "$WORK/"
cd "$WORK"; mkdir -p weights out
python3 -m venv venv
venv/bin/python -m pip install --disable-pip-version-check --index-url https://download.pytorch.org/whl/cpu 'torch==2.6.0'
venv/bin/python -m pip install --disable-pip-version-check 'numpy==1.26.4' 'omegaconf==2.3.0' 'Pillow==11.3.0' 'einops==0.7.0' 'transformers==4.35.0' 'trimesh==4.0.5' 'huggingface-hub==0.17.3' 'imageio==2.39.0' 'rembg==2.0.69' 'onnxruntime==1.32.0' 'opencv-python-headless==4.11.0.86' 'scikit-image==0.26.0'
CODE=107cefdc244c39106fa830359024f6a2f1c78871
fetch "https://codeload.github.com/VAST-AI-Research/TripoSR/tar.gz/$CODE" source.tar.gz
check bcb414550dcfcb9f5ea6a7b9c12f2bbff889f5b4a564a493178393360d9034ec source.tar.gz
tar -xzf source.tar.gz
MODEL=5b521936b01fbe1890f6f9baed0254ab6351c04a
fetch "https://huggingface.co/stabilityai/TripoSR/resolve/$MODEL/config.yaml" weights/config.yaml
fetch "https://huggingface.co/stabilityai/TripoSR/resolve/$MODEL/model.ckpt" weights/model.ckpt
fetch "https://huggingface.co/facebook/dino-vitb16/resolve/f205d5d8e640a89a2b8ef0369670dfc37cc07fc2/config.json" dino-config.json
fetch "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx" weights/u2netp.onnx
check 74ca708ce086bf68e97709ea6b3d91f14717921c04691e84043f0eb8fcc68e62 weights/config.yaml
check 429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee weights/model.ckpt
check b87c0270b97db085fd82cf114a761fd0f62ae7914fbd407c752a2260646b689c dino-config.json
check 309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8 weights/u2netp.onnx
if [[ ${SOUL_SETUP_ONLY:-0} == 1 ]]; then exit 0; fi
venv/bin/python - "$ROOT/references/otis-reference.jpg" <<'PY'
from PIL import Image
import sys
Image.open(sys.argv[1]).crop((26,8,355,434)).save('otis-front-original-crop.png')
PY
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 HF_HUB_OFFLINE=1 TRANSFORMERS_CACHE="$WORK/cache" PYTHONUNBUFFERED=1
venv/bin/python prepare.py
venv/bin/python mask_direct.py
TSR_RESOLUTION="$RES" venv/bin/python pilot.py | tee out/pilot.log
cp otis-triposr-baseline.glb pilot-report.json otis-input-rembg.png out/
(cd out && sha256sum *.glb *.json *.png > SHA256SUMS)
