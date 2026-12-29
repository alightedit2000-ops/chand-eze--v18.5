#!/usr/bin/env python3
"""Chand Eze v18.5 — Hybrid Hair Engine (Blender 4.0.2, EEVEE).

v18.5 refinement of the v18.4 engine (same dispatch, same identity lock,
same clump+strand hybrid concept). Fixes vs v18.4 (see
evidence/TEST_LOG_HAIR_V18_5.md):
  (1) side-strand lattice: coherent wave phase per zone (phase from root
      position, not independent random per strand) + much lower side wave
      amplitude/frequency, so neighbours run parallel instead of crossing;
      measured by a side-projection crossing count (v18.3 baseline: 2568).
  (2) bangs: staggered depth/length/curvature per lock (no scale row),
      fewer + shorter bangs strands so the mat no longer hides the clumps.
  (3) rear: back panel sphere replaced by 4 overlapping curved rear tubes
      following growth direction + 2 extra crossing back locks + grooves
      seated ON the rear tubes; rounded tube tops (no flat-top paddles).
  (4) crown: flyaways selective (8% of crown strands, short, low lift);
      the rest lie flat (lift x0.35). Flyaway count recorded in stats.
  (5) colour: HSV-node saturation boost in the material (a real material
      fix — uniform hex compensation was proven insufficient in v18.3);
      measured swatch winners: base #9A6526 hsv 1.2 -> (194,164,113),
      mid #6B4E2E hsv 1.6 -> (180,147,93) vs reference lit (200,151,112).
  (6) performance: adaptive points per strand by zone/texture (9 where
      curvature is low, 11 normal, 13 for curly/coily) + lower strand
      counts in over-dense zones (crown/bangs 900->650, back 700->600,
      side 400->350) with coverage verified in all 4 views.
v18.5 fixes vs v18.4 (see evidence/TEST_LOG_HAIR_V18_5.md):
  (1) side curtain comb: per-strand length/curvature/flow jitter
      (deterministic, seeded) instead of one uniform coherent phase;
      side clump H16 split into two thinner varied locks, H15 narrowed.
      Lattice re-measured with the same algorithm (v18.4: 159).
  (2) crown rim spikes: bend-down on the tail of rim strands rooted
      above z 3.50 + crown root_min_nz 0.35 -> 0.45 (rim-edge roots out).
  (3) rear tubes narrowed (0.18/0.20 -> 0.14/0.16), staggered/asymmetric;
      rear grooves wider (>=0.08), prouder, darker groove material.
  (4) bangs: mixed left/right sweep per lock, depth spread 0.06 -> 0.12.
  (5) colour: base #A66E2E hsv 1.3, mid #755636 hsv 1.5 — brighter, same
      gap; swatch round 2 (work/colour_swatch_v18_5b.py) D5.
  (6) stray 'strand' in front of the forehead identified by projection
      (diag5): it is groove G08/G09 (side cap groove), NOT a strand —
      shortened so its tip stays high on the cap, inside the silhouette.
"""
import bpy, math, json, os, hashlib, random
from mathutils import Vector

import blender_renderer_v18 as v18

VERSION = '18.5.0'

# ---------------------------------------------------------------- constants
HEAD_CENTRE = Vector((0, -0.01, 2.83))
HEAD_RADII = (.47, .405, .59)
BROW_Z = 3.10            # brow curve sits at z 3.10-3.13; eye top at ~3.03
FACE_Y = -0.25           # face region: front y < FACE_Y and z < 2.95
FACE_Z = 2.95
EYE_BOXES = [            # (centre, half-extents); pupils must never be crossed
    (Vector((-0.19, -0.365, 2.94)), Vector((0.17, 0.10, 0.11))),
    (Vector((0.19, -0.365, 2.94)), Vector((0.17, 0.10, 0.11))),
]
# Zone tip floors (strand tips are shortened, never allowed below these).
TIP_FLOOR = {'bangs': 3.11, 'side_L': 2.56, 'side_R': 2.56, 'back': 2.31}

def in_face_region(p):
    """Face region: front of the head below the brow line."""
    return p.y < FACE_Y and p.z < FACE_Z

def in_eye_box(p):
    for c, h in EYE_BOXES:
        if (abs(p.x - c.x) <= h.x and abs(p.y - c.y) <= h.y
                and abs(p.z - c.z) <= h.z):
            return True
    return False

def in_forbidden_region(p):
    return in_face_region(p) or in_eye_box(p)

# ------------------------------------------------------- texture profiles
# Every profile changes REAL geometry: clump bend (offset of the middle
# Bezier control point, fraction of lock chord) AND strand shape
# (sine wave amplitude/frequency, helix curl radius/turns, zigzag).
TEXTURE_PROFILES = {
    # straight
    '1A': dict(bend=0.00, wave_amp=0.000, wave_freq=0.0, curl_r=0.000, curl_turns=0.0, zig_amp=0.000, zig_turns=0.0),
    '1B': dict(bend=0.05, wave_amp=0.004, wave_freq=1.0, curl_r=0.000, curl_turns=0.0, zig_amp=0.000, zig_turns=0.0),
    '1C': dict(bend=0.10, wave_amp=0.008, wave_freq=1.5, curl_r=0.000, curl_turns=0.0, zig_amp=0.000, zig_turns=0.0),
    # wavy (frequencies kept low: with 13 points per strand, freq 2.5 gave
    # zigzag aliasing in v18.3 C2 — 2.4 points per cycle renders as wire)
    '2A': dict(bend=0.15, wave_amp=0.010, wave_freq=1.0, curl_r=0.000, curl_turns=0.0, zig_amp=0.000, zig_turns=0.0),
    '2B': dict(bend=0.20, wave_amp=0.012, wave_freq=1.5, curl_r=0.000, curl_turns=0.0, zig_amp=0.000, zig_turns=0.0),
    '2C': dict(bend=0.28, wave_amp=0.016, wave_freq=2.0, curl_r=0.000, curl_turns=0.0, zig_amp=0.000, zig_turns=0.0),
    # curly
    '3A': dict(bend=0.30, wave_amp=0.008, wave_freq=1.5, curl_r=0.008, curl_turns=0.5, zig_amp=0.000, zig_turns=0.0),
    '3B': dict(bend=0.35, wave_amp=0.010, wave_freq=2.0, curl_r=0.012, curl_turns=1.0, zig_amp=0.000, zig_turns=0.0),
    '3C': dict(bend=0.40, wave_amp=0.012, wave_freq=2.5, curl_r=0.016, curl_turns=1.5, zig_amp=0.000, zig_turns=0.0),
    # coily / zigzag
    '4A': dict(bend=0.45, wave_amp=0.000, wave_freq=0.0, curl_r=0.012, curl_turns=2.0, zig_amp=0.000, zig_turns=0.0),
    '4B': dict(bend=0.50, wave_amp=0.000, wave_freq=0.0, curl_r=0.010, curl_turns=2.5, zig_amp=0.006, zig_turns=2.5),
    '4C': dict(bend=0.55, wave_amp=0.000, wave_freq=0.0, curl_r=0.008, curl_turns=3.0, zig_amp=0.010, zig_turns=3.0),
}

def texture_profile(name):
    key = str(name or '2B').upper()
    if key not in TEXTURE_PROFILES:
        raise ValueError('unknown texture_type %r (want 1A-4C)' % name)
    return dict(TEXTURE_PROFILES[key])

