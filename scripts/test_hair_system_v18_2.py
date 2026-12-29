#!/usr/bin/env python3
"""Static regression checks for Chand Eze Advanced Human Hair System."""
from pathlib import Path
import ast

SOURCE = Path(__file__).with_name("blender_renderer_v18.py")
src = SOURCE.read_text(encoding="utf-8")
ast.parse(src)
checks = {
    "version 18.2": "VERSION = '18.2.0'" in src,
    "7000 strand default": "identity.get('strand_count', 7000)" in src,
    "scalp distribution": "max_theta" in src and "golden" in src,
    "single multi-spline groom": "curve.splines.new('POLY')" in src,
    "identity lock metadata": "hair_identity_locked" in src,
    "legacy 34 strand loop removed": "range(34)" not in src,
    "mouth driver retained": "mouth_viseme_driver" in src,
}
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " | " + name)
if not all(checks.values()):
    raise SystemExit(1)
