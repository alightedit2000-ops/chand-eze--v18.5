#!/usr/bin/env python3
"""Chand Eze v18 cinematic Blender renderer.
Run: blender -b --python scripts/blender_renderer_v18.py -- --json episode.json --audio voice.wav --out episode.mp4
Requires Blender 3.6+ (4.x recommended), FFmpeg available in PATH.
The input JSON is read-only; source text and scene order are never rewritten.
"""
import bpy, math, json, os, sys, argparse, re, wave, struct
from mathutils import Vector
from math import radians

VERSION = '18.5.0'
FPS = 60
W, H = 1080, 1920

# ---------- CLI ----------
def cli():
    av = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser(description='Chand Eze v18 cinematic 3D renderer')
    p.add_argument('--json', required=True)
    p.add_argument('--audio', default='')
    p.add_argument('--out', required=True)
    p.add_argument('--resolution', default='1080x1920')
    p.add_argument('--fps', type=int, default=60)
    p.add_argument('--engine', choices=['BLENDER_EEVEE_NEXT','CYCLES'], default='BLENDER_EEVEE_NEXT')
    p.add_argument('--samples', type=int, default=64)
    p.add_argument('--audio-offset', type=float, default=125.0,
                   help='Default WAV placement: part 2 starts after 125s part 1')
    p.add_argument('--audio-map', default='', help='Optional JSON map for individually reordered voice clips')
    p.add_argument('--preview', action='store_true', help='Render one representative still only')
    return p.parse_args(av)

# ---------- utilities ----------
def hexcol(s, default=(.5,.5,.5,1)):
    if not isinstance(s,str): return default
    m=re.search(r'#?([0-9a-fA-F]{6})',s)
    if not m:return default
    v=m.group(1);return tuple(int(v[i:i+2],16)/255 for i in (0,2,4))+(1,)

def mat(name, color, rough=.55, metallic=0.0, sss=0.0, noise=0.0):
    m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metallic
    if 'Subsurface Weight' in bs.inputs: bs.inputs['Subsurface Weight'].default_value=sss
    elif 'Subsurface' in bs.inputs: bs.inputs['Subsurface'].default_value=sss
    if noise:
        nt=m.node_tree; tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=180
        bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=noise;bump.inputs['Distance'].default_value=.018
        nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m

def assign(o,m):
    if m:o.data.materials.append(m)
    return o

def smooth(o):
    if o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
    return o

def uv(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;assign(o,material);smooth(o)
    return o

def cube(name, loc, scale, material, bevel=.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);assign(o,material)
    if bevel:
        mod=o.modifiers.new('Soft manufactured edges','BEVEL');mod.width=bevel;mod.segments=3
        o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o

def cyl(name, a, b, r1, r2, material, vertices=24):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=d.length, location=(a+b)/2)
    o=bpy.context.object;o.name=name;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');assign(o,material);smooth(o)
    bevel=o.modifiers.new('Rounded silhouette','BEVEL');bevel.width=min(r1,r2)*.22;bevel.segments=3
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

def curve_obj(name, points, bevel, material, cyclic=False):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=16;cu.bevel_depth=bevel;cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for p,co in zip(sp.bezier_points,points):p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    sp.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);assign(o,material);return o

def parent_keep(o, root):
    # Geometry is authored in character-local coordinates; inherit root transform.
    o.parent=root
    o.matrix_parent_inverse.identity()

def animate_scale(o, frames):
    for f,sc in frames:o.scale=sc;o.keyframe_insert(data_path='scale',frame=f)

# ---------- materials ----------
def make_materials():
    return {
      'skin':mat('Skin | warm subsurface',(.48,.245,.16,1),.48,0,.12,.08),
      'skin_light':mat('Skin highlights',(.64,.36,.25,1),.48,0,.1),
      'hair':mat('Hair | groom base',(.025,.018,.016,1),.34),
      'brow':mat('Brows',(.045,.025,.02,1),.5),
      'eye':mat('Eye whites',(.9,.88,.82,1),.22),
      'iris':mat('Iris',(.12,.075,.045,1),.22),
      'pupil':mat('Pupil',(.008,.006,.005,1),.1),
      'lip':mat('Lips',(.24,.075,.07,1),.42),
      'mouth':mat('Mouth cavity',(.055,.012,.018,1),.4),
      'white':mat('Hospital white',(.82,.86,.88,1),.5),
      'blue':mat('Hospital blue',(.19,.32,.44,1),.56,.02,0,.08),
      'wall':mat('Warm hospital plaster',(.58,.48,.43,1),.9,0,0,.12),
      'floor':mat('Polished hospital vinyl',(.27,.34,.35,1),.24,.08,0,.03),
      'metal':mat('Brushed stainless steel',(.42,.48,.52,1),.25,.72),
      'glass':mat('Blue glass',(.055,.18,.28,1),.16,.25),
      'dark':mat('Charcoal',(.025,.035,.045,1),.55),
      'wood':mat('Warm wood',(.28,.13,.055,1),.46),
      'gold':mat('Pendant gold',(.65,.37,.08,1),.22,.72),
      'red':mat('Emergency red',(.62,.015,.025,1),.25),
      'green':mat('Monitor green',(.08,.55,.3,1),.25),
    }