# ------------------------------------------------------------- materials
# MEASURED 2026-12-29 (work/colour_swatch.py + colour_swatch2.py, same
# lights/background as the v18.2 harness, EEVEE + AgX):
# Reference hair (sampled from Screenshot_20261229-010746.jpg): lit
# (200,151,112) #CB9770, top-lit (207,170,115), shadow (185,138,96) —
# R-B gap ~70-90. A uniform compensation factor CANNOT reach that hue:
# input #D9C9A8 (gap 49) renders (201,198,193) gap 8; x0.78 #B49A6E
# renders (196,189,179) gap 17; even #6B4E2E (gap 61) renders only
# (177,162,143) gap 34. AgX + the 250/100/180 lights crush saturation.
# So the engine uses EXPLICIT warm hexes (measured in swatch #2):
# base #7A5C38 -> rendered (182,169,152) gap 30; mid #6B4E2E ->
# (177,162,143) gap 34. The result is a warm taupe, visibly blonde
# (not white), but HONEST LIMIT: it is still lighter and less saturated
# than the reference and does NOT equal the input hex #D9C9A8.
# Strands use the darker mid hex: thin curves blow out brighter than mesh.
MATERIAL_TUNING = {
    'roughness': 0.55,
    'strand_bevel_depth': 0.0028,
    'input_hex': {'base': '#D9C9A8', 'mid': '#C2AE8A',
                  'shadow': '#8A7A5E', 'root': '#6B5B45'},
    # render_hex + hsv_saturation per role: the Principled Base Color
    # passes through a Hue/Saturation node (v18.4 colour fix — a real
    # material change, not another uniform hex factor).
    # v18.5: base #A66E2E hsv 1.3 (swatch round 2 D5: lit (199,168,114)
    # gap 85 vs ref lit (200,151,112) gap 88); mid lightened to #755636
    # hsv 1.5. v18.4 base #9A6526 hsv 1.2 rendered cap (183,151,91) --
    # right gap but too dark/amber vs the ash-blonde reference.
    # v3 tried base #B07030 hsv 1.35 (swatch D4) because the v2 cap
    # patch had not brightened -- but the rendered cap did NOT move
    # either ((186,148,81) gap 105 vs v2 (182,149,90) gap 92): three
    # different base hexes all land the cap at ~(183,150,88), so the cap
    # patch is lighting-limited, not hex-limited. v4 reverts base/mid
    # to the v2 values (best measured: cap gap 92 in band, bangs
    # (198,165,107) near target) and keeps groove #1A0D03 + top jitter.
    # Groove #3A2410 rendered (181,147,101) -- hexcol returns sRGB
    # values that Blender reads as linear, so every hex renders ~2x
    # brighter than nominal; #1A0D03 was PROVEN to read as dark stripes
    # (diag15: clear dark dip (96,63,14) vs tube (208,179,130)).
    'render_hex': {'base': '#A66E2E', 'mid': '#755636',
                   'shadow': '#54381E', 'root': '#4A2F18',
                   'groove': '#1A0D03'},
    'hsv_saturation': {'base': 1.3, 'mid': 1.5, 'shadow': 1.6, 'root': 1.6,
                       'groove': 1.4},
    # v18.4 measured on thick cylinders, same lights (work/colour_swatch5.py):
    # base (194,164,113) gap 81 vs ref lit (200,151,112); mid (180,147,93)
    # gap 87 vs ref shadow (185,138,96); shadow (171,129,54) gap 117.
    # v18.5 swatch round 2 (work/colour_swatch_v18_5b.py, lit-decile):
    # base #A66E2E hsv 1.3 -> (199,168,114) gap 85 (v18.4: (196,168,120)
    # gap 76); mid #755636 hsv 1.5 not re-swatched, strands use mid.
    'rendered_rgb_measured': {'base': (199, 168, 114), 'mid': (180, 147, 93),
                              'shadow': (171, 129, 54)},
}

def _comp(hexcol):
    return v18.hexcol(hexcol)

def _mat_hsv(name, color, rough, sat):
    """v18.mat plus a Hue/Saturation node on Base Color (v18.4 colour
    fix). sat=None -> plain material (no node)."""
    m = v18.mat(name, color, rough)
    if sat is not None:
        nt = m.node_tree
        bs = nt.nodes.get('Principled BSDF')
        hsv = nt.nodes.new('ShaderNodeHueSaturation')
        hsv.inputs['Saturation'].default_value = sat
        hsv.inputs['Color'].default_value = color
        nt.links.new(hsv.outputs['Color'], bs.inputs['Base Color'])
    return m

def hybrid_hair_materials():
    h = MATERIAL_TUNING['render_hex']
    s = MATERIAL_TUNING['hsv_saturation']
    r = MATERIAL_TUNING['roughness']
    return {
        'base': _mat_hsv('Hybrid hair base', _comp(h['base']), r, s['base']),
        'mid': _mat_hsv('Hybrid hair mid', _comp(h['mid']), r, s['mid']),
        'shadow': _mat_hsv('Hybrid hair shadow', _comp(h['shadow']), .60, s['shadow']),
        'root': _mat_hsv('Hybrid hair root', _comp(h['root']), .60, s['root']),
        # v18.5: dedicated darker groove material so rear grooves read
        # against the tubes (v18.4 grooves were 'shadow', too close to
        # the tube colour to see in still A).
        'groove': _mat_hsv('Hybrid hair groove', _comp(h['groove']), .60, s['groove']),
    }

