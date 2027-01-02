"""Extract robust depth ranges from Hans' isolated GLB, in sheet units."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

p = Path(sys.argv[1])
s = trimesh.load(p)
v = s.to_geometry().vertices * 640
rows = {}
for h in range(5, 200, 10):
    a = v[abs(v[:, 1] - h) < 3]
    rows[h] = np.round(np.percentile(a[:, 2], [1, 99]), 1).tolist()
Path("guide.json").write_text(
    json.dumps(
        dict(
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            triangles=len(s.triangles),
            depth=rows,
        ),
        indent=2,
    )
)
