"""Procedural music + SFX for the Terapi Tok Wan motion ad (original, code-generated; no third-party audio)."""
import numpy as np, wave, subprocess, os, sys
SR=44100
OUT=os.path.join(os.path.dirname(__file__),"..","tuam","assets","audio")
VOD=os.path.join(os.path.dirname(__file__),"..","tuam","assets","vo")
TOTAL=55.6
VO_STARTS=[0.4,5.3,14.6,23.0,35.9,42.4]
rng=np.random.default_rng(7)   # fixed seed -> reproducible

def t_(d): return np.arange(int(d*SR))/SR
def env(n,a,r,curve=3.0):
    e=np.ones(n); na=int(a*SR); nr=int(r*SR)
    if na>0: e[:na]=np.linspace(0,1,na)
    if nr>0: e[-nr:]*=np.linspace(1,0,nr)**curve if curve else np.linspace(1,0,nr)
    return e
def mix_in(buf,sig,t0,g=1.0):
    i=int(t0*SR); j=min(len(buf),i+len(sig))
    if i<len(buf) and j>i: buf[i:j]+=sig[:j-i]*g
def lp(x,k):  # one-pole smoothing
    y=np.zeros_like(x); a=1/(k+1); s=0.0
    for i,v in enumerate(x): s+=a*(v-s); y[i]=s
    return y
def reverb(x,wet=0.25,dec=1.6):
    n=int(dec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/(SR*dec/4.5)); ir[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))
    ir/=np.sqrt(np.sum(ir**2))
    from numpy.fft import rfft,irfft
    L=len(x)+n; y=irfft(rfft(x,L)*rfft(ir,L),L)[:len(x)]
    return x*(1-wet)+y*wet

# ---------------- SFX ----------------
def whoosh(d=0.55,f0=300,f1=3500):
    n=int(d*SR); noise=rng.standard_normal(n); t=np.arange(n)/SR
    f=np.geomspace(f0,f1,n); ph=2*np.pi*np.cumsum(f)/SR
    # band-ish noise: noise modulated by swept sine energy
    s=noise*(0.5+0.5*np.sin(ph)); s=lp(s,3)
    e=np.sin(np.pi*np.linspace(0,1,n))**2
    return s*e*0.5
def pop(f=880,d=0.16):
    t=t_(d); s=np.sin(2*np.pi*(f*(1+0.5*np.exp(-t*40)))*t)*np.exp(-t*28); return s*0.55
def tick(d=0.05):
    t=t_(d); return (rng.standard_normal(len(t))*np.exp(-t*160)*0.5+np.sin(2*np.pi*1800*t)*np.exp(-t*120)*0.3)
def ding(f=1318,d=1.1):
    t=t_(d); s=sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*r) for k,a,r in [(1,1,4),(2.76,.35,7),(5.4,.15,11)]); return s*0.4
def impact(d=0.7):
    t=t_(d); s=np.sin(2*np.pi*(55+90*np.exp(-t*18))*t)*np.exp(-t*7)*0.9
    n=lp(rng.standard_normal(len(t)),4)*np.exp(-t*20)*0.5; return s+n
def swish(d=0.28): return whoosh(d,900,5000)*0.7

SFX=[(0.30,'whoosh'),(0.55,'pop'),(2.85,'pop'),(5.00,'whoosh'),(7.10,'pop'),(10.10,'pop'),(12.90,'whoosh'),
 (15.20,'pop'),(18.55,'impact'),(21.90,'whoosh'),(23.10,'impact'),(24.00,'pop'),(26.90,'whoosh'),
 (27.95,'swish'),(28.95,'swish'),(29.95,'swish'),(30.95,'swish'),(31.30,'whoosh'),(31.55,'tick'),(32.85,'tick'),(34.15,'tick'),
 (35.50,'whoosh'),(36.70,'impact'),(36.95,'ding'),(37.80,'pop'),(42.00,'whoosh'),(42.56,'pop'),(43.16,'pop'),
 (46.40,'pop'),(47.10,'swish'),(47.85,'ding')]
sfx=np.zeros(int(TOTAL*SR))
for t0,k in SFX:
    s={'whoosh':whoosh(),'pop':pop(),'tick':tick(),'ding':ding(),'impact':impact(),'swish':swish()}[k]
    mix_in(sfx,s,t0)