# -------------------------------------------------------- geometry helpers
def _bezier(pts, t):
    """Quadratic (3 pts) or cubic (4 pts) Bezier point."""
    pts = [Vector(p) for p in pts]
    if len(pts) == 3:
        a, b, c = pts
        return (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c
    a, b, c, d = pts
    return ((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b
            + 3 * (1 - t) * t ** 2 * c + t ** 3 * d)

def _apply_bend(ctrl, bend, bend_dir):
    """Offset middle control point(s) by bend * chord length along bend_dir.
    This is how texture_type bends clump geometry (repair e)."""
    if bend <= 0 or bend_dir is None:
        return [Vector(p) for p in ctrl]
    ctrl = [Vector(p) for p in ctrl]
    chord = (ctrl[-1] - ctrl[0]).length
    off = Vector(bend_dir).normalized() * (bend * chord)
    if len(ctrl) == 3:
        ctrl[1] = ctrl[1] + off
    else:
        ctrl[1] = ctrl[1] + off * 0.7
        ctrl[2] = ctrl[2] + off * 0.7
    return ctrl

def curved_lock(name, ctrl, w_top, w_tip, th_top, th_tip, mat, wdir_hint,
                samples=12, ring=8, bend=0.0, bend_dir=None):
    """Curved tapered tube along a Bezier path (NOT a flat prism).
    Elliptical cross-section: width w(t) tapering to a pointed tip
    (w_tip .015-.03), thickness th(t). Returns the mesh object."""
    ctrl = _apply_bend(ctrl, bend, bend_dir)
    wdir_hint = Vector(wdir_hint)
    pts = []
    for i in range(samples + 1):
        t = i / samples
        pts.append(_bezier(ctrl, t))
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = i / samples
        if i == 0:
            tan = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tan = (pts[-1] - pts[-2]).normalized()
        else:
            tan = (pts[i + 1] - pts[i - 1]).normalized()
        # v18.4: ROUNDED TOP — the tube starts at ~30% of its top width
        # and swells to full width by t=0.20 (smoothstep), so no lock has
        # a flat disc top (v18.3 backlocks read as flat-topped paddles).
        # Tip taper unchanged (pointed tip w_tip .015-.03).
        u = min(1.0, t / 0.20)
        round_top = 0.30 + 0.70 * (u * u * (3 - 2 * u))
        w = (w_top + (w_tip - w_top) * (t ** 1.4)) * round_top
        th = (th_top + (th_tip - th_top) * (t ** 1.4)) * round_top
        wdir = wdir_hint - tan * wdir_hint.dot(tan)
        if wdir.length < 1e-4:
            wdir = Vector((1, 0, 0)) - tan * tan.x
        wdir.normalize()
        tdir = tan.cross(wdir).normalized()
        for k in range(ring):
            a = 2 * math.pi * k / ring
            verts.append(tuple(p + wdir * (math.cos(a) * w / 2)
                               + tdir * (math.sin(a) * th / 2)))
    for i in range(samples):
        for k in range(ring):
            a = i * ring + k
            b = i * ring + (k + 1) % ring
            c = (i + 1) * ring + (k + 1) % ring
            d = (i + 1) * ring + k
            faces.append((a, b, c, d))
    # caps: flat fan to centre point (tip ring is near-pointed already)
    base_c = len(verts); verts.append(tuple(pts[0]))
    tip_c = len(verts); verts.append(tuple(pts[-1]))
    for k in range(ring):
        faces.append((base_c, (k + 1) % ring, k))
        faces.append((tip_c, samples * ring + k, samples * ring + (k + 1) % ring))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    v18.assign(o, mat); v18.smooth(o)
    return o

def ellipsoid_surface_point(centre, radii, direction, offset=0.0):
    """Point on an ellipsoid surface along `direction`, pushed out along the
    ellipsoid normal by `offset` (used to seat grooves ON clump surfaces)."""
    d = Vector(direction).normalized()
    n = Vector((d.x / radii[0], d.y / radii[1], d.z / radii[2])).normalized()
    return (Vector(centre) + Vector((radii[0] * d.x, radii[1] * d.y, radii[2] * d.z))
            + n * offset)

def clump_sphere(name, loc, scale, rot, mat):
    o = v18.uv(name, loc, scale, mat, 32, 20)
    o.rotation_mode = 'XYZ'; o.rotation_euler = rot
    return o

# ------------------------------------------------------------ clump layout
def build_primary_clumps(root, hm, profile):
    """Large layered volume: bent sphere masses + curved sweep locks draped
    over the cap (breaks the v18.2 balloon-smooth crown)."""
    clumps = []
    bend = profile['bend']
    X = Vector((1, 0, 0)); Y = Vector((0, 1, 0))
    def add(o):
        v18.parent_keep(o, root); clumps.append(o); return o
    # masses (same head, cap shifted back as in v18.2 v2 so it never
    # becomes a helmet band across the eyes)
    add(clump_sphere('H01_cap_dome', (0, .08, 3.04), (.53, .42, .52), (0.15, 0, 0), hm['base']))
    add(clump_sphere('H02_crown_back', (0, .16, 3.28), (.47, .40, .35), (0.35, 0, 0), hm['mid']))
    add(clump_sphere('H03_overlap_layer', (0, .02, 3.18), (.49, .40, .30), (0.28, 0, 0), hm['mid']))
    # curved top sweeps (Bezier tubes, not rotated spheres) — raised proud
    # of the cap (+Z, thicker) so they read as separate layered masses
    # instead of merging into the balloon dome (v18.3 v1 fault).
    add(curved_lock('H04_top_sweep_L', [(-.34, .10, 3.37), (-.22, .02, 3.49), (-.06, -.06, 3.41)],
                    .30, .03, .16, .02, hm['mid'], X, bend=bend, bend_dir=(0, -1, .3)))
    add(curved_lock('H05_top_sweep_C', [(-.10, .06, 3.43), (.02, -.02, 3.53), (.14, -.08, 3.43)],
                    .30, .03, .16, .02, hm['base'], X, bend=bend, bend_dir=(0, -1, .3)))
    add(curved_lock('H06_top_sweep_R', [(.08, .08, 3.41), (.24, .02, 3.49), (.36, -.04, 3.37)],
                    .28, .03, .16, .02, hm['mid'], X, bend=bend, bend_dir=(0, -1, .3)))
    # forward drape locks: crown sweeping forward-down to the hairline,
    # breaking the smooth dome from the front view.
    add(curved_lock('H07_drape_L', [(-.26, .06, 3.42), (-.20, -.14, 3.30), (-.14, -.30, 3.16)],
                    .22, .025, .12, .02, hm['mid'], X, bend=bend, bend_dir=(0, 0, -1)))
    add(curved_lock('H08_drape_R', [(.26, .06, 3.42), (.20, -.14, 3.30), (.14, -.30, 3.16)],
                    .22, .025, .12, .02, hm['base'], X, bend=bend, bend_dir=(0, 0, -1)))
    # curved side sweeps: crown down past the ears, tips above the chin
    for s, tag in ((-1, 'L'), (1, 'R')):
        add(curved_lock('H09_side_sweep_%s' % tag,
                        [(s*.30, .10, 3.30), (s*.50, .02, 3.02), (s*.54, .10, 2.62)],
                        .26, .025, .12, .02, hm['mid'], Y, bend=bend, bend_dir=(0, 0, -1)))
    # v18.4 REAR: the balloon-smooth back spheres + wide panel are GONE.
    # Four overlapping curved rear tubes follow the growth direction
    # (crown -> down/back), each a rounded-top Bezier tube, fanned left/
    # centre/right with staggered tops and tips so the back reads as
    # layered locks, not one smooth panel. They sit OUTSIDE the cap dome's
    # rear surface (cap rear y .50) so they stay visible from behind.
    # Stored on the function for the groove builder (same paths + offset).
    # v18.4 v2: narrower (.18/.20 vs .24/.26) and fanned tighter
    # (+-0.24/+-0.08 vs +-0.30/+-0.10) so the tubes overlap instead of
    # reading as 4 separated giant fingers.
    # v18.5: narrower again (.14/.16), tops/tips staggered asymmetrically
    # (no perfect V-fan: L top 3.40, CL 3.44, CR 3.42, R 3.38; tips
    # 2.56/2.48/2.44/2.52) and thinner (th 0.11) so they stop reading
    # as four fat fingers.
    # v2 (after reading the v1 stills): v1 tubes still read as a V-fan
    # of fat fingers -- widths/lengths too uniform. Now widths 0.12-0.17,
    # tips staggered 2.42-2.62, outer tubes leaning outward, thicknesses
    # 0.10-0.13.
    rear_tubes = [
        ('H10_rear_L', [(-.27, .22, 3.38), (-.31, .44, 3.04), (-.30, .56, 2.62)], .12, hm['shadow']),
        ('H11_rear_CL', [(-.07, .26, 3.44), (-.08, .50, 3.06), (-.04, .58, 2.42)], .17, hm['mid']),
        ('H12_rear_CR', [(.10, .26, 3.40), (.13, .50, 3.02), (.12, .58, 2.50)], .14, hm['base']),
        ('H13_rear_R', [(.27, .22, 3.36), (.30, .44, 3.00), (.28, .56, 2.56)], .13, hm['shadow']),
    ]
    _rear_th = {'H10_rear_L': .10, 'H11_rear_CL': .13,
                'H12_rear_CR': .11, 'H13_rear_R': .10}
    for name, ctrl, w, m in rear_tubes:
        add(curved_lock(name, ctrl, w, .022, _rear_th[name], .018, m, X,
                        bend=bend, bend_dir=(0, 0, -1)))
    build_primary_clumps.rear_tubes = rear_tubes
    return clumps

def build_secondary_clumps(root, hm, profile):
    """7 side-swept curved bangs, temple locks, side locks, back locks that
    CROSS the centre seam, cheek locks. Bang tips stay at/above BROW_Z."""
    secondary = []
    bend = profile['bend']
    X = Vector((1, 0, 0)); Y = Vector((0, 1, 0))
    def add(o):
        v18.parent_keep(o, root); secondary.append(o); return o
    # v18.4 BANGS: 7 locks, each with its OWN depth (y), length, tip
    # height, sweep and curvature — staggered in depth so they overlap
    # like layered locks instead of one scale row on a single plane.
    # v18.5: sweeps now MIXED left/right (some locks lean -x, some +x —
    # a side-swept flow, not one parallel row), depth spread 0.06 -> 0.12
    # (y_top -0.33..-0.45), widths 0.15-0.21, tips still >= 3.10.
    # (x, y_top, z_top, y_tip, z_tip, width, sweep)
    # v2 (after reading the v1 stills): v1 sweeps (up to +/-0.18) spread
    # the tips apart into gaps and pushed bang_1's tip to x=-0.52 -- a
    # horn past the head silhouette. Sweeps capped at +/-0.12, widths
    # raised (0.19-0.23) so the locks overlap again; spread stays 0.11.
    bangs = [
        (-.38, -.34, 3.16, -.42, 3.13, .20, -.08),
        (-.26, -.43, 3.22, -.47, 3.10, .22, +.11),
        (-.13, -.37, 3.24, -.42, 3.15, .20, -.06),
        (.00, -.45, 3.25, -.49, 3.11, .23, +.12),
        (.13, -.38, 3.22, -.43, 3.16, .20, -.10),
        (.26, -.44, 3.20, -.47, 3.12, .21, +.07),
        (.38, -.35, 3.15, -.41, 3.17, .19, -.05),
    ]
    for i, (x, yt, zt, yb, zb, w, sweep) in enumerate(bangs, 1):
        mid = (x + sweep * .55, (yt + yb) / 2 - .015, (zt + zb) / 2 + .015)
        add(curved_lock('H14_bang_%d' % i, [(x, yt, zt), mid, (x + sweep, yb, zb)],
                        w, .025, .06, .015, hm['mid'] if i % 2 else hm['base'],
                        X, bend=bend, bend_dir=(0, 0, -1)))
    # depth spread (max-min of bang top y) and sweep spread recorded
    # for the test script (v18.5: spread 0.12, sweep std must be > 0.08 —
    # a one-direction row has sweep std ~0.02).
    build_secondary_clumps.bangs_depth_spread = round(
        max(b[1] for b in bangs) - min(b[1] for b in bangs), 4)
    import statistics as _st
    build_secondary_clumps.bangs_sweep_std = round(
        _st.pstdev([b[6] for b in bangs]), 4)
    build_secondary_clumps.bangs_sweep_min = min(b[6] for b in bangs)
    build_secondary_clumps.bangs_sweep_max = max(b[6] for b in bangs)
    # temple locks: outer only, may dip slightly below brow, never across pupils.
    # Seated close to the head (v18.3 v1 floated off the cheek with a gap).
    for s, tag in ((-1, 'L'), (1, 'R')):
        # v18.5: H15 narrowed (.10 -> .08) and H16 split into two
        # thinner locks at different angles/positions (v18.4's single
        # flat gold blade covered the ear as one paddle).
        add(curved_lock('H15_temple_%s' % tag,
                        [(s*.44, -.16, 3.06), (s*.48, -.20, 2.82), (s*.48, -.18, 2.66)],
                        .08, .02, .06, .015, hm['shadow'], Y, bend=bend, bend_dir=(0, 0, -1)))
        add(curved_lock('H16a_side_%s' % tag,
                        [(s*.47, .06, 3.02), (s*.51, .12, 2.82), (s*.52, .16, 2.60)],
                        .07, .02, .06, .015, hm['mid'], Y, bend=bend, bend_dir=(0, 0, -1)))
        add(curved_lock('H16b_side_%s' % tag,
                        [(s*.45, -.04, 2.96), (s*.49, .02, 2.76), (s*.50, .08, 2.56)],
                        .055, .018, .05, .014, hm['shadow'], Vector((0, 1, .35)),
                        bend=bend, bend_dir=(0, 0, -1)))
        add(curved_lock('H17_cheek_%s' % tag,
                        [(s*.44, -.30, 2.98), (s*.47, -.33, 2.84), (s*.48, -.34, 2.74)],
                        .07, .015, .04, .012, hm['shadow'], Y, bend=bend, bend_dir=(0, 0, -1)))
    # back locks CROSSING the centre seam (x sign flips along the lock).
    # They must sit OUTSIDE the back panel's rear surface (panel centre
    # y .36 + ry .19 = rear y .55). v18.3 v3 at width .20 read as three
    # flat planks with an X at the bottom; narrowed (.14), rounder (.09),
    # shorter tips (2.46-2.48) and staggered tops so they read as locks.
    # v2: backlocks narrowed (.14 -> .12) so they read as thinner
    # crossing locks, not more fingers on top of the tubes.
    add(curved_lock('H18_backlock_cross_L',
                    [(-.24, .58, 3.02), (-.08, .61, 2.72), (.06, .63, 2.48)],
                    .12, .022, .09, .015, hm['mid'], X, bend=bend, bend_dir=(0, 0, -1)))
    add(curved_lock('H19_backlock_cross_R',
                    [(.24, .58, 2.98), (.08, .61, 2.70), (-.06, .63, 2.48)],
                    .12, .022, .09, .015, hm['shadow'], X, bend=bend, bend_dir=(0, 0, -1)))
    add(curved_lock('H20_backlock_C',
                    [(0, .60, 3.04), (0, .63, 2.74), (.02, .64, 2.46)],
                    .12, .022, .09, .015, hm['mid'], X, bend=bend, bend_dir=(0, 0, -1)))
    # v18.4: two extra rear locks crossing the seam higher up, so the
    # back has 5 crossing locks over 4 rear tubes (layered, not a panel).
    add(curved_lock('H21_backlock_high_L',
                    [(-.28, .50, 3.22), (-.10, .56, 2.92), (.04, .59, 2.62)],
                    .10, .020, .08, .015, hm['shadow'], X, bend=bend, bend_dir=(0, 0, -1)))
    add(curved_lock('H22_backlock_high_R',
                    [(.28, .50, 3.20), (.10, .56, 2.90), (-.04, .59, 2.62)],
                    .10, .020, .08, .015, hm['base'], X, bend=bend, bend_dir=(0, 0, -1)))
    return secondary

def build_grooves(root, hm, profile):
    """Fine strand grooves as REAL geometry: raised thin curved tubes lying
    ON clump surfaces (surface point + outward normal offset), shadow
    colour for contrast, varied width/depth/direction per clump. Not
    pasted lines: they have real depth/offset above the surface."""
    grooves = []
    X = Vector((1, 0, 0))
    def add(o):
        v18.parent_keep(o, root); grooves.append(o); return o
    def surf(centre, radii, d, off=0.012):
        return ellipsoid_surface_point(centre, radii, d, off)
    def groove(i, centre, radii, d1, flow, w, th, off=0.012):
        d1v = Vector(d1).normalized()
        d2v = (d1v + Vector(flow) * .38).normalized()
        a = surf(centre, radii, d1v, off)
        m = surf(centre, radii, (d1v + d2v) / 2, off)
        b = surf(centre, radii, d2v, off)
        # v18.5: grooves use the dedicated darker groove material (not
        # 'shadow') so they read against the tubes/clumps.
        add(curved_lock('G%02d_groove' % i, [tuple(a), tuple(m), tuple(b)],
                        w, w * .35, th, th * .5, hm['groove'], X,
                        bend=profile['bend'], bend_dir=(0, 0, -1)))
    cap_c, cap_r = (0, .08, 3.04), (.53, .42, .52)
    # directions pulled inward from the silhouette edge (v18.3 v1 grooves
    # 1/5 poked past the cap edge and read as floating bits in front view)
    groove(1, cap_c, cap_r, (-.38, -.30, .88), (-.25, -.55, -.30), .050, .020)
    groove(2, cap_c, cap_r, (-.15, -.35, .92), (-.10, -.60, -.25), .042, .016)
    groove(3, cap_c, cap_r, (.15, -.35, .92), (.10, -.60, -.25), .046, .018)
    groove(4, cap_c, cap_r, (.38, -.30, .88), (.25, -.55, -.30), .050, .020)
    groove(5, cap_c, cap_r, (-.34, .10, .93), (-.20, .70, -.25), .044, .016)
    groove(6, cap_c, cap_r, (0, .15, .99), (0, .75, -.20), .048, .018)
    groove(7, cap_c, cap_r, (.34, .10, .93), (.20, .70, -.25), .044, .016)
    # v18.5 fix 6: G08/G09 WERE the 'stray strand in front of the
    # forehead' (proven by projection, work/diag5_v18_5_stray.py): the
    # side grooves ran too far down-forward and their tips poked past
    # the cap silhouette, reading as a hanging blade in side view.
    # Shortened + raised (d1 z .52 -> .58, flow z -.90 -> -.55) so they
    # end high on the cap, inside the silhouette.
    groove(8, cap_c, cap_r, (-.80, .08, .58), (-.25, .20, -.55), .040, .016)
    groove(9, cap_c, cap_r, (.80, .08, .58), (.25, .20, -.55), .040, .016)
    # v18.4 REAR GROOVES: the back panel is gone, so grooves 10-12 now
    # follow the rear tubes themselves — each groove is a thin tube hugging
    # one rear tube's path, offset outward (+y, the tube's rear normal),
    # running DOWN/BACK along the growth direction. They cannot hide
    # behind a sphere any more (v18.3: 0 visible in back still).
    for gi, (tname, tctrl, tw, tm) in enumerate(
            getattr(build_primary_clumps, 'rear_tubes', []), start=10):
        # v18.4 v2: wider (.06) and prouder (y +0.075) so the grooves
        # actually read on the tubes from behind (v2 renders: invisible).
        # v18.5: wider again (.085 — >= 0.08 target), prouder (y +0.10),
        # thicker (.028) and DARKER groove material, so at least 2 rear
        # grooves are clearly visible in still A (no strands to hide
        # behind). Width is stored for the test script.
        a = Vector(tctrl[0]) + Vector((0, 0.100, 0.01))
        m = Vector(tctrl[1]) + Vector((0, 0.100, 0.0))
        b = Vector(tctrl[2]) + Vector((0, 0.100, -0.01))
        add(curved_lock('G%02d_groove' % gi, [tuple(a), tuple(m), tuple(b)],
                        .085, .030, .028, .010, hm['groove'], X,
                        bend=profile['bend'], bend_dir=(0, 0, -1)))
    build_grooves.rear_groove_width = 0.085
    # one extra rear groove between the two centre tubes
    add(curved_lock('G14_groove', [(0, .30, 3.40), (0, .56, 3.02), (0, .64, 2.50)],
                    .070, .024, .026, .010, hm['groove'], X,
                    bend=profile['bend'], bend_dir=(0, 0, -1)))
    # v2: G15/G16 were grooves on a made-up small ellipsoid that does
    # NOT match the cap -- 106 verts each floated 0.06+ off the cap and
    # read as worm fragments on the cap top in the v1 stills (diag8).
    # Re-seated as ordinary cap grooves (cap ellipsoid, like G01-G07).
    groove(15, cap_c, cap_r, (-.25, .25, .93), (-.15, .55, -.30), .038, .015)
    groove(16, cap_c, cap_r, (.25, .25, .93), (.15, .55, -.30), .038, .015)
    return grooves

# ------------------------------------------------------------- strands
def _orient2(ax, ay, bx, by, cx, cy):
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

def _seg_intersect2(p1, p2, p3, p4):
    d1 = _orient2(p3[0], p3[1], p4[0], p4[1], p1[0], p1[1])
    d2 = _orient2(p3[0], p3[1], p4[0], p4[1], p2[0], p2[1])
    d3 = _orient2(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1])
    d4 = _orient2(p1[0], p1[1], p2[0], p2[1], p4[0], p4[1])
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0))

