import json,re,sys,pathlib
sys.path.insert(0,'/home/claude/duel')
exec(open('/home/claude/duel/build.py').read().split("ARGS=")[0])   # voice-timed, cleaned subtitles
D=221.7
# ---- camera plan: (start, preset, focus) ----
SHOTS="""0 orbit_hero arena
5.3 dolly_in_dramatic penjaga
9.6 over_the_shoulder penguasa
14 dolly_in_dramatic penjaga
18.5 whip_pan_focus penguasa
23.5 orbit_hero penguasa
28 orbit_hero arena
35 low_angle_track penjaga
41.3 dolly_in_dramatic penguasa
48 over_the_shoulder penguasa
55 orbit_hero penguasa
61.5 low_angle_track penguasa
65.5 dolly_in_dramatic penguasa
69.7 whip_pan_focus penjaga
76 over_the_shoulder penjaga
82 dolly_in_dramatic penjaga
87 low_angle_track penjaga
92 orbit_hero penjaga
96.8 orbit_hero arena
101 over_the_shoulder penjaga
106 low_angle_track penguasa
111 orbit_hero arena
117.5 dolly_in_dramatic penjaga
122.5 low_angle_track penjaga
127.2 whip_pan_focus penguasa
133 over_the_shoulder penguasa
140 dolly_in_dramatic penguasa
148 dolly_in_dramatic penjaga
151.5 low_angle_track penjaga
157.5 low_angle_track penjaga
164 over_the_shoulder penguasa
168 dolly_in_dramatic penjaga
170.5 orbit_hero arena
175 whip_pan_focus penguasa
178.3 dolly_in_dramatic penguasa
183.8 orbit_hero penguasa
189.4 dolly_in_dramatic penjaga
192 orbit_hero arena
199 low_angle_track penjaga
206 dolly_in_dramatic penjaga
213 orbit_hero arena""".split('\n')
SHOTS=[(float(a),b,c) for a,b,c in (l.split() for l in SHOTS)]
# ---- base blocking keyframes (t, x, z, y) : x = left/right, z = depth, y = only for the leap ----
KEY={'penguasa':[(0,3,0,0),(127,3,0,0),(172.1,3,0,0),(173.6,6.2,0,0),(D,6.2,0,0)],
 'penjaga':[(0,-3,0,0),(96.8,-3,0,0),(98,-4.6,0,0),(111,-2.4,0,0),(127,-1.3,0,0),(151.5,-.9,0,0),(157.5,-.9,0,0),(161,1,0,9),(170.5,1.6,0,9),(172.1,1.2,0,0),(176,.4,0,0),(D,.4,0,0)]}
def kf(n,t):
    k=KEY[n]
    for (a,*p),(b,*q) in zip(k,k[1:]):
        if a<=t<=b:u=(t-a)/(b-a or 1);return [round(i+(j-i)*u,2) for i,j in zip(p,q)]
    return list(k[-1][1:])
# ---- agile beats (every 1.6-2.3 s per actor) ----
def A(j,d,dx=0,dz=0,lean=0,arms=None):return dict(jenis=j,durasi=d,dx=dx,dz=dz,lean_deg=lean,anticipation_sec=0.14,decel_curve='easeOutCubic',**({'lengan':arms} if arms else {}))
FIGHT=[A('sidestep_evade',.7,dz=.7,lean=6),A('guard_brace',1.1,arms='guard'),A('turn_pivot',.7,dz=-.4),A('sprint_dash',.8,dx=.6,lean=14),A('sidestep_evade',.7,dz=-.7,lean=-6),A('gesture_react',1.0,arms='talk')]
TALK=[A('gesture_react',1.1,arms='point'),A('turn_pivot',.8,dz=.35),A('gesture_react',1.1,arms='talk'),A('sidestep_evade',.8,dz=-.35,lean=4),A('gesture_react',1.1,arms='spread')]
CALM=[A('turn_pivot',.9,dz=.25),A('gesture_react',1.0,arms='low'),A('sidestep_evade',.9,dz=-.25)]
def beats(n):
    out=[];t=0.6 if n=='penguasa' else 1.3;i=0 if n=='penguasa' else 2
    while t<D-2:
        sp=next((s[2][0] for s in SC if s[0]<=t<s[1]),'')
        talking=sp.startswith('Penguasa') if n=='penguasa' else sp.startswith('Penjaga')
        down=(n=='penguasa' and t>=173.6)
        air=(n=='penjaga' and 157<=t<173)
        pool=CALM if (down or t>=189.4) else TALK if talking else FIGHT if 96.8<=t<173 else CALM+TALK[:2]
        if not air:
            b=dict(pool[i%len(pool)])
            if down and b.get('lengan')=='low':b['lengan']='back'
            if 96.8<=t<173 and b['jenis']=='sprint_dash' and n=='penguasa':b=dict(FIGHT[1])
            out.append(dict(mulai=round(t,2),**b))
        t+=[1.9,1.7,2.1][i%3];i+=1
    return out
# scripted agile moments
BE={n:beats(n) for n in KEY}
def put(n,t,b):
    BE[n]=[x for x in BE[n] if not(t-.9<x['mulai']<t+b['durasi']+.3)]+[dict(mulai=t,**b)];BE[n].sort(key=lambda x:x['mulai'])
put('penjaga',98,A('sprint_dash',1.2,lean=16,arms='guard'));put('penjaga',155.6,A('land_crouch',1.9,arms='back'))
put('penjaga',157.5,A('leap_arc',3.5,arms='up'));put('penjaga',170.5,A('leap_arc',1.6,lean=30,arms='thrust'))
put('penjaga',172.1,A('land_crouch',1.2,arms='low'));put('penguasa',172.1,A('guard_brace',1.5,arms='back',lean=-18))
for t,j,arms in [(161.4,'turn_pivot','up'),(163.4,'guard_brace','back'),(165.4,'turn_pivot','up'),(167.4,'gesture_react','spread'),(169.1,'guard_brace','guard')]:
    BE['penjaga'].append(dict(mulai=t,**A(j,.9,arms=arms)))
