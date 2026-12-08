import json, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
SR = 44100
lines = json.load(open("lines.json")); text = dict(lines)
vo = {}
for k,_ in lines:
    a,_ = sf.read(f"vo_{k}.wav"); a = resample_poly(a,441,160); a = a/np.max(np.abs(a))*0.92
    # trim leading/trailing silence
    idx = np.where(np.abs(a)>0.02)[0]; a = a[max(0,idx[0]-400):idx[-1]+2000]
    vo[k]=a
LEAD = {"intro":1.3}; TAIL = {"intro":0.6,"pakaian":1.5,"aksesori":1.5,"tudung":0.9,"rambut":1.5,"siap":1.1}
scenes=[]; t=0.0
for k,_ in lines:
    lead=LEAD.get(k,0.45); d=len(vo[k])/SR
    s={"id":k,"start":t,"vo_start":t+lead,"vo_dur":d,"text":text[k]}
    s["dur"]=lead+d+TAIL.get(k,0.55); t+=s["dur"]; scenes.append(s)
OUTRO=3.6
scenes.append({"id":"outro","start":t,"dur":OUTRO,"vo_start":None,"vo_dur":0,"text":""}); TOTAL=t+OUTRO
def kw(s, word, occ=0):
    txt=s["text"]; i=-1
    for _ in range(occ+1): i=txt.lower().find(word.lower(), i+1)
    assert i>=0,(s["id"],word)
    return round(s["vo_start"]+s["vo_dur"]*(i/len(txt))*0.97,3)
S={s["id"]:s for s in scenes}
for s in scenes:
    s["ev"]={}; s["chunks"]=[]
    if s["vo_start"] is None: continue
    # subtitle chunks
    parts=[p.strip() for p in re.split(r'(?<=[,.!?])\s+', s["text"]) if p.strip()]
    merged=[]
    for p in parts:
        if merged and (len(merged[-1])<28 or len(p)<14) and len(merged[-1])+len(p)<70: merged[-1]+=" "+p
        else: merged.append(p)
    pos=0; L=len(s["text"])
    for p in merged:
        a=s["text"].find(p,pos); b=a+len(p); pos=b
        s["chunks"].append([s["vo_start"]+s["vo_dur"]*a/L, s["vo_start"]+s["vo_dur"]*b/L+0.25, p])
    s["vo_end"]=s["vo_start"]+s["vo_dur"]
E=lambda k:S[k]["ev"]
E("datang").update(name=kw(S["datang"],"Amir"), bubble=kw(S["datang"],"untuk"))
E("asas").update(c1=kw(S["asas"],"berwarna"), c2=kw(S["asas"],"kosong"), c3=kw(S["asas"],"Muka penuh"), guide=kw(S["asas"],"dagu"), c4=kw(S["asas"],"tegak"))
E("pakaian").update(card1=kw(S["pakaian"],"sopan"), x1=kw(S["pakaian"],"rantai"), x2=kw(S["pakaian"],"dahi"), fix=S["pakaian"]["vo_end"]+0.15)
E("aksesori").update(x1=kw(S["aksesori"],"bercorak"), x2=kw(S["aksesori"],"subang"), fix=S["aksesori"]["vo_end"]+0.15)
E("tudung").update(ok1=kw(S["tudung"],"dibenarkan"), x1=kw(S["tudung"],"Songkok"), fix=kw(S["tudung"],"tidak bercorak"))
E("rambut").update(x1=kw(S["rambut"],"semula jadi"), x2=kw(S["rambut"],"mohawk"), fix=S["rambut"]["vo_end"]+0.15)
E("siap").update(flash=S["siap"]["vo_start"]-0.05, r1=kw(S["siap"],"wajah"), r2=kw(S["siap"],"pakaian"), r3=kw(S["siap"],"elakkan"), r4=kw(S["siap"],"imej"))
json.dump({"total":TOTAL,"scenes":scenes},open("timeline.json","w"),indent=1)
print("TOTAL",round(TOTAL,2)); [print(s["id"],round(s["start"],2),round(s["dur"],2),s["ev"]) for s in scenes]