def count_side_crossings(strands, root_max_dist=0.08):
    """Lattice measure (v18.4 fix 1): strands = [(root_xyz, [pts_xyz])].
    Projects each strand to the side-view plane (y,z) and counts proper
    segment intersections between NEIGHBOUR strands (roots within
    root_max_dist). v18.3 baseline measured with the identical algorithm
    on hair_C2_hybrid.blend: 2568 total (1134 L + 1434 R)."""
    n = len(strands)
    proj = [[(p[1], p[2]) for p in pts] for (_, pts) in strands]
    roots = [r for (r, _) in strands]
    crossings, pairs = 0, 0
    for i in range(n):
        ri = roots[i]
        for j in range(i + 1, n):
            rj = roots[j]
            dx = ri[0] - rj[0]; dy = ri[1] - rj[1]; dz = ri[2] - rj[2]
            if dx * dx + dy * dy + dz * dz > root_max_dist * root_max_dist:
                continue
            pairs += 1
            a, b = proj[i], proj[j]
            for s1 in range(len(a) - 1):
                for s2 in range(len(b) - 1):
                    if _seg_intersect2(a[s1], a[s1 + 1], b[s2], b[s2 + 1]):
                        crossings += 1
    return crossings, pairs
# Zone ellipsoids approximate the clump surfaces above; strand roots are
# sampled ON them (never on the head ellipsoid), direction = that clump's
# flow. v18.2 filter (dot >= 0.15) discarded 45% of strands; 0.0 keeps
# every outward-facing root while the face mask still rejects face roots.
# Per-zone tuning (v18.4):
#   wave_scale: multiplies the texture wave amplitude in this zone
#     (side zones 0.25 -> 2B wave 0.012 becomes 0.003: neighbours can no
#     longer swing across each other into a lattice).
#   freq_scale: multiplies wave frequency (side 0.5 -> fewer wave crests).
#   lift_scale: multiplies the normal lift of a strand (crown flat 0.35).
#   phase_axis: direction along which the coherent wave phase varies —
#     phase is a deterministic function of the root position, so two
#     neighbouring roots get nearly the SAME phase and their waves run
#     PARALLEL (v18.3 used an independent random phase per strand, which
#     is what built the diamond lattice). Small deterministic jitter
#     (+/-0.15 rad) keeps it from looking corrugated.
#   npts_base: points per strand at low texture curvature (9/11); curly/
#     coily textures (curl_r or zig_amp > 0) always get 13 points.
CLUMP_ZONES = [
    # name, centre, radii, flow, count, length_range, root_min_z, root_min_nz,
    #      wave_scale, freq_scale, lift_scale, phase_axis, npts_base
    ('crown',    (0, .14, 3.30), (.48, .42, .36), (0.10, 0.90, -0.25), 550, (.10, .16), None, 0.45,
     0.70, 1.0, 0.35, (1, 0, 0), 11),
    ('top_L',    (-.20, -.04, 3.38), (.36, .27, .15), (-0.55, 0.45, -0.35), 300, (.12, .20), None, 0.25,
     0.70, 1.0, 0.60, (1, 0, 0), 11),
    ('top_C',    (.02, -.08, 3.42), (.37, .28, .15), (0.05, 0.55, -0.40), 300, (.12, .20), None, 0.25,
     0.70, 1.0, 0.60, (1, 0, 0), 11),
    ('top_R',    (.22, -.02, 3.36), (.33, .26, .15), (0.55, 0.45, -0.35), 300, (.12, .20), None, 0.25,
     0.70, 1.0, 0.60, (1, 0, 0), 11),
    ('bangs',    (0, -.38, 3.12), (.46, .10, .14), (0.75, -0.30, -0.30), 450, (.09, .16), 3.10, None,
     0.50, 1.0, 0.70, (1, 0, 0), 11),
    ('side_L',   (-.52, .06, 2.66), (.10, .20, .36), (-0.15, 0.05, -1.00), 280, (.12, .36), 2.60, None,
     0.40, 0.5, 1.00, (0, 0, 1), 9),
    ('side_R',   (.52, .06, 2.66), (.10, .20, .36), (0.15, 0.05, -1.00), 280, (.12, .36), 2.60, None,
     0.40, 0.5, 1.00, (0, 0, 1), 9),
    ('back',     (0, .34, 2.78), (.44, .20, .50), (0.00, 0.35, -0.95), 600, (.22, .36), None, None,
     0.70, 1.0, 1.00, (1, 0, 0), 9),
]
# Selective crown flyaways (fix 4): only this fraction of crown strands
# may lift/fly away; they are short and low-lift. The rest lie flat.
CROWN_FLYAWAY_FRACTION = 0.08
CROWN_FLYAWAY_LIFT = 2.2      # x the (already small) base lift
CROWN_FLAT_LIFT = 0.35        # == crown lift_scale above
# Coherent-phase wavelength: roots this far apart along phase_axis differ
# by one full wave cycle; neighbours (<=0.05 apart) differ by <= ~1 rad.
PHASE_WAVELENGTH = 0.35
# Tip-floor jitter (v18.4 v2): each strand's floor is raised by a random
# 0..jitter, so tips capped at the floor do NOT all end at exactly the
# same z (v18.4 v1 side curtain had a dead-straight bottom edge because
# 591 tips were capped at exactly 2.56).