# ---------- character geometry ----------
def create_hair_groom(root, center, mats, style='short', identity=None):
    """Scalp-attached, deterministic strand groom built as one multi-spline curve object.

    The head is an ellipsoid matching the head mesh at (0,-.01,2.83), scale
    (.47,.405,.59). Roots are sampled over the upper and lateral scalp rather
    than placed on a floating cap. A hidden close-fitting underlayer prevents
    gaps between strands without acting as the visible hairstyle.
    """
    import random
    identity = identity if isinstance(identity, dict) else {}
    x, y, z = center
    seed = int(identity.get('seed', 184201))
    count = max(1200, min(12000, int(identity.get('strand_count', 7000))))
    density = str(identity.get('density', 'very_dense')).lower()
    if density in ('very_dense', 'ultra_dense'):
        count = max(count, 7000)
    rng = random.Random(seed)

    # Ellipsoid scalp parameters: align to the actual head mesh.
    rx, ry, rz = .474, .409, .594
    cy, cz = -.01, 2.83
    # 2.12 rad reaches down the sides/back while leaving the lower face clear.
    max_theta = float(identity.get('coverage_angle', 2.12))
    max_theta = max(1.65, min(2.35, max_theta))
    color = identity.get('color', '#241812')
    base_col = hexcol(color, (.025, .018, .016, 1))
    hair_mat = mat('Hair | strand base '+str(seed), base_col, .29)
    # Fine color variation is achieved through three closely related materials.
    mats_hair = [hair_mat]
    for idx, factor in enumerate((.78, 1.12)):
        c = tuple(max(0.0, min(1.0, base_col[k] * factor)) for k in range(3)) + (1,)
        mats_hair.append(mat('Hair | natural variation %d %d'%(seed,idx), c, .3))

    curve = bpy.data.curves.new('Advanced Human Hair | %d strands'%count, 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 1
    curve.bevel_depth = float(identity.get('strand_radius', .00165))
    curve.bevel_resolution = 1
    curve.resolution_u = 1
    curve.use_fill_caps = True
    for hm in mats_hair:
        curve.materials.append(hm)

    # v18.3 repair (a): facial exclusion mask — mirrors
    # hybrid_hair_engine.in_face_region / in_eye_box. No strand root may
    # sit in the face region (front y < -0.25, z < 2.95) or inside an eye
    # bounding box. Roots that fall there are re-sampled (same rng stream)
    # up to 40 times; if still inside, the strand is skipped.
    def _in_face_region(px, py, pz):
        if py < -0.25 and pz < 2.95:
            return True
        for ex in (-0.19, 0.19):
            if (abs(px - ex) <= 0.17 and abs(py + 0.365) <= 0.10
                    and abs(pz - 2.94) <= 0.11):
                return True
        return False
    golden = math.pi * (3.0 - math.sqrt(5.0))
    cos_limit = math.cos(max_theta)
    for i in range(count):
        u = (i + .5) / count
        cos_t = 1.0 - u * (1.0 - cos_limit)
        theta = math.acos(max(-1.0, min(1.0, cos_t)))
        phi = i * golden + rng.uniform(-.035, .035)

        # Ellipsoid surface point, outward normal and final root point
        # (root_pt includes the +normal*.002 offset, so the mask is checked
        # on the point that is actually built, not the pre-offset one).
        _ok = False
        for _attempt in range(41):
            st, ct = math.sin(theta), math.cos(theta)
            cp, sp = math.cos(phi), math.sin(phi)
            nx, ny, nz = st * cp, st * sp, ct
            px = x + rx * nx
            py = cy + ry * ny
            pz = cz + rz * nz
            normal = Vector((nx / rx, ny / ry, nz / rz)).normalized()
            root_pt = Vector((px, py, pz)) + normal * .002
            if not _in_face_region(root_pt.x, root_pt.y, root_pt.z):
                _ok = True
                break
            cos_t = 1.0 - rng.random() * (1.0 - cos_limit)
            theta = math.acos(max(-1.0, min(1.0, cos_t)))
            phi = rng.uniform(0, 2 * math.pi)
        if not _ok:
            continue

        # Hair direction: generally swept from crown toward back/side, with
        # a small front fringe component. Each strand stays close to scalp.
        tangent = Vector((.38 + .22 * math.sin(phi), .72 + .18 * math.cos(phi), .18))
        tangent -= normal * tangent.dot(normal)
        if tangent.length < 1e-5:
            tangent = Vector((1, 0, 0))
        tangent.normalize()
        # Short, medium and long profiles retain the same identity logic.
        length = {'short': (.075, .145), 'medium': (.13, .25),
                  'long': (.22, .40), 'curly': (.10, .23)}.get(style, (.075, .145))
        strand_len = rng.uniform(*length)
        if style == 'curly':
            bend = rng.uniform(.018, .045)
        else:
            bend = rng.uniform(.006, .025)
        root_pt = Vector((px, py, pz)) + normal * .002
        mid_pt = root_pt + tangent * (strand_len * .52) + normal * (strand_len * .20)
        tip_pt = root_pt + tangent * strand_len + normal * (strand_len * .38)
        # v18.3: the old tip-z shelf clamp (forcing tips to cz-.04) made
        # every tip sit on the flat shelf z>=2.79 (v18.2 failure #2).
        # Removed: tips now follow the strand tangent.

        spn = curve.splines.new('POLY')
        spn.points.add(2)
        for point, co, radius in zip(
            spn.points, (root_pt, mid_pt, tip_pt), (1.0, .72, .025)
        ):
            point.co = (co.x, co.y, co.z, 1.0)
            point.radius = radius
        spn.material_index = rng.choices((0, 1, 2), weights=(.72, .14, .14))[0]

    groom = bpy.data.objects.new('Advanced Human Hair | %s | %d strands'%(style,count), curve)
    bpy.context.collection.objects.link(groom)
    parent_keep(groom, root)
    groom['hair_system'] = 'advanced_human_hair'
    groom['hair_identity_locked'] = bool(identity.get('locked', True))
    groom['hair_seed'] = seed
    groom['strand_count'] = count
    groom['coverage'] = 'upper scalp + temples + sides + crown + back'
    groom['style'] = style
    return groom

def create_character(key, spec, mats, x, y, z=0):
    root=bpy.data.objects.new('CHAR_'+key,None);bpy.context.collection.objects.link(root);root.location=(x,y,z)
    objects_before=set(bpy.data.objects)
    skin=mats['skin'];hairmat=mats['hair']
    clothing=hexcol(spec.get('pakaian',''))
    outfitmat=mat('Costume '+key,clothing,.68,0,0,.16)
    inner=mat('Inner garment '+key,(.78,.78,.74,1),.72,0,0,.1)
    pants=mat('Trousers '+key,(.12,.15,.19,1),.7,0,0,.08)
    shoe=mat('Shoes '+key,(.035,.04,.05,1),.42,.05)
    # torso tapered, tailored mesh
    rings=[(1.12,.34,.23),(1.35,.43,.27),(1.72,.48,.29),(2.02,.39,.25),(2.14,.27,.22)]
    verts=[];faces=[];n=32
    for zz,rx,ry in rings:
        for j in range(n):
            a=2*math.pi*j/n;verts.append((math.cos(a)*rx,math.sin(a)*ry,zz))
    for k in range(len(rings)-1):
        for j in range(n):a=k*n+j;b=k*n+(j+1)%n;faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(n-1,-1,-1)));faces.append(tuple((len(rings)-1)*n+j for j in range(n)))
    me=bpy.data.meshes.new('Tailored torso mesh');me.from_pydata(verts,[],faces);me.update();tor=bpy.data.objects.new('Torso '+key,me);bpy.context.collection.objects.link(tor);assign(tor,outfitmat);smooth(tor);parent_keep(tor,root)
    # collar and shirt inset
    col=uv('Neck',(0,0,2.22),(.18,.18,.23),skin);parent_keep(col,root)
    # neck garment collar
    collar=uv('Collar',(0,-.005,2.15),(.25,.23,.11),inner);parent_keep(collar,root)
    # head anatomical oval, slightly tapered jaw
    head=uv('Head '+key,(0,-.01,2.83),(.47,.405,.59),skin,48,32);head.modifiers.new('Face silhouette smoothing','SUBSURF').levels=1;parent_keep(head,root)
    # jaw/chin soft volume
    chin=uv('Chin',(0,-.235,2.49),(.29,.205,.17),skin);parent_keep(chin,root)
    # ears
    for side in (-1,1):
        ear=uv('Ear',(.47*side,-.005,2.82),(.105,.105,.18),skin);parent_keep(ear,root)
        earin=uv('Ear inset',(.49*side,-.09,2.82),(.045,.025,.09),mats['skin_light']);parent_keep(earin,root)
    # eyes, iris, eyelid curves, brows
    for side in (-1,1):
        ex=.19*side
        eye=uv('Eye white',(ex,-.365,2.94),(.115,.055,.09),mats['eye']);parent_keep(eye,root)
        iris=uv('Iris',(ex,-.414,2.94),(.047,.023,.052),mats['iris']);parent_keep(iris,root)
        pup=uv('Pupil',(ex,-.433,2.94),(.022,.012,.03),mats['pupil']);parent_keep(pup,root)
        brow=curve_obj('Eyebrow',[(ex-.11,-.385,3.10),(ex,-.405,3.13),(ex+.11,-.385,3.10)],.024,mats['brow']);parent_keep(brow,root)
        lid=curve_obj('Upper eyelid',[(ex-.12,-.39,2.95),(ex,-.414,3.035),(ex+.12,-.39,2.95)],.012,skin);parent_keep(lid,root)
    # nose bridge and rounded tip
    nose=uv('Nose bridge',(0,-.405,2.78),(.075,.09,.17),skin);parent_keep(nose,root)
    tip=uv('Nose tip',(0,-.47,2.70),(.09,.075,.065),mats['skin_light']);parent_keep(tip,root)
    # mouth cavity and lips; front-facing toward -Y
    mouth=uv('Mouth cavity',(0,-.421,2.575),(.105,.012,.022),mats['mouth'],40,24);parent_keep(mouth,root)
    mouth['role']='mouth_viseme_driver'
    upper=curve_obj('Upper lip',[(-.13,-.434,2.59),(0,-.45,2.605),(.13,-.434,2.59)],.016,mats['lip']);parent_keep(upper,root)
    lower=curve_obj('Lower lip',[(-.11,-.434,2.555),(0,-.45,2.535),(.11,-.434,2.555)],.018,mats['lip']);parent_keep(lower,root)
    # hair/hijab selection
    label=str(spec.get('pakaian','')).lower()
    if 'hijab' in label or 'kerudung' in label:
        hij=mat('Hijab fabric',(.28,.23,.21,1),.82,0,0,.18)
        hood=uv('Hijab crown',(0,.02,2.94),(.55,.49,.68),hij);parent_keep(hood,root)
        drape=uv('Hijab drape',(0,.12,2.26),(.58,.36,.62),hij);parent_keep(drape,root)
        # face opening kept clear
    else:
        hair_identity = spec.get('hair_identity', {}) if isinstance(spec.get('hair_identity', {}), dict) else {}
        hair_style = str(hair_identity.get('style', spec.get('hairstyle', 'short'))).lower()
        system = str(hair_identity.get('system', '')).lower()
        # v18.4 dispatch rule, unchanged from v18.3 (documented in hybrid_hair_engine.py):
        # the hybrid engine is the default when hair_identity.system ==
        # 'hybrid_hair_engine' OR the anime test style is requested.
        # Every other identity uses the stock groom (kept, never deleted).
        # Legacy WebGL files are untouched and the legacy WebGL hair
        # system is NOT reactivated as a default.
        if system == 'hybrid_hair_engine' or hair_style == 'anime':
            try:
                from hybrid_hair_engine import build_hybrid_hair
            except ImportError:
                build_hybrid_hair = None
            if build_hybrid_hair is not None:
                lock_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         '..', 'assets', 'templates',
                                         'hair_identity_lock.json')
                build_hybrid_hair(root, mats, hair_identity, lock_path=lock_path)
            else:
                create_hair_groom(root, (0, .025, 3.22), mats, 'short', hair_identity)
        else:
            if hair_style not in ('short', 'medium', 'long', 'curly'):
                hair_style = 'short'
            create_hair_groom(root, (0, .025, 3.22), mats, hair_style, hair_identity)
    # limbs: shaped shoulder caps, upper/lower arm, palms, five fingers per hand
    for side in (-1,1):
        sx=.48*side
        sh=uv('Deltoid',(sx,0,1.98),(.22,.23,.23),outfitmat);parent_keep(sh,root)
        elbow=(.64*side,-.01,1.48);wrist=(.67*side,-.035,1.08)
        ua=cyl('Upper arm',(sx,0,1.94),elbow,.16,.125,outfitmat);parent_keep(ua,root)
        el=uv('Elbow',elbow,(.13,.13,.13),outfitmat);parent_keep(el,root)
        fa=cyl('Forearm',elbow,wrist,.125,.095,outfitmat);parent_keep(fa,root)
        hand=uv('Palm',(.68*side,-.06,1.00),(.115,.075,.15),skin);parent_keep(hand,root)
        for j in range(5):
            fx=(.68*side)+(j-2)*.042;length=.13 if j!=0 else .10
            f=cyl('Finger',(fx,-.065,.97),(fx+side*.008,-.075,.97-length),.022,.016,skin,12);parent_keep(f,root)
            kn=uv('Finger joint',(fx+side*.008,-.075,.97-length),(.019,.019,.02),skin,16,10);parent_keep(kn,root)
        # legs and shoes
        hipx=.22*side
        hip=uv('Hip',(hipx,0,1.08),(.23,.25,.27),pants);parent_keep(hip,root)
        knee=(.24*side,-.005,.58);ankle=(.25*side,-.02,.16)
        thigh=cyl('Thigh',(hipx,0,1.02),knee,.20,.145,pants);parent_keep(thigh,root)
        kneecap=uv('Knee',knee,(.15,.16,.15),pants);parent_keep(kneecap,root)
        calf=cyl('Calf',knee,ankle,.145,.095,pants);parent_keep(calf,root)
        boot=uv('Shoe',(.27*side,-.10,.10),(.17,.28,.10),shoe);parent_keep(boot,root)
    # costume accents by garment category
    if 'jas' in label or 'setelan' in label or 'blazer' in label:
        for side in (-1,1):
            lap=curve_obj('Lapel',[(.02*side,-.27,2.08),(.15*side,-.30,1.88),(.26*side,-.27,1.76)],.025,inner);parent_keep(lap,root)
        tie=cube('Tie',(0,-.292,1.83),(.09,.035,.42),mats['red'],.02);parent_keep(tie,root)
    if 'pasien' in label:
        stripe=cube('Patient placket',(0,-.275,1.75),(.035,.018,.5),inner,.01);parent_keep(stripe,root)
    if 'kardigan' in label:
        for zz in (1.45,1.58,1.71,1.84):
            b=uv('Knit button',(0,-.293,zz),(.022,.014,.022),mats['gold'],16,8);parent_keep(b,root)
    # armature skeleton as animation rig foundation
    armdata=bpy.data.armatures.new('Rig '+key);arm=bpy.data.objects.new('RIG_'+key,armdata);bpy.context.collection.objects.link(arm);arm.location=(0,0,0);arm.show_in_front=True
    bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    bones=[('root',(0,0,.1),(0,0,1.1),None),('spine',(0,0,1.1),(0,0,2.1),'root'),('neck',(0,0,2.1),(0,0,2.45),'spine'),('head',(0,0,2.45),(0,0,3.3),'neck'),('upper_arm.L',(-.48,0,2),(-.64,0,1.48),'spine'),('upper_arm.R',(.48,0,2),(.64,0,1.48),'spine'),('forearm.L',(-.64,0,1.48),(-.67,0,1.08),'upper_arm.L'),('forearm.R',(.64,0,1.48),(.67,0,1.08),'upper_arm.R'),('thigh.L',(-.22,0,1.08),(-.24,0,.58),'root'),('thigh.R',(.22,0,1.08),(.24,0,.58),'root'),('shin.L',(-.24,0,.58),(-.25,0,.16),'thigh.L'),('shin.R',(.24,0,.58),(.25,0,.16),'thigh.R')]
    for name,headp,tailp,par in bones:
        b=armdata.edit_bones.new(name);b.head=headp;b.tail=tailp
        if par:b.parent=armdata.edit_bones.get(par)
    bpy.ops.object.mode_set(mode='OBJECT');arm.select_set(False);arm.parent=root
    # Bind separate stylized body components to articulated bones while preserving their world transforms.
    def bone_for(obj):
        nm=obj.name.lower();sx=obj.location.x
        side='L' if sx<0 else 'R'
        if any(t in nm for t in ('head','chin','ear','eye','iris','pupil','eyebrow','eyelid','nose','mouth','lip','hair','hijab')): return 'head'
        if any(t in nm for t in ('upper arm','deltoid','elbow')): return 'upper_arm.'+side
        if any(t in nm for t in ('forearm','palm','finger')): return 'forearm.'+side
        if any(t in nm for t in ('hip','thigh','knee')): return 'thigh.'+side
        if any(t in nm for t in ('calf','shoe')): return 'shin.'+side
        return 'spine'
    for obj in list(bpy.data.objects):
        if obj in objects_before or obj in (root,arm) or obj.parent is not root: continue
        bname=bone_for(obj)
        if arm.data.bones.get(bname):
            mw=obj.matrix_world.copy();obj.parent=arm;obj.parent_type='BONE';obj.parent_bone=bname;obj.matrix_world=mw
    # skeletal motion is applied to the bound head, torso and limb components
    arm.animation_data_create();arm.animation_data.action=bpy.data.actions.new('Idle and dialogue rig '+key)
    for f in (1, int(240*FPS)):
        arm.pose.bones['spine'].rotation_mode='XYZ';arm.pose.bones['spine'].rotation_euler[0]=.012 if f%2 else -.012
        arm.pose.bones['spine'].keyframe_insert(data_path='rotation_euler',frame=f,group='spine')
    # mouth open/close for generic dialogue; individual viseme keys are added by dialogue scheduler
    mouth.scale=(1,1,1);mouth['role']='mouth_viseme_driver'
    return {'root':root,'arm':arm,'mouth':mouth,'head':head,'key':key,'spec':spec}