# ---------------- synthesis ----------------
N=int((TOTAL+0.5)*SR); tt=lambda d: np.arange(int(d*SR))/SR
def add(buf,sig,t0,g=1.0):
    i=int(t0*SR); 
    if i>=len(buf): return
    sig=sig[:len(buf)-i]; buf[i:i+len(sig)]+=sig*g
rng=np.random.default_rng(3)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,btype='low',fs=SR,output='sos'),x)
nf=lambda m: 440*2**((m-69)/12)
def marimba(f,d=0.6):
    x=tt(d); return (np.sin(2*np.pi*f*x)*np.exp(-x*7)+0.35*np.sin(2*np.pi*3.9*f*x)*np.exp(-x*30))*np.minimum(1,x*400)
def bell(f,d=1.5):
    x=tt(d); return (np.sin(2*np.pi*f*x)+0.5*np.sin(2*np.pi*2.76*f*x)*np.exp(-x*3)+0.25*np.sin(2*np.pi*5.4*f*x)*np.exp(-x*6))*np.exp(-x*3.2)*np.minimum(1,x*600)
def bass(f,d=0.5):
    x=tt(d); return (np.sin(2*np.pi*f*x)+0.25*np.sin(4*np.pi*f*x))*np.exp(-x*3)*np.minimum(1,x*300)
def kick():
    x=tt(0.35); ph=2*np.pi*np.cumsum(45+90*np.exp(-x*28))/SR; return np.sin(ph)*np.exp(-x*9)
def clap():
    x=tt(0.25); return bp(rng.standard_normal(len(x)),900,3500)*np.exp(-x*18)
def hat():
    x=tt(0.08); return hp(rng.standard_normal(len(x)),7000)*np.exp(-x*60)
music=np.zeros(N)
BPM=112; beat=60/BPM; bar=4*beat
chords=[[60,64,67],[55,59,62],[57,60,64],[53,57,60]]  # C G Am F
roots=[36,43,45,41]
arp=[0,1,2,1,0,2,1,2]
melody=[[76,None,79,None,81,79,76,None],[74,None,None,76,74,None,71,None],[72,None,76,None,79,None,76,74],[72,None,None,None,69,None,72,None]]
END=TOTAL-0.2
nbars=int(END/bar)+1
for b in range(nbars):
    t0=b*bar; ci=b%4; ch=chords[ci]
    for i in range(8):
        t=t0+i*beat/2
        if t>END-1.0: break
        n=ch[arp[i]]+12; add(music,marimba(nf(n)),t,0.16)
        if i%2==1: add(music,hat(),t,0.10)
        else: add(music,hat(),t,0.05)
        m=melody[ci][i]
        if m and b>=2 and b%8 in (2,3,6,7): add(music,bell(nf(m),0.9),t,0.07)
    for i,bt in enumerate([0,1.5,2,3.5]):
        t=t0+bt*beat
        if t<END-1.0: add(music,bass(nf(roots[ci])),t,0.32 if bt in (0,2) else 0.2)
    for bt in (0,2):
        t=t0+bt*beat
        if t<END-1.0 and b>=1: add(music,kick(),t,0.42)
    for bt in (1,3):
        t=t0+bt*beat
        if t<END-1.0 and b>=1: add(music,clap(),t,0.16)
# ending chord
for n in (48,60,64,67,72): add(music,bell(nf(n),3.0),END-1.0,0.12)
# ducking envelope
env=np.ones(N)*1.0
for s in scenes:
    if s["vo_start"] is None: continue
    a=int((s["vo_start"]-0.15)*SR); b=int((s["vo_end"]+0.1)*SR); env[a:b]=0.38
k=int(0.25*SR); env=np.convolve(env,np.ones(k)/k,mode='same')
fade=np.ones(N); fi=int(0.6*SR); fade[:fi]=np.linspace(0,1,fi)
music*=env*fade
# ---------------- SFX ----------------
sfx=np.zeros(N)
def whoosh(d=0.55):
    x=tt(d); n=rng.standard_normal(len(x)); 
    out=np.zeros(len(x)); seg=1024
    for i in range(0,len(x),seg):
        c=300+5000*np.sin(np.pi*min(1,i/len(x)))**2; out[i:i+seg]=bp(n[i:i+seg+2048],max(100,c*0.6),c*1.4)[:len(out[i:i+seg])]
    return lp(out,6000)*np.sin(np.pi*x/d)**2