def _tri_wave(u):
    """Triangle wave in [-1, 1] (zigzag profile 4B/4C)."""
    return 2.0 * abs(2.0 * (u % 1.0) - 1.0) - 1.0

def _strand_points(root_pt, tangent, normal, length, profile, phase,
                   npts=13, lift_scale=1.0, wave_scale=1.0, freq_scale=1.0,
                   bend_down=0.0):
    """Points along one strand. v18.4: adaptive point count (9 where
    curvature is low, 11 normal, 13 for curly/coily textures — the caller
    decides via npts), zone lift scaling (crown lies flat), and zone wave
    scaling (side zones barely wave, so neighbours stay parallel).
    Base lift is small (mid .025, tip .05 of length — v18.3 v1 used
    .055/.10, which stood strands up like whiskers).
    v18.5 bend_down: fraction of length subtracted from z over the last
    45% of the strand (smoothstep) — rim strands rooted above the cap
    silhouette bend DOWN past the rim instead of sticking up/out as
    spikes. 0.0 = no bend (all zones except crown/top)."""
    perp1 = tangent.cross(normal)
    if perp1.length < 1e-5:
        perp1 = tangent.cross(Vector((0, 0, 1)))
    if perp1.length < 1e-5:
        perp1 = tangent.cross(Vector((0, 1, 0)))
    perp1.normalize()
    perp2 = tangent.cross(perp1).normalized()
    wave_amp = profile['wave_amp'] * wave_scale
    wave_freq = profile['wave_freq'] * freq_scale
    pts, max_lat = [], 0.0
    for k in range(npts):
        t = k / (npts - 1)
        lift = lift_scale * length * (0.06 * t - 0.01 * t * t)
        p = root_pt + tangent * (length * t) + normal * lift
        if bend_down and t > 0.55:
            u = (t - 0.55) / 0.45
            p = p - Vector((0, 0, bend_down * length * (u * u * (3 - 2 * u))))
        lat = Vector((0, 0, 0))
        if wave_amp:
            lat += perp1 * (wave_amp * math.sin(2 * math.pi * wave_freq * t + phase))
        if profile['curl_r']:
            a = 2 * math.pi * profile['curl_turns'] * t + phase
            lat += perp1 * (profile['curl_r'] * math.cos(a)) + perp2 * (profile['curl_r'] * math.sin(a))
        if profile['zig_amp']:
            lat += perp1 * (profile['zig_amp'] * _tri_wave(profile['zig_turns'] * t + phase / (2 * math.pi)))
        if lat.length > max_lat:
            max_lat = lat.length
        pts.append(p + lat)
    if bend_down:
        # v18.5 fix 2 (guarantee): the tail bend-down alone was NOT
        # enough — front-edge crown/top strands ARC UP mid-strand (their
        # tangent has a +z component, mid_z up to 3.62) and 27 tips still
        # poked above the silhouette.
        # v2: the FIRST ceiling (cap SURFACE at the point's (x,y)) was
        # wrong -- it pinned the strands flat onto the cap and made long
        # vertical 'rain streaks' down the front/side of the cap in the
        # v1 stills. The ceiling is now the FRONT SILHOUETTE of the dome
        # (a function of x only: the dome outline as seen from the
        # front, cap centre z 3.04 + rz 0.52). A strand is only clipped
        # where it would poke above that outline; everywhere else it
        # keeps its natural air gap and flow over the cap.
        capped = []
        for p in pts:
            s = 1.0 - (p.x / 0.53) ** 2
            if s > 0.0:
                ceil_z = 3.04 + 0.52 * math.sqrt(s) + 0.005
                if p.z > ceil_z:
                    p = Vector((p.x, p.y, ceil_z))
            capped.append(p)
        pts = capped
    return pts, max_lat