# ---------- environment ----------
def hospital_set(m):
    floor=cube('Hospital floor',(0,1,-.18),(18,24,.35),m['floor'],.04)
    for x in (-8.5,8.5):cube('Hospital wall',(x,4,3.3),(.35,20,6.8),m['wall'],.02)
    cube('Back wall',(0,10,3.3),(17,.35,6.8),m['wall'],.02)
    # windows, wall trim and soft practical lighting
    for x in (-5.8,5.8):
        cube('Window frame',(x,9.78,4.0),(2.5,.18,2.1),m['dark'],.04)
        cube('Window glass',(x,9.66,4.0),(2.25,.05,1.85),m['glass'],.02)
    # hospital bed in foreground center
    cube('Bed base',(0,1.0,.55),(2.2,3.8,.28),m['white'],.13)
    cube('Mattress',(0,.9,.83),(2.05,3.5,.34),m['white'],.18)
    cube('Pillow',(0,-.48,1.08),(1.0,.58,.20),m['white'],.1)
    for x in (-.95,.95):
        for y in (-.55,2.5):cyl('Bed leg',(x,y,.05),(x,y,.53),.055,.055,m['metal'])
        cyl('Bed rail',(x,-.65,1.1),(x,2.65,1.1),.035,.035,m['metal'])
    # TV, monitor, IV stand
    cube('Television frame',(-4.3,8.9,3.7),(2.4,.25,1.45),m['dark'],.08)
    cube('Television screen',(-4.3,8.73,3.7),(2.18,.04,1.2),m['glass'],.02)
    cube('Monitor housing',(4.4,8.8,2.5),(1.25,.2,1.1),m['dark'],.06)
    cube('Monitor display',(4.4,8.67,2.5),(1.06,.03,.87),m['green'],.02)
    cyl('IV pole',(2.2,1.8,.1),(2.2,1.8,3.7),.025,.025,m['metal'])
    for dx in (-.28,.28):
        cyl('IV hanger',(2.2,1.8,3.55),(2.2+dx,1.8,3.72),.018,.018,m['metal'])
        uv('IV fluid bag',(2.2+dx,1.8,3.37),(.14,.09,.23),m['white'])
    # doorway at far right
    cube('Door frame',(7.3,7.7,2.3),(1.8,.28,4.6),m['wood'],.05)
    cube('Door',(7.3,7.5,2.25),(1.55,.12,4.35),m['dark'],.03)
    # ceiling practicals and area lights
    cube('Ceiling panel',(0,2.8,6.55),(4.2,2.0,.12),m['white'],.12)
    bpy.ops.object.light_add(type='AREA',location=(0,-2,5.8));key=bpy.context.object;key.name='Large soft key';key.data.energy=1500;key.data.shape='DISK';key.data.size=6;key.rotation_euler=(radians(22),0,0)
    bpy.ops.object.light_add(type='AREA',location=(5,5,4.8));rim=bpy.context.object;rim.name='Warm rim';rim.data.energy=900;rim.data.color=(1.0,.72,.52);rim.data.size=4;rim.rotation_euler=(radians(30),0,radians(135))
    bpy.ops.object.light_add(type='AREA',location=(-5,7,4.2));fill=bpy.context.object;fill.name='Cool fill';fill.data.energy=750;fill.data.color=(.58,.76,1.0);fill.data.size=5;fill.rotation_euler=(radians(25),0,radians(-35))
    return floor