sfx=np.tanh(sfx*1.1)

# ---------------- MUSIC ----------------
BPM=100; beat=60/BPM
def note(m): return 440*2**((m-69)/12)
prog=[(48,[60,64,67]),(55,[59,62,67]),(57,[60,64,69]),(53,[60,65,69])]   # C G Am F
music=np.zeros(int(TOTAL*SR))
bars=int(TOTAL/(4*beat))+1
for b in range(bars):
    t0=b*4*beat; bass,ch=prog[b%4]
    prog_level = 0.55 if t0<14 else (0.8 if t0<22.5 else 1.0)  # gentle -> fuller
    # pad
    d=4*beat+0.8; t=t_(d)
    pad=sum(np.sin(2*np.pi*note(m)*t)+0.4*np.sin(2*np.pi*note(m)*2*t+0.4) for m in ch)/len(ch)
    mix_in(music,pad*env(len(t),0.9,0.9,0)*0.13*prog_level,t0)
    # bass on 1 and 3
    for bt in (0,2):
        d=1.6*beat; t=t_(d); mix_in(music,np.sin(2*np.pi*note(bass)*t)*np.exp(-t*2.6)*0.30*prog_level,t0+bt*beat)
    # pluck arpeggio (8ths)
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]
    for i in range(8):
        if t0<14 and i%2: continue            # sparser in calm opening
        m=arp[i%4]+(12 if (i==6) else 0); d=0.5; t=t_(d)
        s=(np.sin(2*np.pi*note(m)*t)+0.35*np.sin(2*np.pi*note(m)*2*t))*np.exp(-t*7)
        mix_in(music,s*0.13*prog_level,t0+i*beat/2)
    # groove from 22.6 (product reveal): soft kick on beats, hat on offbeats
    if t0>=22.0:
        for bt in range(4):
            tk=t0+bt*beat; t=t_(0.3); kick=np.sin(2*np.pi*(48+80*np.exp(-t*25))*t)*np.exp(-t*11)
            mix_in(music,kick*0.45,tk)
            th=tk+beat/2; t=t_(0.06); mix_in(music,rng.standard_normal(len(t))*np.exp(-t*70)*0.07,th)
        if t0>=22.0 and t0<56:
            for bt in (1,3):
                t=t_(0.18); cl=lp(rng.standard_normal(len(t)),2)*np.exp(-t*30)*0.16; mix_in(music,cl,t0+bt*beat)
music=reverb(music,0.22)
# ---------------- VO envelope (for ducking) ----------------
vo=np.zeros(int(TOTAL*SR))
for i,t0 in enumerate(VO_STARTS,1):
    p=os.path.join(VOD,f"s{i}.wav"); w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)/32768.; 
    a=np.interp(np.arange(int(len(a)/w.getframerate()*SR))/SR*w.getframerate(),np.arange(len(a)),a)
    mix_in(vo,a,t0)
h=int(0.02*SR); n=len(vo)//h
rms=np.sqrt(np.mean(vo[:n*h].reshape(n,h)**2,axis=1)); act=(rms>0.012).astype(float)
# smooth: attack 0.12s, release 0.45s
duck=np.zeros(n); g=0
for i,a in enumerate(act):
    tgt=a; k=0.02/0.12 if tgt>g else 0.02/0.45; g+=(tgt-g)*min(1,k); duck[i]=g
duckenv=np.repeat(1-0.62*duck,h); duckenv=np.pad(duckenv,(0,len(music)-len(duckenv)),constant_values=1)
music*=duckenv
# fades
music*=np.clip(np.minimum(np.arange(len(music))/(1.2*SR),(len(music)-np.arange(len(music)))/(2.0*SR)),0,1)
music*=0.55/ max(1e-6,np.max(np.abs(music)))*1.0
sfx*=0.55/max(1e-6,np.max(np.abs(sfx)))
def wr(name,x):
    x=np.clip(x,-1,1); pcm=(x*32767).astype('<i2'); p=os.path.join(OUT,name)
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close(); print(name,len(x)/SR)
os.makedirs(OUT,exist_ok=True); wr("music.wav",music); wr("sfx.wav",sfx)