def build_hybrid_strands(root, mats, identity, profile):
    """Clump-following strand groom. Roots on clump surfaces, per-zone flow,
    length CAPPED at the clump tip / zone floor (no starburst, no curtain
    below the chin), face mask enforced on roots AND tips."""
    seed = int(identity.get('seed', 184201))
    rng = random.Random(seed)
    # Strands use the HSV-boosted mid material (v18.4 colour fix): thin
    # curves blow out brighter than mesh under the key light, and the
    # saturation boost keeps them warm instead of grey (v18.3 v1 strands
    # rendered white; v18.3 mid strands measured (180,165,146) gap 34).
    base_col = _comp(MATERIAL_TUNING['render_hex']['mid'])
    sat_mid = MATERIAL_TUNING['hsv_saturation']['mid']
    rough = MATERIAL_TUNING['roughness']
    hair_mat = _mat_hsv('Hybrid strand base %d' % seed, base_col, rough, sat_mid)
    mats_hair = [hair_mat]
    for idx, factor in enumerate((.85, 1.10)):
        c = tuple(max(0.0, min(1.0, base_col[k] * factor)) for k in range(3)) + (1,)
        mats_hair.append(_mat_hsv('Hybrid strand variation %d %d' % (seed, idx), c, rough, sat_mid))
    curve = bpy.data.curves.new('Hybrid Hair Engine | strands', 'CURVE')
    curve.dimensions = '3D'; curve.resolution_u = 1
    curve.bevel_depth = float(identity.get('strand_radius', MATERIAL_TUNING['strand_bevel_depth']))
    curve.bevel_resolution = 1; curve.use_fill_caps = True
    for hm in mats_hair:
        curve.materials.append(hm)
    golden = math.pi * (3.0 - math.sqrt(5.0))
    roots, stats = [], {'attempted': 0, 'created': 0, 'rejected_face_root': 0,
                        'rejected_outward': 0, 'rejected_low_root': 0,
                        'rejected_too_short': 0,
                        'capped_tip': 0, 'per_zone': {}, 'max_lateral_offset': 0.0,
                        'min_tip_z': {}, 'roots_in_face_region': 0,
                        'points_per_strand': {}, 'wave_amp_used': {},
                        'crown_flyaway_created': 0, 'crown_flyaway_pct': 0.0,
                        'side_crossings': {}}
    # Per-zone strand point lists, kept only for the side zones (lattice
    # metric) to bound memory.
    zone_strands = {'side_L': [], 'side_R': []}
    for (zname, centre, radii, flow, count, (lmin, lmax), root_min_z, root_min_nz,
         wave_scale, freq_scale, lift_scale, phase_axis, npts_base) in CLUMP_ZONES:
        # adaptive points: curly/coily textures always get 13 (curl/zigzag
        # need the resolution); low-curvature zones get npts_base (9/11).
        npts = 13 if (profile['curl_r'] or profile['zig_amp']) else npts_base
        stats['points_per_strand'][zname] = npts
        stats['wave_amp_used'][zname] = round(profile['wave_amp'] * wave_scale, 4)
        # Max lateral offset the texture profile can add to a tip in THIS
        # zone; the tip floor cap must leave this margin or wave/curl
        # pushes tips below it (v18.3 fix: 2B tips 3.0964 vs floor 3.11).
        lat_max = (profile['wave_amp'] * wave_scale + profile['curl_r']
                   + profile['zig_amp'] + 0.005)
        floor_jitter = {'side_L': 0.06, 'side_R': 0.06, 'bangs': 0.03,
                        'back': 0.04}.get(zname, 0.0)
        phase_axis_v = Vector(phase_axis).normalized()
        cx, cy, cz = centre; rx, ry, rz = radii
        flow_v = Vector(flow).normalized()
        out = Vector((cx, cy - HEAD_CENTRE.y, cz - HEAD_CENTRE.z))
        out = out.normalized() if out.length > 1e-6 else Vector((0, 0, 1))
        # Orthonormal basis around `out`: sample roots ONLY in the outward
        # hemisphere (component along `out` in [0.05, 1]) instead of the
        # full ellipsoid + a dot filter, which discarded 45% in v18.2.
        _t1 = out.cross(Vector((0, 0, 1)))
        if _t1.length < 1e-5:
            _t1 = out.cross(Vector((0, 1, 0)))
        _t1.normalize()
        _t2 = out.cross(_t1).normalized()
        zstats = {'attempted': count, 'created': 0, 'min_tip_z': None}
        for i in range(count):
            stats['attempted'] += 1
            s = rng.uniform(0.05, 1.0)
            a = rng.uniform(0, 2 * math.pi)
            rr = math.sqrt(max(0.0, 1.0 - s * s))
            n_ell = out * s + _t1 * (rr * math.cos(a)) + _t2 * (rr * math.sin(a))
            nx, ny, nz = n_ell.x, n_ell.y, n_ell.z
            px = cx + rx * nx; py = cy + ry * ny; pz = cz + rz * nz
            root_pt = Vector((px, py, pz))
            if root_min_z is not None and root_pt.z < root_min_z:
                stats['rejected_low_root'] += 1
                continue
            if root_min_nz is not None and nz < root_min_nz:
                stats['rejected_low_root'] += 1
                continue
            if in_forbidden_region(root_pt):
                stats['rejected_face_root'] += 1
                continue
            normal = Vector((nx / rx, ny / ry, nz / rz)).normalized()
            tangent = flow_v - normal * flow_v.dot(normal)
            tangent = tangent.normalized() if tangent.length > 1e-5 else flow_v
            strand_len = rng.uniform(lmin, lmax)
            # cap length so the tip never passes the zone floor / clump tip
            # (floor + lateral margin: wave/curl can push the tip down).
            # v18.4 v2: per-strand floor jitter (see FLOOR_JITTER) so the
            # capped tips form a ragged edge, not a straight curtain edge.
            floor = TIP_FLOOR.get(zname)
            if floor is not None:
                floor = floor + rng.uniform(0.0, floor_jitter)
            if floor is not None and tangent.z < -1e-6:
                max_len = (root_pt.z - (floor + lat_max)) / (-tangent.z)
                if strand_len > max_len:
                    strand_len = max_len
                    stats['capped_tip'] += 1
            if strand_len < 0.06:
                stats['rejected_too_short'] += 1
                continue
            # v18.4 fix 1: COHERENT PHASE — phase is a deterministic
            # function of the root position along the zone's phase axis,
            # so neighbouring strands wave IN PHASE and run parallel.
            # v18.3 used an independent random phase per strand, which is
            # what built the diamond lattice (2568 crossings). Only a
            # small deterministic jitter (+/-0.15 rad) is added.
            # v18.5 fix 1: the uniform coherent phase made the side
            # curtain read as a COMB (too straight/parallel/uniform).
            # Per-strand variation is added ONLY in the side zones, and
            # kept SMALL so neighbours still cannot cross into a lattice:
            # phase jitter +/-0.35 rad, wave amplitude 0.5-1.5x, flow
            # direction tilt +/-0.05. All jitter is deterministic from
            # the seeded rng (same seed -> same groom).
            # v3: the v2 side view showed the same comb problem on the
            # TOP-FRONT strands (a dense parallel curtain over the
            # temple). Mild jitter is extended to the crown/top zones
            # (phase +/-0.25, wave 0.7-1.3x, tilt +/-0.04) -- the lattice
            # metric only covers the side zones, so this cannot rebuild
            # the side lattice.
            if zname in ('side_L', 'side_R'):
                phase_jit = 0.35
            elif zname in ('crown', 'top_L', 'top_C', 'top_R'):
                phase_jit = 0.25
            else:
                phase_jit = 0.15
            phase = (2 * math.pi
                     * ((root_pt.dot(phase_axis_v) / PHASE_WAVELENGTH) % 1.0)
                     + rng.uniform(-phase_jit, phase_jit))
            strand_wave_scale = wave_scale
            if zname in ('side_L', 'side_R'):
                strand_wave_scale = wave_scale * rng.uniform(0.5, 1.5)
                tilt = Vector((rng.uniform(-0.05, 0.05),
                               rng.uniform(-0.03, 0.03),
                               rng.uniform(-0.05, 0.05)))
                tangent = (tangent + tilt).normalized()
                if tangent.z > -0.5:
                    tangent = Vector((tangent.x, tangent.y, -0.5)).normalized()
            elif zname in ('crown', 'top_L', 'top_C', 'top_R'):
                strand_wave_scale = wave_scale * rng.uniform(0.7, 1.3)
                tilt = Vector((rng.uniform(-0.04, 0.04),
                               rng.uniform(-0.02, 0.02),
                               rng.uniform(-0.04, 0.04)))
                tangent = (tangent + tilt).normalized()
                # NOTE: no z<-0.5 clamp here (unlike the side zones) --
                # crown/top tangents are legitimately near-horizontal;
                # forcing them down would flatten the whole crown. The
                # silhouette ceiling still caps any upward arc.
            # v18.5 fix 2: rim bend-down — strands rooted above z 3.50
            # (crown/top zones) bend their tails down past the rim so no
            # tip sticks above the cap silhouette (z 3.56).
            bend_down = 0.0
            if zname in ('crown', 'top_L', 'top_C', 'top_R'):
                rim_drop = max(0.0, root_pt.z - 3.50) + 0.02
                bend_down = min(1.5, rim_drop / max(strand_len, 0.06))
            # v18.4 fix 4: selective crown flyaways — only 8% of crown
            # strands lift, and they are short; the rest lie flat.
            strand_lift = lift_scale
            is_flyaway = False
            if zname == 'crown' and rng.random() < CROWN_FLYAWAY_FRACTION:
                is_flyaway = True
                strand_lift = CROWN_FLYAWAY_LIFT
                strand_len *= 0.8
            pts, max_lat = _strand_points(root_pt + normal * .002, tangent, normal,
                                          strand_len, profile, phase,
                                          npts=npts, lift_scale=strand_lift,
                                          wave_scale=strand_wave_scale, freq_scale=freq_scale,
                                          bend_down=bend_down)
            # exact floor enforcement on the BUILT tip (the analytic cap
            # above cannot see the normal-lift/wave z-components): shorten
            # until the tip sits at/above the zone floor, else reject.
            tip = pts[-1]
            tries = 0
            if floor is not None:
                while tip.z < floor and strand_len > 0.06 and tries < 8:
                    strand_len *= 0.85
                    pts, max_lat = _strand_points(root_pt + normal * .002, tangent, normal,
                                                  strand_len, profile, phase,
                                                  npts=npts, lift_scale=strand_lift,
                                                  wave_scale=strand_wave_scale, freq_scale=freq_scale,
                                                  bend_down=bend_down)
                    tip = pts[-1]; tries += 1
                if tip.z < floor:
                    stats['rejected_too_short'] += 1
                    continue
            # final guard: no tip inside the face region / eye boxes
            tries = 0
            while in_forbidden_region(tip) and strand_len > 0.06 and tries < 6:
                strand_len *= 0.8
                pts, max_lat = _strand_points(root_pt + normal * .002, tangent, normal,
                                              strand_len, profile, phase,
                                              npts=npts, lift_scale=strand_lift,
                                              wave_scale=strand_wave_scale, freq_scale=freq_scale,
                                              bend_down=bend_down)
                tip = pts[-1]; tries += 1
            if in_forbidden_region(tip):
                stats['rejected_face_root'] += 1
                continue
            if max_lat > stats['max_lateral_offset']:
                stats['max_lateral_offset'] = max_lat
            spn = curve.splines.new('POLY')
            spn.points.add(len(pts) - 1)
            for k, (point, co) in enumerate(zip(spn.points, pts)):
                point.co = (co.x, co.y, co.z, 1.0)
                # taper: root 1.0 -> tip .025 (npts points, v18.4 adaptive)
                point.radius = 1.0 + (0.025 - 1.0) * (k / float(npts - 1)) ** 1.5
            spn.material_index = rng.choices((0, 1, 2), weights=(.72, .14, .14))[0]
            roots.append((round(root_pt.x, 6), round(root_pt.y, 6), round(root_pt.z, 6)))
            if zname in zone_strands:
                zone_strands[zname].append(
                    ((round(root_pt.x, 6), round(root_pt.y, 6), round(root_pt.z, 6)),
                     [(round(p.x, 6), round(p.y, 6), round(p.z, 6)) for p in pts]))
            if is_flyaway:
                stats['crown_flyaway_created'] += 1
            stats['created'] += 1
            zstats['created'] += 1
            if zstats['min_tip_z'] is None or tip.z < zstats['min_tip_z']:
                zstats['min_tip_z'] = round(tip.z, 4)
        stats['per_zone'][zname] = zstats
        stats['min_tip_z'][zname] = zstats['min_tip_z']
    # v18.4 fix 1 measure: side lattice crossings (v18.3 baseline 2568).
    sc_total, sc_pairs = 0, 0
    for zname in ('side_L', 'side_R'):
        c, p = count_side_crossings(zone_strands[zname])
        stats['side_crossings'][zname] = {'crossings': c, 'pairs_checked': p,
                                          'strands': len(zone_strands[zname])}
        sc_total += c
        sc_pairs += p
    stats['side_crossings']['total'] = sc_total
    stats['side_crossings']['pairs_checked_total'] = sc_pairs
    crown_created = stats['per_zone'].get('crown', {}).get('created', 0)
    if crown_created:
        stats['crown_flyaway_pct'] = round(
            100.0 * stats['crown_flyaway_created'] / crown_created, 1)
    # v18.5 fix 2 measure: tips sticking above the cap silhouette (z 3.56)
    # — counted over ALL built splines, not just the rim zones.
    stats['rim_spike_tips'] = sum(
        1 for spn in curve.splines if spn.points[-1].co[2] > 3.57)
    stats['rim_spike_max_tip_z'] = round(
        max((spn.points[-1].co[2] for spn in curve.splines), default=0.0), 4)
    # v18.5 fix 1 measure: side strand length variety (mean/sd per side).
    import statistics as _st2
    for _zn in ('side_L', 'side_R'):
        _lens = [ (Vector(p[-1]) - Vector(r)).length
                  for (r, p) in zone_strands[_zn] ]
        if _lens:
            stats.setdefault('side_strand_length', {})[_zn] = {
                'n': len(_lens), 'mean': round(_st2.mean(_lens), 4),
                'sd': round(_st2.pstdev(_lens), 4),
                'min': round(min(_lens), 4), 'max': round(max(_lens), 4)}
    groom = bpy.data.objects.new('Hybrid Hair Engine | %d strands' % stats['created'], curve)
    bpy.context.collection.objects.link(groom)
    v18.parent_keep(groom, root)
    # verify the mask on the built object (independent recount)
    stats['roots_in_face_region'] = sum(
        1 for (x, y, z) in roots if in_forbidden_region(Vector((x, y, z))))
    groom['hair_system'] = 'hybrid_hair_engine'
    groom['hair_seed'] = seed
    groom['strand_count'] = stats['created']
    return groom, roots, stats

