"""CPU render denoising for Blender builds without integrated OIDN."""

import os, sys

sys.path.insert(0, os.environ["OIDN_PATH"])
import oidn as o, numpy as np
from PIL import Image

x = np.asarray(Image.open(sys.argv[1]).convert("RGB"), dtype=np.float32) / 255
h, w, _ = x.shape
y = np.empty_like(x)
d = o.NewDevice()
o.CommitDevice(d)
f = o.NewFilter(d, "RT")
for name, data in [("color", x), ("output", y)]:
    o.SetSharedFilterImage(f, name, data, o.FORMAT_FLOAT3, w, h)
o.CommitFilter(f)
o.ExecuteFilter(f)
assert not o.GetDeviceError(d)
Image.fromarray(np.uint8(np.clip(y * 255 + 0.5, 0, 255))).save(sys.argv[1])
o.ReleaseFilter(f)
o.ReleaseDevice(d)
