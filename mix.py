import json,glob,pathlib,subprocess,wave,numpy as np
H=pathlib.Path(__file__).resolve().parent;J=json.loads((H/'duel_fajar_zirah_hijau_v3.json').read_text())
vos=sorted(glob.glob(str(H/'vo/*.wav'))+glob.glob(str(H/'*.wav'))+glob.glob('/mnt/user-data/uploads/*.wav'));VO=vos[0] if vos else None;sr=44100;D=221.7;n=int(sr*D);r=np.random.default_rng(3)
v=np.zeros(n)
if VO:
    vo=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',VO,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,np.float32)
    v[:min(n,len(vo))]=vo[:n]
def lp(x,k):return np.convolve(x,np.ones(k)/k,'same')
T=lambda d:np.arange(int(d*sr))/sr
nz=lambda t:r.standard_normal(len(t))
def ring(t,fs,dec):return sum(np.sin(2*np.pi*f*t) for f in fs)*np.exp(-t*dec)
def swish(d,a,b):t=T(d);w=nz(t);return (lp(w,a)-lp(w,b))*np.sin(np.pi*t/d)**2
def step(t):return lp(nz(t),12)*np.exp(-t*30)
def make(j):
    if j=='geser_kaki':return swish(.3,6,30)
    if j=='desir_kain':return swish(.35,3,12)
    if j=='langkah_batu':t=T(.2);return step(t)+.5*ring(t,[140],35)
    if j=='denting_zirah':t=T(.35);return ring(t,[1870,2740,4100],14)
    if j=='engsel_baja':t=T(.3);return ring(t,[620,655],9)*np.sign(np.sin(2*np.pi*31*t))
    if j=='whoosh_kecil':return swish(.28,8,40)
    if j=='whoosh_dash':return swish(.45,10,80)
    if j=='lompat_angin':return swish(.7,14,120)
    if j=='kamera_whoosh':return swish(.32,4,25)
    if j=='fokus_shutter':t=T(.16);return nz(t)*(np.exp(-t*220)+np.exp(-np.abs(t-.08)*300))
    if j=='mendarat_berat':t=T(.5);return ring(t,[68],9)+2*step(t)
    if j=='benturan_berat':t=T(1.8);f=70*np.exp(-t*1.2)+28;return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*2.4)+2*lp(nz(t),40)*np.exp(-t*7)
    if j=='petir_kilat':t=T(2.2);return 8*lp(nz(t),220)*np.exp(-t*1.6)+.3*lp(nz(t),4)*np.exp(-t*14)
    if j=='aura_dengung':t=T(2.5);return (np.sin(2*np.pi*110*t)+np.sin(2*np.pi*165.5*t))*np.sin(np.pi*t/2.5)
    raise ValueError(j)
fx=np.zeros(n);bg=np.zeros(n)
for a in J['adegan']:
    for c in a['sfx']:
        x=make(c['jenis']);x=x/np.abs(x).max()*10**(c['db']/20);i=int((a['mulai']+c['at'])*sr);m=min(len(x),n-i)
        if m>0:fx[i:i+m]+=x[:m]
    i0,i1=int(a['mulai']*sr),min(n,int((a['mulai']+a['durasi'])*sr));t=np.arange(i0,i1)/sr
    if a['bgm']['mood']=='epic_percussion_low':
        x=np.sin(2*np.pi*48*t)*np.exp(-(t%.8)*9)+.35*np.sin(2*np.pi*96*t)*np.exp(-(t%1.6)*7)+.25*np.sin(2*np.pi*73.4*t)
    else:x=(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*82.4*t)+.3*np.sin(2*np.pi*110.3*t))*(.6+.4*np.sin(2*np.pi*.5*t))
    bg[i0:i1]=x/np.abs(x).max()*10**(a['bgm']['volume_db']/20)*1.4
env=lp(np.abs(v),int(.15*sr));k=np.clip(env/.05,0,1)
out=v+fx*(1-.25*k)+bg*(1-.35*k);tt=np.arange(n)/sr;out*=np.minimum(1,(D-tt)*2);m=np.abs(out).max()
if m>.97:out*=.97/m
with wave.open(str(H/'mix.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype('<i2').tobytes())
print('mix ok')
