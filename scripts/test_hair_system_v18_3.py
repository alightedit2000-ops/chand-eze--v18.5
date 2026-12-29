#!/usr/bin/env python3
"""Chand Eze v18.3 hair system tests — run INSIDE Blender:
  blender -b --python scripts/test_hair_system_v18_3.py
Static checks (version, engine present, stock groom kept, dispatch rule,
legacy WebGL untouched) PLUS real Blender geometry checks: facial mask
count 0 on the repaired stock groom and on hybrid strands, texture
profiles 1A/3B/4C actually changing geometry (max lateral offset + clump
bend), identity root-hash stable across two builds and changed by a new
seed. Prints PASS/FAIL per check; exits 1 on any FAIL."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector

import blender_renderer_v18 as v18
import hybrid_hair_engine as hhe

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'blender_renderer_v18.py'), encoding='utf-8').read()
ENG = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'hybrid_hair_engine.py'), encoding='utf-8').read()
results = []

def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS' if ok else 'FAIL') + ' | ' + name + (' | ' + str(detail) if detail else ''))

# ---- static checks ----
check('version 18.3', "VERSION = '18.3.0'" in SRC)
check('hybrid engine file present', 'hybrid_hair_engine' in SRC and 'build_hybrid_hair' in ENG)
check('dispatch rule hybrid/anime', "system == 'hybrid_hair_engine'" in SRC and "hair_style == 'anime'" in SRC)
check('stock create_hair_groom kept', 'def create_hair_groom' in SRC)
check('stock facial mask present', '_in_face_region' in SRC)
check('stock flat-shelf clamp removed', 'tip_pt.z = max(tip_pt.z' not in SRC)
check('legacy WebGL untouched (no HAIR6 reactivation)',
      'HAIR6' not in SRC and 'style3d' not in SRC)
check('identity lock file support', 'hair_identity_lock.json' in SRC and 'resolve_locked_identity' in ENG)
check('mouth driver retained', 'mouth_viseme_driver' in SRC)
check('texture profiles 1A-4C table', all(("'%s'" % p) in ENG for p in
      ('1A', '1B', '1C', '2A', '2B', '2C', '3A', '3B', '3C', '4A', '4B', '4C')))

# ---- geometry checks (real Blender objects, no render) ----
def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def dummy_root():
    r = bpy.data.objects.new('CHAR_test', None)
    bpy.context.collection.objects.link(r)
    return r

IDENT = {'system': 'hybrid_hair_engine', 'character_id': 'dimas',
         'style': 'anime', 'texture_type': '2B', 'seed': 184201,
         'strand_count': 7000, 'density': 'very_dense', 'color': '#D9C9A8',
         'coverage_angle': 2.12, 'strand_radius': 0.0028, 'locked': True}

# 1. stock groom (repaired): roots in face region must be 0 (counted from bpy splines)
clear_scene()
root = dummy_root()
mats = v18.make_materials()
groom = v18.create_hair_groom(root, (0, .025, 3.22), mats, 'long', dict(IDENT))
face_roots = 0
for spn in groom.data.splines:
    p0 = Vector(spn.points[0].co[:3])
    if hhe.in_forbidden_region(p0):
        face_roots += 1
check('stock groom facial mask: roots in face region = 0', face_roots == 0,
      'splines=%d face_roots=%d' % (len(groom.data.splines), face_roots))

# 2. hybrid strands: mask 0 + bangs tip floor
clear_scene()
root = dummy_root()
hm = hhe.hybrid_hair_materials()
hair_root, groom2, stats = hhe.build_hybrid_hair(root, mats, dict(IDENT), lock_path=None, hm=hm)
check('hybrid strands: roots in face region = 0',
      stats['roots_in_face_region'] == 0,
      'created=%d face=%d' % (stats['strand_created'], stats['roots_in_face_region']))
bangs_min = stats['min_tip_z_per_zone'].get('bangs')
check('hybrid bangs tips above brow (min tip z >= 3.10)',
      bangs_min is not None and bangs_min >= 3.10, 'min_tip_z bangs=%s' % bangs_min)
side_min = min([v for k, v in stats['min_tip_z_per_zone'].items()
                if k in ('side_L', 'side_R') and v is not None])
check('hybrid side tips above chin floor (min tip z >= 2.55)',
      side_min >= 2.55, 'min_tip_z side=%s' % side_min)
back_min = stats['min_tip_z_per_zone'].get('back')
check('hybrid back tips above back floor (min tip z >= 2.31)',
      back_min is not None and back_min >= 2.31, 'min_tip_z back=%s' % back_min)

# 3. texture profiles change REAL geometry (strand lateral offset + clump bend)
def strand_lat(profile_name):
    prof = hhe.texture_profile(profile_name)
    pts, mx = hhe._strand_points(Vector((0, 0, 3.3)), Vector((0, 1, 0)),
                                 Vector((0, 0, 1)), 0.30, prof, 0.7)
    return mx
lat = {p: strand_lat(p) for p in ('1A', '3B', '4C')}
check('texture 1A vs 3B vs 4C: strand lateral offset differs',
      lat['1A'] < 0.001 and lat['3B'] > 0.01 and lat['4C'] > 0.01,
      'max lateral offset 1A=%.4f 3B=%.4f 4C=%.4f' % (lat['1A'], lat['3B'], lat['4C']))
def clump_bend(profile_name):
    prof = hhe.texture_profile(profile_name)
    ctrl = [(0, 0, 3.3), (0, -0.1, 3.4), (0, -0.2, 3.3)]
    bent = hhe._apply_bend(ctrl, prof['bend'], (0, 0, -1))
    return (Vector(bent[1]) - Vector(ctrl[1])).length
bend = {p: clump_bend(p) for p in ('1A', '3B', '4C')}
check('texture 1A vs 3B vs 4C: clump bend differs',
      bend['1A'] == 0.0 and bend['3B'] > 0.05 and bend['4C'] > bend['3B'],
      'bend offset 1A=%.4f 3B=%.4f 4C=%.4f' % (bend['1A'], bend['3B'], bend['4C']))

# 4. identity hash: same identity twice -> identical; new seed -> different
clear_scene()
root = dummy_root()
_, _, s1 = hhe.build_hybrid_hair(root, mats, dict(IDENT), lock_path=None, hm=hm)
h1 = s1['root_hash']
clear_scene()
root = dummy_root()
_, _, s2 = hhe.build_hybrid_hair(root, mats, dict(IDENT), lock_path=None, hm=hm)
h2 = s2['root_hash']
check('identity hash stable across two builds', h1 == h2, h1[:16] + '...')
ident3 = dict(IDENT); ident3['seed'] = 999331; ident3['character_id'] = 'dimas_seed2'
clear_scene()
root = dummy_root()
_, _, s3 = hhe.build_hybrid_hair(root, mats, ident3, lock_path=None, hm=hm)
check('identity hash changes with new seed', s3['root_hash'] != h1,
      'seed 184201 %s... vs seed 999331 %s...' % (h1[:12], s3['root_hash'][:12]))
check('same strand count for same identity', s1['strand_created'] == s2['strand_created'],
      '%d == %d' % (s1['strand_created'], s2['strand_created']))

print('---')
fails = [n for n, ok, _ in results if not ok]
print('TOTAL %d checks, %d FAIL' % (len(results), len(fails)))
if fails:
    raise SystemExit(1)