# ---------- camera and timeline ----------
def camera_for_scene(scene, index, focus_obj):
    bpy.ops.object.camera_add(location=(0,-10,3.1));cam=bpy.context.object;cam.name='Camera_'+str(index)
    target=focus_obj.location+Vector((0,0,1.85)) if focus_obj else Vector((0,0,1.8))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=48;cam.data.dof.use_dof=True;cam.data.dof.focus_object=focus_obj;cam.data.dof.aperture_fstop=4.5
    scene.camera=cam;return cam

def key_dialogue(char, row, start, fps):
    mode=str(row.get('mode','dialog')).lower()
    if mode in ('vo_narasi','vo_batin','vo_closing') or row.get('bicara') is False:return
    a=float(row.get('mulai_sec',0));b=float(row.get('selesai_sec',a+2));
    # JSON viseme times are relative offsets (v5.4 currently stores them under t).
    seq=row.get('viseme_seq') or []
    events=[]
    for v in seq:
        off=float(v.get('offset_sec',v.get('t',0)))
        events.append((a+off,str(v.get('v','A')).upper()))
    if not events:
        # deterministic phonetic fallback; explicitly an estimate, never waveform-level phoneme alignment
        text=str(row.get('teks',''));vowels=[c.upper() for c in text if c.lower() in 'aiueo']
        span=max(.1,b-a)
        for i,v in enumerate(vowels[:min(24,len(vowels))]):events.append((a+span*(i+1)/(min(24,len(vowels))+1),v))
    for t,v in events:
        f=max(1,int((start+t)*fps));dur=max(1,int(.07*fps))
        shape={'A':(1,1,1.8),'I':(.72,1,.55),'U':(.72,1,.7),'E':(1,1,.8),'O':(.85,1,1.35)}.get(v,(1,1,1))
        char['mouth'].scale=shape;char['mouth'].keyframe_insert(data_path='scale',frame=f)
        char['mouth'].scale=(1,1,1);char['mouth'].keyframe_insert(data_path='scale',frame=f+dur)