# ------------------------------------------------------------- identity lock
def identity_root_hash(roots):
    h = hashlib.sha256()
    h.update("\n".join("%.6f,%.6f,%.6f" % r for r in roots).encode('utf-8'))
    return h.hexdigest()

def _read_lock_file(path):
    if path and os.path.exists(path):
        try:
            with open(path, encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    return None

def _write_lock_file(path, data):
    if not path:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def resolve_locked_identity(identity, lock_path):
    """Check the lock file BEFORE building. If locked=true and the file
    already holds a different seed/style/texture for this character, log a
    WARNING and return the LOCKED values as the effective identity — the
    engine never silently substitutes a different style/seed.
    Returns (effective_identity, lock_action)."""
    cid = str(identity.get('character_id', 'dimas'))
    locked = bool(identity.get('locked', True))
    data = _read_lock_file(lock_path) or {'version': VERSION, 'characters': {}}
    entry = data.get('characters', {}).get(cid)
    if locked and entry:
        diffs = [k for k in ('seed', 'style', 'texture_type')
                 if str(entry.get(k)) != str(identity.get(k))]
        if diffs:
            print('WARNING identity lock: character %s is LOCKED; incoming '
                  'identity differs in %s — keeping locked values %s'
                  % (cid, diffs,
                     {k: entry.get(k) for k in ('seed', 'style', 'texture_type')}))
            eff = dict(identity)
            for k in ('seed', 'style', 'texture_type'):
                eff[k] = entry[k]
            return eff, 'kept_locked'
    return identity, 'ok'

def apply_identity_lock(identity, roots, lock_path):
    """Save the built identity + root hash to the lock file (keyed by
    character_id). Returns (root_hash, lock_action)."""
    root_hash = identity_root_hash(roots)
    cid = str(identity.get('character_id', 'dimas'))
    data = _read_lock_file(lock_path) or {'version': VERSION, 'characters': {}}
    data.setdefault('characters', {})
    data['characters'][cid] = {
        'character_id': cid, 'system': 'hybrid_hair_engine',
        'style': str(identity.get('style', 'anime')),
        'texture_type': str(identity.get('texture_type', '2B')),
        'seed': int(identity.get('seed', 184201)),
        'strand_count': len(roots), 'locked': bool(identity.get('locked', True)),
        'root_hash': root_hash,
    }
    _write_lock_file(lock_path, data)
    return root_hash, 'written'

# ------------------------------------------------------------- entry points
def build_stylized_hair(root, mats, identity, hm=None):
    """Method A2: primary + secondary clumps + grooves, no strands."""
    profile = texture_profile(identity.get('texture_type', '2B'))
    hm = hm or hybrid_hair_materials()
    clumps = build_primary_clumps(root, hm, profile)
    secondary = build_secondary_clumps(root, hm, profile)
    grooves = build_grooves(root, hm, profile)
    hair_root = bpy.data.objects.new('HAIR_' + str(identity.get('character_id', 'dimas')), None)
    bpy.context.collection.objects.link(hair_root)
    v18.parent_keep(hair_root, root)
    for o in clumps + secondary + grooves:
        o.parent = hair_root
        o.matrix_parent_inverse.identity()
    _set_identity_props(hair_root, identity, None, len(clumps) + len(secondary) + len(grooves))
    stats = {'clump_objects': len(clumps), 'secondary_lock_objects': len(secondary),
             'groove_objects': len(grooves),
             'total_mesh_hair_objects': len(clumps) + len(secondary) + len(grooves),
             'mesh_vertices_total': sum(len(o.data.vertices) for o in clumps + secondary + grooves),
             'strand_splines_bpy': 0,
             'texture_type': identity.get('texture_type', '2B'),
             'clump_bend': profile['bend'],
             'rear_primary_tubes': len(getattr(build_primary_clumps, 'rear_tubes', [])),
             'bangs_depth_spread': getattr(build_secondary_clumps, 'bangs_depth_spread', None),
             'bangs_sweep_std': getattr(build_secondary_clumps, 'bangs_sweep_std', None),
             'bangs_sweep_range': (getattr(build_secondary_clumps, 'bangs_sweep_min', None),
                                   getattr(build_secondary_clumps, 'bangs_sweep_max', None)),
             'rear_groove_width': getattr(build_grooves, 'rear_groove_width', None),
             'side_lock_objects': sum(1 for o in secondary if 'H16' in o.name or 'H15' in o.name)}
    return hair_root, stats

def build_hybrid_hair(root, mats, identity, lock_path=None, hm=None):
    """Method C2: stylized clumps + grooves + clump-following strands.
    Default engine when identity.system == 'hybrid_hair_engine' or
    identity.style == 'anime' (see blender_renderer_v18.create_character).
    Returns (hair_root, groom, stats)."""
    profile = texture_profile(identity.get('texture_type', '2B'))
    hm = hm or hybrid_hair_materials()
    # identity lock is resolved BEFORE building, so a locked character can
    # never be built with a substituted style/seed.
    eff_identity, lock_action = resolve_locked_identity(identity, lock_path)
    if lock_action == 'kept_locked':
        profile = texture_profile(eff_identity.get('texture_type', '2B'))
    hair_root, stats = build_stylized_hair(root, mats, eff_identity, hm=hm)
    groom, roots, sstats = build_hybrid_strands(hair_root, mats, eff_identity, profile)
    root_hash, lock_action = apply_identity_lock(eff_identity, roots, lock_path)
    _set_identity_props(groom, eff_identity, root_hash, sstats['created'])
    _set_identity_props(hair_root, eff_identity, root_hash, sstats['created'])
    stats.update({
        'strand_splines_bpy': len(groom.data.splines),
        'strand_attempted': sstats['attempted'],
        'strand_created': sstats['created'],
        'strand_rejected_outward': sstats['rejected_outward'],
        'strand_rejected_low_root': sstats['rejected_low_root'],
        'strand_rejected_face_root': sstats['rejected_face_root'],
        'strand_rejected_too_short': sstats['rejected_too_short'],
        'strand_capped_tip': sstats['capped_tip'],
        'roots_in_face_region': sstats['roots_in_face_region'],
        'points_per_strand': sstats['points_per_strand'],
        'wave_amp_used': sstats['wave_amp_used'],
        'crown_flyaway_created': sstats['crown_flyaway_created'],
        'crown_flyaway_pct': sstats['crown_flyaway_pct'],
        'crown_lift_flat': CROWN_FLAT_LIFT,
        'crown_root_min_nz': 0.45,
        'rim_spike_tips': sstats['rim_spike_tips'],
        'rim_spike_max_tip_z': sstats['rim_spike_max_tip_z'],
        'side_strand_length': sstats.get('side_strand_length', {}),
        'side_crossings': sstats['side_crossings'],
        'max_lateral_offset': round(sstats['max_lateral_offset'], 4),
        'min_tip_z_per_zone': sstats['min_tip_z'],
        'root_hash': root_hash,
        'lock_action': lock_action,
        'strand_bevel_depth': MATERIAL_TUNING['strand_bevel_depth'],
    })
    return hair_root, groom, stats

def _set_identity_props(obj, identity, root_hash, count):
    obj['hair_system'] = 'hybrid_hair_engine'
    obj['hair_character_id'] = str(identity.get('character_id', 'dimas'))
    obj['hair_style'] = str(identity.get('style', 'anime'))
    obj['hair_texture_type'] = str(identity.get('texture_type', '2B'))
    obj['hair_seed'] = int(identity.get('seed', 184201))
    obj['hair_locked'] = bool(identity.get('locked', True))
    if root_hash:
        obj['hair_root_hash'] = root_hash
    if count is not None:
        obj['hair_strand_count'] = int(count)