def pop():
    x=tt(0.12); ph=2*np.pi*np.cumsum(500+900*np.exp(-x*40))/SR; return np.sin(ph)*np.exp(-x*30)
def ding(): return bell(nf(88),0.8)*0.7+bell(nf(95),0.8)*0.5
def correct():
    o=np.zeros(int(0.9*SR)); a=bell(nf(84),0.7); b=bell(nf(91),0.8); o[:len(a)]+=a; i=int(0.1*SR); o[i:i+len(b)]+=b; return o*0.8
def buzz():
    x=tt(0.42); s=np.sign(np.sin(2*np.pi*140*x))+np.sign(np.sin(2*np.pi*147*x)); s=lp(s,1800)
    e=np.minimum(1,x*200)*np.where(x<0.36,1,np.maximum(0,1-(x-0.36)/0.06)); return s*e*0.35
def sparkle():
    o=np.zeros(int(1.0*SR))
    for j,n in enumerate([84,88,91,96,100,103]):
        b=bell(nf(n),0.6); i=int(j*0.055*SR); o[i:i+len(b)]+=b*0.45
    return o
def shutter():
    o=np.zeros(int(0.35*SR)); c=hp(rng.standard_normal(int(0.03*SR)),2000)*np.exp(-np.arange(int(0.03*SR))/SR*120)
    o[:len(c)]+=c; i=int(0.09*SR); o[i:i+len(c)]+=c*0.8
    m=tt(0.2); o[:len(m)]+=np.sin(2*np.pi*90*m)*np.exp(-m*40)*0.4; return o
def stepsnd():
    x=tt(0.09); return lp(rng.standard_normal(len(x)),900)*np.exp(-x*55)
for s in scenes[1:]:
    add(sfx,whoosh(),s["start"]-0.3,0.45)
add(sfx,whoosh(0.8),0.15,0.35); add(sfx,sparkle(),0.35,0.5); add(sfx,pop(),0.75,0.5)
D=S["datang"]; 
for j in range(8): add(sfx,stepsnd(),D["start"]+0.15+j*0.33,0.35)
add(sfx,pop(),E("datang")["name"],0.5); add(sfx,pop(),E("datang")["bubble"],0.45)
for kx in ("c1","c2","c3","c4"): add(sfx,ding(),E("asas")[kx],0.28)
for sc in ("pakaian","aksesori","rambut"):
    ev=E(sc)
    for kx in ("x1","x2"): add(sfx,buzz(),ev[kx],0.5)
    add(sfx,sparkle(),ev["fix"]-0.1,0.5); add(sfx,correct(),ev["fix"]+0.35,0.5)
add(sfx,pop(),E("pakaian")["card1"],0.45)
add(sfx,correct(),E("tudung")["ok1"],0.45); add(sfx,buzz(),E("tudung")["x1"],0.5); add(sfx,sparkle(),E("tudung")["fix"]-0.1,0.45); add(sfx,correct(),E("tudung")["fix"]+0.3,0.45)
add(sfx,shutter(),E("siap")["flash"],0.9)
for kx in ("r1","r2","r3","r4"): add(sfx,pop(),E("siap")[kx],0.45); add(sfx,ding(),E("siap")[kx]+0.05,0.2)
O=S["outro"]; add(sfx,sparkle(),O["start"]+0.2,0.45)
# ---------------- VO ----------------
voice=np.zeros(N)
for s in scenes:
    if s["vo_start"] is not None: add(voice,vo[s["id"]],s["vo_start"],1.0)
mix=voice*0.95+music*0.55+sfx*0.6
mix=np.tanh(mix*1.1)/np.tanh(1.1); mix=mix/np.max(np.abs(mix))*0.89
st=np.stack([mix,mix],1)
# slight stereo width for music
st[:,0]+=np.roll(music*0.04,200); st[:,1]-=np.roll(music*0.04,200)
sf.write("audio.wav",st.astype(np.float32),SR); print("audio ok",len(mix)/SR)