def add_audio(scene, audio_path, offset, audio_map=''):
    if not audio_path or not os.path.exists(audio_path):return None
    ed=scene.sequence_editor_create();strip=None
    if audio_map and os.path.exists(audio_map):
        mp=json.load(open(audio_map,encoding='utf8'))
        for item in mp.get('clips',[]):
            fpath=item.get('file',audio_path)
            if not os.path.exists(fpath):continue
            st=ed.strips.new_sound('VO_'+str(item.get('kode','clip')),fpath,1,int(float(item.get('timeline_start_sec',0))*FPS))
            wav_start=float(item.get('wav_start_sec',0));wav_end=float(item.get('wav_end_sec',0))
            st.frame_offset_start=int(wav_start*FPS)
            if wav_end>0:
                with wave.open(fpath,'rb') as wf: source_dur=wf.getnframes()/wf.getframerate()
                st.frame_offset_end=max(0,int((source_dur-wav_end)*FPS))
        return 'mapped'
    strip=ed.strips.new_sound('External AI Studio WAV',audio_path,1,int(offset*FPS))
    strip.volume=1.0
    return 'external_wav_attached'

# ---------- main ----------
def main():
    A=cli();cfg=json.load(open(A.json,encoding='utf8'))
    if cfg.get('schema_version','').startswith('v5.4') is False:raise RuntimeError('Input bukan schema v5.4 yang diharapkan')
    if int(cfg.get('fps',60))!=60:raise RuntimeError('JSON sumber harus 60 FPS; tidak akan diam-diam diubah')
    if cfg.get('render_pipeline_lock',{}).get('fallback_to_2d') is True:raise RuntimeError('fallback_to_2d harus false')
    w,h=map(int,A.resolution.lower().split('x'));fps=A.fps
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for d in bpy.data.materials:d.users=0
    scene=bpy.context.scene;scene.render.engine=A.engine
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.render.fps=fps;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=False
    if A.engine=='CYCLES':scene.cycles.samples=A.samples;scene.cycles.use_denoising=True
    else:
        scene.eevee.taa_render_samples=max(32,A.samples) if hasattr(scene,'eevee') else None
    scene.view_settings.view_transform='AgX'
    scene.world.color=(.12,.12,.12)
    mats=make_materials();hospital_set(mats)
    # Character cast and stable staging positions around bed.
    roster=cfg.get('character_costume_lock',{})
    positions={'fadboy':(0,.7,0),'ibu_fadboy':(-2.0,-.1,0),'perawat':(2.0,.5,0),'pasien_sebelah':(-3.5,1.5,0),'penyiar_tv':(-4.3,8.35,2.5),'suami_pasien_sebelah':(-3.0,-.5,0),'tamu_misterius':(3.5,-.4,0)}
    chars={}
    for k,spec in roster.items():
        pos=positions.get(k,(len(chars)*1.4-3,2,0));chars[k]=create_character(k,spec,mats,*pos)
    # TV anchor character is miniaturized and positioned behind screen, but remains part of same cast.
    if 'penyiar_tv' in chars:chars['penyiar_tv']['root'].scale=(.30,.30,.30)
    # Timeline: part 1 timestamps are absolute 0..125s; part 2 timestamps reset and are offset by 125s.
    # This offset is an adapter only: source JSON values remain untouched.
    scene_ranges=[];total=0.0
    for idx,sc in enumerate(cfg.get('adegan',[])):
        rows=sc.get('dialog',[])
        local_start=min([float(r.get('mulai_sec',0)) for r in rows] or [0])
        local_end=max([float(r.get('selesai_sec',0)) for r in rows] or [0])
        offset=125.0 if idx>=4 else 0.0
        start=offset+local_start;end=offset+local_end
        scene_ranges.append((start,end,offset,sc));total=max(total,end)
    if not scene_ranges:raise RuntimeError('JSON tidak memiliki adegan')
    # Scene camera shots and speaker acting, preserving dialogue order.
    focus_map={'fadboy':'fadboy','perawat':'perawat','tamu_misterius':'tamu_misterius','ibu_fadboy':'ibu_fadboy','penyiar_tv':'penyiar_tv'}
    for idx,(start,end,offset,sc) in enumerate(scene_ranges):
        target=focus_map.get(str(sc.get('kamera',{}).get('focus_lock_target','fadboy')).lower(),'fadboy')
        focus=chars.get(target,chars.get('fadboy'))
        cam=camera_for_scene(scene,idx,focus['root'] if focus else None)
        marker=scene.timeline_markers.new('SHOT_'+str(idx+1),frame=max(1,int(start*fps)))
        marker.camera=cam
        # Slight camera move, no random camera jumps.
        cam.location.x += (-.35 if idx%2 else .35);cam.location.z += .15
        cam.keyframe_insert(data_path='location',frame=max(1,int(start*fps)))
        cam.location.x += .28;cam.location.z += .06;cam.keyframe_insert(data_path='location',frame=max(1,int(end*fps)))
        for row in sc.get('dialog',[]):
            speaker=int(row.get('speaker',-1));char=next((c for c in chars.values() if int(c['spec'].get('speaker_id',-99))==speaker),None)
            if char:
                key_dialogue(char,row,offset,fps)
                # speaker emphasis: slight head turn and forward lean, no change to script or staging order
                t0=start+float(row.get('mulai_sec',0));t1=start+float(row.get('selesai_sec',0))
                arm=char['arm'];pb=arm.pose.bones.get('head')
                if pb:
                    pb.rotation_mode='XYZ';pb.rotation_euler[0]=radians(-3);pb.keyframe_insert(data_path='rotation_euler',frame=max(1,int(t0*fps)))
                    pb.rotation_euler[0]=0;pb.keyframe_insert(data_path='rotation_euler',frame=max(1,int(t1*fps)))
                for bn in ('upper_arm.L','upper_arm.R','forearm.L','forearm.R'):
                    bp=arm.pose.bones.get(bn)
                    if bp:
                        bp.rotation_mode='XYZ';sign=-1 if bn.endswith('.L') else 1
                        bp.rotation_euler[1]=radians(sign*5);bp.keyframe_insert(data_path='rotation_euler',frame=max(1,int(t0*fps)))
                        bp.rotation_euler[1]=0;bp.keyframe_insert(data_path='rotation_euler',frame=max(1,int(t1*fps)))
        # keep the scene's location / lighting cue in timeline metadata
    # Add a cinematic camera default for the full timeline if frame camera assignment got replaced.
    scene.frame_start=1;scene.frame_end=int(total*fps)
    # External WAV is preserved as-is. The known WAV belongs to part 2; default start is 125s.
    audio_status=add_audio(scene,A.audio,A.audio_offset,A.audio_map)
    if A.audio and os.path.exists(A.audio):
        with wave.open(A.audio,'rb') as wf: wav_dur=wf.getnframes()/wf.getframerate()
        audio_end=A.audio_offset+wav_dur
        if audio_end>total:scene.frame_end=int(audio_end*fps)
    scene.render.filepath=os.path.abspath(A.out)
    scene.render.image_settings.file_format='FFMPEG';scene.render.ffmpeg.format='MPEG4';scene.render.ffmpeg.codec='H264';scene.render.ffmpeg.constant_rate_factor='HIGH';scene.render.ffmpeg.audio_codec='AAC'
    scene.render.ffmpeg.audio_mixrate=48000
    scene.render.use_file_extension=True
    scene.render.use_sequencer=True
    scene.render.image_settings.color_mode='RGB'
    scene.render.resolution_percentage=100
    if A.preview:
        scene.frame_set(int(min(total/2,40)*fps));scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.splitext(os.path.abspath(A.out))[0]+'_preview.png';bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1);bpy.ops.render.render(animation=True)
    report={'renderer':'Chand Eze v18 Blender Cinematic','version':VERSION,'schema_version':cfg.get('schema_version'),'source_json':os.path.basename(A.json),'source_json_modified':False,'fps':fps,'resolution':[w,h],'scene_count':len(scene_ranges),'dialogue_count':sum(len(s.get('dialog',[])) for s in cfg.get('adegan',[])),'timeline_scene_end_sec':total,'audio_file':os.path.basename(A.audio) if A.audio else None,'audio_duration_sec':wav_dur if A.audio and os.path.exists(A.audio) else None,'audio_offset_sec':A.audio_offset,'audio_end_sec':audio_end if A.audio and os.path.exists(A.audio) else None,'audio_status':audio_status,'note':'Viseme keys use source v5.4 offsets or deterministic text estimates. For speaker-grouped WAV, provide --audio-map for exact per-line clip placement.'}
    rp=os.path.splitext(os.path.abspath(A.out))[0]+'_render_report.json';json.dump(report,open(rp,'w',encoding='utf8'),ensure_ascii=False,indent=2)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