for n,t,j in [('penguasa',171.2,'guard_brace'),('penguasa',174.3,'turn_pivot')]:BE[n].append(dict(mulai=t,**A(j,.8,arms='back')))
for l in BE.values():
    l.sort(key=lambda x:x['mulai'])
    for a,b in list(zip(l,l[1:])):
        if b['mulai']-a['mulai']>2.5:l.append(dict(mulai=round((a['mulai']+b['mulai'])/2,2),**A('turn_pivot',.7)))
    l.sort(key=lambda x:x['mulai'])
MAP={'turn_pivot':('whoosh_kecil','geser_kaki',-19),'sidestep_evade':('geser_kaki','desir_kain',-18),'guard_brace':('denting_zirah','engsel_baja',-18),'gesture_react':('desir_kain',None,-22),
 'sprint_dash':('whoosh_dash','langkah_batu',-13),'leap_arc':('lompat_angin','whoosh_kecil',-13),'land_crouch':('mendarat_berat','denting_zirah',-11)}
cues=[]
for n,l in BE.items():
    for b in l:
        a,c,db=MAP[b['jenis']];cues.append(dict(at=round(b['mulai']+.14,2),jenis=a,db=db,aktor=n))
        if c:cues.append(dict(at=round(b['mulai']+.14+b['durasi']*.6,2),jenis=c,db=db-4,aktor=n))
for i,(t,p,f) in enumerate(SHOTS):
    if i:cues.append(dict(at=t,jenis='kamera_whoosh' if p=='whip_pan_focus' else 'fokus_shutter',db=-17 if p=='whip_pan_focus' else -22,aktor='kamera'))
for t,j,db in [(23,'petir_kilat',-9),(101,'petir_kilat',-8),(103.2,'petir_kilat',-10),(108,'benturan_berat',-10),(111,'petir_kilat',-9),(123,'aura_dengung',-14),(140,'petir_kilat',-9),(151.6,'aura_dengung',-12),(172.1,'benturan_berat',-4),(172.15,'petir_kilat',-6),(199,'denting_zirah',-14)]:
    cues.append(dict(at=t,jenis=j,db=db,aktor='arena'))
cues.sort(key=lambda c:c['at'])
adegan=[]
for i,(t,p,f) in enumerate(SHOTS):
    e=SHOTS[i+1][0] if i+1<len(SHOTS) else D
    ak=[]
    for n in KEY:
        inner=[dict(t=round(k[0]-t,2),x=k[1],z=k[2],y=k[3]) for k in KEY[n] if t<k[0]<e]
        ring=[dict(t=0,**dict(zip('xzy',kf(n,t))))]+inner+[dict(t=round(e-t,2),**dict(zip('xzy',kf(n,e))))]
        ak.append(dict(nama=n,posisi=ring,aksi=[dict(b,mulai=round(b['mulai']-t,2)) for b in BE[n] if t<=b['mulai']<e],lihat='lawan'))
    dlg=[dict(mulai=round(max(s['a'],t)-t,2),selesai=round(min(s['b'],e)-t,2),nama=s['n'],teks=s['t'],warna=s['c']) for s in subs if s['b']>t and s['a']<e]
    adegan.append(dict(mulai=t,durasi=round(e-t,2),lokasi='studio',waktu='sore',kamera=dict(tipe=p,focus_lock_target=f),aktor=ak,dialog=dlg,
        bgm=dict(mood='tension_drone_pulse' if t<96.8 or t>=175 else 'epic_percussion_low',volume_db=-20 if t<96.8 or t>=175 else -18,duck_under_vo=True,fade_in_out_sec=0.8),
        sfx=[dict(c,at=round(c['at']-t,2)) for c in cues if t<=c['at']<e]))
cfg=dict(judul='Duel Fajar Zirah Hijau v3',fps=60,sinematik=True,fade_out=1.0,subtitle_safe_bottom_px=240,audio_mode='baked_in_engine',
 collision_policy=dict(ground_lock=True,pillar_clearance_m=0.85,actor_min_separation_m=0.55,page_surface_z0=True,foot_lock=True,
   pilar=[dict(x=x,z=z,radius=0.78) for x,z in [(-7.6,-8.2),(7.6,-8.2),(-7.6,8),(7.6,8)]],batas_dinding=dict(x=8.6,z_belakang=-9.1,z_depan=10.6),pilar_penghalang_kamera='disembunyikan'),
 character_costume_lock=dict(
  penjaga=dict(label='Penjaga Tangan Besi',mask_style='full_face',helm='besi gelap tertutup penuh + visor',visor_glow='#8fe0ff',baju='#2b2e38',sarung_tangan='besi raksasa #5b626d',aura='biru #3aa0ff',radius_m=1.25),
  penguasa=dict(label='Penguasa Zirah Hijau',desain='orisinal',zirah='tembaga #b8713f',kain='selempang pinggang hijau #1f8a5a',aksen='emas #e5b84a',visor='kaca amber',radius_m=1.0)),
 karakter={'penjaga':{'gender':'cowok'},'penguasa':{'gender':'cowok'}},adegan=adegan)
pathlib.Path('duel_fajar_zirah_hijau_v3.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=1))
print(len(adegan),'adegan',len(cues),'sfx',min(a['durasi'] for a in adegan),'tahan min')
