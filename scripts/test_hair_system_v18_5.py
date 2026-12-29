#!/usr/bin/env python3
"""Chand Eze v18.5 hair system tests — run INSIDE Blender:
  blender -b --python scripts/test_hair_system_v18_5.py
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
check('version 18.5', "VERSION = '18.5.0'" in SRC)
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
# ---- v18.5 static checks ----
check('colour fix: HSV saturation node in engine',
      'ShaderNodeHueSaturation' in ENG and '_mat_hsv' in ENG
      and "hsv_saturation" in ENG)
check('side lattice fix: coherent phase (no per-strand random phase)',
      'PHASE_WAVELENGTH' in ENG and 'count_side_crossings' in ENG
      and 'phase_axis' in ENG)
check('rear tubes replace back panel sphere',
      'rear_tubes' in ENG and 'H12_back_panel' not in ENG)
check('selective crown flyaways (8%)',
      'CROWN_FLYAWAY_FRACTION = 0.08' in ENG)
check('adaptive strand points (9/11/13)',
      'npts_base' in ENG and 'npts = 13 if' in ENG)
# ---- v18.5 static checks ----
check('v18.5 colour: base #A66E2E hsv 1.3, mid #755636 hsv 1.5',
      "'base': '#A66E2E'" in ENG and "'mid': '#755636'" in ENG
      and "'base': 1.3" in ENG and "'mid': 1.5" in ENG)
check('v18.5 crown root_min_nz 0.45 (rim-edge roots out)',
      any(z[0] == 'crown' and z[7] == 0.45 for z in hhe.CLUMP_ZONES))
check('v18.5 rim bend-down in _strand_points',
      'bend_down' in ENG and 'bend_down * length' in ENG)
check('v18.5 side per-strand jitter (phase/wave/flow)',
      'strand_wave_scale' in ENG and 'phase_jit' in ENG)
check('v18.5 rear groove width 0.085 + darker groove material',
      'rear_groove_width = 0.085' in ENG and "'groove': '#1A0D03'" in ENG)
check('v18.5 bangs mixed sweep (negative and positive)',
      'bangs_sweep_min' in ENG and 'bangs_sweep_std' in ENG)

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

# 2b. v18.5 geometry checks on the same build (stats from section 2)
sc_total = stats['side_crossings']['total']
check('v18.5 side lattice: crossings < 400 (v18.3 baseline 2568, v18.4 159)',
      sc_total < 400, 'side_crossings total=%d (L=%d R=%d)' % (
          sc_total, stats['side_crossings']['side_L']['crossings'],
          stats['side_crossings']['side_R']['crossings']))
# v18.5 fix 1: side strands must actually VARY (not one uniform comb).
# Per-strand chord deviation from the root->tip line: in v18.4 the fixed
# wave amplitude made deviations cluster tightly; v18.5 varies wave
# amplitude 0.5-1.5x + phase jitter, so the spread (CV = sd/mean) must
# be clearly > 0.3.
def _chord_dev(pts):
    a = Vector(pts[0]); b = Vector(pts[-1])
    ab = b - a
    if ab.length < 1e-6:
        return 0.0
    abn = ab.normalized()
    return max((Vector(p) - a - abn * (Vector(p) - a).dot(abn)).length
               for p in pts)
_devs = []
for spn in groom2.data.splines:
    _pts = [Vector(p.co[:3]) for p in spn.points]
    if abs(_pts[0].x) > 0.42:
        _devs.append(_chord_dev(_pts))
import statistics as _st
_dev_mean = _st.mean(_devs) if _devs else 0.0
_dev_sd = _st.pstdev(_devs) if len(_devs) > 1 else 0.0
_dev_cv = (_dev_sd / _dev_mean) if _dev_mean > 0 else 0.0
check('v18.5 side strand shape varies (chord-deviation CV > 0.3)',
      _dev_cv > 0.3,
      'n=%d mean=%.4f sd=%.4f CV=%.2f' % (len(_devs), _dev_mean, _dev_sd, _dev_cv))
# v18.5 fix 2: no tip above the cap silhouette (z 3.56)
check('v18.5 rim spikes: 0 tips above cap silhouette z 3.57',
      stats.get('rim_spike_tips') == 0,
      'rim_spike_tips=%s max_tip_z=%s' % (stats.get('rim_spike_tips'),
                                          stats.get('rim_spike_max_tip_z')))
# v18.5 fix 3: rear groove width >= 0.08
check('v18.5 rear groove width >= 0.08',
      (stats.get('rear_groove_width') or 0) >= 0.08,
      'rear_groove_width=%s' % stats.get('rear_groove_width'))
# v18.5 fix 4: bangs depth spread >= 0.10 + mixed sweep directions
check('v18.5 bangs depth spread >= 0.10 (v18.4: 0.06)',
      (stats.get('bangs_depth_spread') or 0) >= 0.10,
      'bangs_depth_spread=%s' % stats.get('bangs_depth_spread'))
check('v18.5 bangs sweep mixed L/R (min < 0 < max) and std > 0.08',
      (stats.get('bangs_sweep_std') or 0) > 0.08
      and (stats.get('bangs_sweep_range') or (0, 0))[0] < 0
      and (stats.get('bangs_sweep_range') or (0, 0))[1] > 0,
      'sweep std=%s range=%s' % (stats.get('bangs_sweep_std'),
                                 stats.get('bangs_sweep_range')))
# v18.5 fix 6: G08/G09 shortened — their lowest vertex must stay >= 3.20
_g08z = min((Vector(v.co).z for o in bpy.data.objects
             if o.name in ('G08_groove', 'G09_groove') for v in o.data.vertices),
            default=None)
check('v18.5 stray groove G08/G09 ends high on cap (min z >= 3.20)',
      _g08z is not None and _g08z >= 3.20, 'G08/G09 min vertex z=%s' % _g08z)
# v18.5 fix 1b: H16 side lock split into two thinner locks per side
_h16 = [o.name for o in bpy.data.objects if o.name.startswith('H16')]
check('v18.5 side lock H16 split (4 objects: H16a/b x L/R)',
      len(_h16) == 4, 'H16 objects=%s' % sorted(_h16))
check('v18.5 crown flyaways selective (<= 12% of crown strands)',
      stats['crown_flyaway_pct'] <= 12.0,
      'flyaway %d = %.1f%% of crown' % (stats['crown_flyaway_created'],
                                        stats['crown_flyaway_pct']))
check('v18.5 adaptive points: side 9, crown 11 (2B)',
      stats['points_per_strand'].get('side_L') == 9
      and stats['points_per_strand'].get('crown') == 11,
      str(stats['points_per_strand']))
check('v18.5 rear primary tubes = 4 (not a panel sphere)',
      stats.get('rear_primary_tubes') == 4,
      'rear_primary_tubes=%s' % stats.get('rear_primary_tubes'))
check('v18.5 bangs depth stagger > 0.02 (kept; v18.5 raises it to 0.10)',
      (stats.get('bangs_depth_spread') or 0) > 0.02,
      'bangs_depth_spread=%s' % stats.get('bangs_depth_spread'))

# 2c. rounded tube top: first ring radius < 60% of mid-ring radius
clear_scene()
root = dummy_root()
_lock = hhe.curved_lock('TestLock', [(0, 0, 3.3), (0, -0.1, 3.4), (0, -0.2, 3.3)],
                        .20, .025, .10, .02, hm['mid'], Vector((1, 0, 0)))
_verts = [Vector(v.co) for v in _lock.data.vertices]
_ring = 8
_first = max((v - Vector((0, 0, 3.3))).length for v in _verts[0:_ring])
_mid = max((v - Vector((0, -0.1, 3.35))).length for v in _verts[6 * _ring:7 * _ring])
check('v18.5 rounded tube top: first-ring radius < 60% of mid-ring',
      _first < 0.6 * _mid, 'first=%.4f mid=%.4f ratio=%.2f' % (_first, _mid, _first / _mid))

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
