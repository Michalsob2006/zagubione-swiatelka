"""Synteza muzyki i efektów (wszystko własne; „Cicha noc” - F. X. Gruber 1818, domena publiczna)."""
import numpy as np, os, subprocess, wave, sys
from concurrent.futures import ThreadPoolExecutor
SR=44100; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/assets/audio'); TMP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'.cache/wav'); os.makedirs(OUT,exist_ok=True); os.makedirs(TMP,exist_ok=True)
R=np.random.RandomState(7)
N={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'Ab':8,'A':9,'Bb':10,'B':11}
def hz(n): 
    if isinstance(n,(int,float)): return 440*2**((n-69)/12)
    return 440*2**((N[n[:-1]]+12*(int(n[-1])+1)-69)/12)
def T(d): return np.arange(int(d*SR))/SR
def box(f,d=2.4,v=1):       # pozytywka
    t=T(d); a=np.exp(-t*3.0)*np.sin(2*np.pi*f*t)+.32*np.exp(-t*5.5)*np.sin(2*np.pi*f*2.005*t)+.20*np.exp(-t*9)*np.sin(2*np.pi*f*4.07*t)+.10*np.exp(-t*16)*np.sin(2*np.pi*f*6.8*t)
    a[:60]*=np.linspace(0,1,60); a*=np.minimum(1,(d-t)/.05); return a*v*.5
def harp(f,d=1.8,v=1):
    t=T(d); a=sum((1/k**1.5)*np.exp(-t*(2.2+k*1.3))*np.sin(2*np.pi*f*k*t) for k in range(1,7)); a[:90]*=np.linspace(0,1,90); a*=np.minimum(1,(d-t)/.05); return a*v*.42
def pad(f,d,v=1,at=.5,rl=.8):
    t=T(d+rl); a=0
    for dt in(-.0022,0,.0025): a=a+sum((.55**(k-1))*np.sin(2*np.pi*f*(1+dt)*k*t+k*dt*900) for k in range(1,5))
    e=np.minimum(1,t/at)*np.clip((d+rl-t)/rl,0,1); return a*e*v*.07*(1+.08*np.sin(2*np.pi*.35*t))
def flute(f,d,v=1):
    t=T(d+.15); vib=.0035*np.sin(2*np.pi*5*t)*np.clip(t*3-.6,0,1); ph=2*np.pi*f*np.cumsum(1+vib)/SR; a=np.sin(ph)+.22*np.sin(2*ph)+.07*np.sin(3*ph)+.02*R.randn(len(t)); e=np.minimum(1,t/.06)*np.clip((d+.15-t)/.15,0,1); return a*e*v*.22
def filt(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+np.exp(-(f-lo)/(lo*.12+1)))*1/(1+np.exp((f-hi)/(hi*.12+1))); return np.fft.irfft(X,len(x))
def sleigh(v=1):
    t=T(.28); return filt(R.randn(len(t)),6500,12500)*np.exp(-t*20)*v*.35
def verb(st,sec=2.0,wet=.28,circ=True):
    n=int(sec*SR); t=np.arange(n)/SR; out=[]
    for ch in range(2):
        r=np.random.RandomState(100+ch); ir=filt(r.randn(n),250,5200)*np.exp(-t*3.4/sec*1.6); ir/=np.sqrt((ir**2).sum()); L=len(st[ch]); M=L if circ else L+n; out.append(st[ch] if circ else np.pad(st[ch],(0,n))); 
        w=np.fft.irfft(np.fft.rfft(np.pad(st[ch],(0,M-L)),M)*np.fft.rfft(np.pad(ir,(0,M-n)) if M>=n else ir[:M],M),M); out[-1]=out[-1]*(1-wet*.4)+w*wet
    return np.array(out)
class Song:
    def __init__(s,sec): s.n=int(sec*SR); s.b=np.zeros((2,s.n))
    def add(s,a,t,pan=0):
        i=int(t*SR)%s.n; idx=(i+np.arange(len(a)))%s.n; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4); np.add.at(s.b[0],idx,a*l*1.2); np.add.at(s.b[1],idx,a*r*1.2)
def save(name,b,peak=.8,loop=False,br=112000):
    b=np.atleast_2d(b); 
    if b.shape[0]==1: b=np.vstack([b,b])
    b=np.tanh(b/np.abs(b).max()*1.15)*peak/np.tanh(1.15)
    if loop: k=int(.3*SR); b=np.concatenate([b[:,-k:],b,b[:,:k]],1)
    w=f'{TMP}/{name}.wav'; f=wave.open(w,'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((b.T*32767).astype('<i2').tobytes()); f.close()
    subprocess.run(['afconvert','-f','m4af','-d','aac','-b',str(br),w,f'{OUT}/{name}.m4a'],check=True); os.remove(w)
CH={'G':['G2','B3','D4','G4'],'Em':['E2','B3','E4','G4'],'C':['C3','G3','C4','E4'],'D':['D3','A3','D4','F#4'],'Am':['A2','A3','C4','E4'],'Bm':['B2','B3','D4','F#4'],'D7':['D3','A3','C4','F#4'],'G/B':['B2','G3','D4','G4'],
    'Cc':['C3','G3','C4','E4'],'G7':['G2','F3','B3','D4'],'F':['F2','A3','C4','F4'],'Am9':['A2','E3','B3','C4'],'Fmaj':['F2','A3','C4','E4'],'Cadd':['C3','G3','D4','E4'],'Gsus':['G2','G3','C4','D4'],'Dm':['D3','A3','D4','F4'],'Em7':['E2','G3','B3','D4']}
def town():
    bpm=88; q=60/bpm; A=[('D5',1),('B4',.5),('C5',.5),('D5',1),('G5',1), ('F#5',.5),('E5',.5),('D5',1),('B4',2), ('E5',1),('D5',.5),('C5',.5),('B4',1),('C5',1), ('A4',3),('D4',1)]
    A2=[('D5',1),('B4',.5),('C5',.5),('D5',1),('G5',1), ('B5',1),('A5',.5),('G5',.5),('E5',2), ('C5',1),('E5',.5),('D5',.5),('C5',1),('B4',.5),('A4',.5), ('B4',1),('A4',1),('G4',2)]
    B=[('E5',1.5),('F#5',.5),('G5',2), ('F#5',1),('E5',.5),('D5',.5),('A4',2), ('D5',1.5),('C5',.5),('B4',2), ('G4',1),('A4',1),('B4',2), ('C5',1),('B4',.5),('C5',.5),('E5',1),('D5',1), ('B4',1.5),('C5',.5),('D5',2), ('C5',1),('B4',1),('A4',1),('G4',1), ('A4',3),('D4',1)]
    mel=A+A2+B+A+A2; ch=['G','Em','C','D','G','Em','Am','D7','C','D','Bm','Em','Am','G/B','C','D','G','Em','C','D','G','Em','Am','D7']; ch[7]='G'; ch[23]='G'
    ch=['G','Em','C','D','G','Em','Am','G','C','D','Bm','Em','Am','G/B','Am','D7','G','Em','C','D','G','Em','Am','G']; bars=24; S=Song(bars*4*q); t=0
    for n,d in mel: S.add(box(hz(n)*1,2.6,.95),t*q,.15); S.add(box(hz(n)*2,1.4,.14),t*q+.012,-.3); t+=d
    for i,c in enumerate(ch):
        c=CH[c]; b0=i*4*q
        for k,(j,o) in enumerate([(0,0),(1,0),(2,0),(3,0),(2,0),(1,0),(2,0),(3,0)]): S.add(harp(hz(c[j]),1.6,(.62 if k==0 else .34)),b0+k*q/2+(.03 if k%2 else 0),-.25)
        for n in c[1:]: S.add(pad(hz(n),4*q*.98,.62),b0,.0)
        S.add(pad(hz(c[0]),4*q*.98,.8),b0)
        if i>=8: 
            for k in(1,3): S.add(sleigh(.24),b0+k*q,.4); S.add(sleigh(.12),b0+(k+.5)*q,.4)
        if 8<=i<16: S.add(flute(hz(c[2]),q*1.9,.22),b0+q*2,-.5)
    save('muzyka-miasteczko',verb(S.b),.72,True)
def forest():
    bpm=60; q=60/bpm; ch=['Am9','Fmaj','Cadd','Gsus','Am9','Fmaj','Dm','Em7']*2; S=Song(len(ch)*4*q)
    m=[('E5',2),('B4',1),('C5',1),('A4',3),(0,1),('G4',1),('D5',2),('E5',1),('D5',3),(0,1),('E5',1.5),('G5',.5),('B5',2),('A5',3),(0,1),('F5',1),('E5',1),('D5',2),('B4',3),(0,1)]; t=0
    for rep in(0,1):
        for n,d in m:
            if n: (S.add(box(hz(n),3.4,.6),t*q,.2),S.add(box(hz(n),2.4,.18),t*q+q*.75,-.6)) if not rep else S.add(flute(hz(n)*.5*2,d*q*.95,.42),t*q,.1)
            t+=d
    for i,c in enumerate(ch):
        c=CH[c]
        for n in c: S.add(pad(hz(n),4*q,.95,1.4,1.4),i*4*q)
        for k,j in enumerate([1,2,3,2]): S.add(harp(hz(c[j])*2,2.4,.16),i*4*q+k*q+.5*q,(-1)**k*.6)
    save('muzyka-las',verb(S.b,3.2,.42),.62,True)
def silent(name,bpm,full):
    q=60/bpm; m=[('G4',1.5),('A4',.5),('G4',1),('E4',3)]*2+[('D5',2),('D5',1),('B4',3),('C5',2),('C5',1),('G4',3),('A4',2),('A4',1),('C5',1.5),('B4',.5),('A4',1),('G4',1.5),('A4',.5),('G4',1),('E4',3),('A4',2),('A4',1),('C5',1.5),('B4',.5),('A4',1),('G4',1.5),('A4',.5),('G4',1),('E4',3),('D5',2),('D5',1),('F5',1.5),('D5',.5),('B4',1),('C5',3),('E5',3),('C5',1.5),('G4',.5),('E4',1),('G4',1.5),('F4',.5),('D4',1),('C4',6)]
    ch=['Cc']*4+['G7']*2+['Cc']*2+['F','F','Cc','Cc']*2+['G7','G7','Cc','Cc','Cc','G7','Cc','Cc']; V=2 if full else 1; S=Song(24*3*q*V); 
    for v in range(V):
        t=v*72
        for n,d in m:
            S.add(box(hz(n)*2,3.0,.75),t*q,.1); 
            if v: S.add(flute(hz(n),d*q*.96,.75),t*q,-.15); S.add(pad(hz(n),d*q*.95,.9,.15,.4),t*q)
            t+=d
        for i,c in enumerate(ch):
            c=CH[c]; b=(v*72+i*3)*q
            for k,j in enumerate([0,1,2,3,2,1]): S.add(harp(hz(c[j]),1.9,.5 if k==0 else .28),b+k*q/2,-.3)
            for n in c: S.add(pad(hz(n),3*q,.5+.55*v),b)
            if v: S.add(box(hz(c[3])*4,1.6,.14),b,.5); S.add(sleigh(.16),b+q*2,.4)
    save(name,verb(S.b,2.8,.36),.74,True)
def fx():
    J=[]; s=lambda n,a,p=.6,w=.18: J.append((n,verb(np.vstack([a,a]),.9,w,False),p))
    for i in range(3):
        t=T(.17); a=filt(R.randn(len(t)),700+i*150,3600)*np.exp(-((t-.03)/.028)**2)+.8*filt(R.randn(len(t)),1100,5200)*np.exp(-((t-.09)/.035)**2); g=(R.rand(len(t))>.975)*R.randn(len(t))*np.exp(-t*16)*2; s(f'krok-snieg-{i+1}',a+filt(g,900,6000),.30,.03)
        t=T(.10); s(f'krok-drewno-{i+1}',np.sin(2*np.pi*(150+i*14)*t)*np.exp(-t*55)+.35*filt(R.randn(len(t)),300,1800)*np.exp(-t*80),.32,.05)
    def seq(ns,dt,v=1,d=1.6,f=box): 
        a=np.zeros(int((len(ns)*dt+d)*SR)); 
        for i,n in enumerate(ns): x=f(hz(n),d,v); k=int(i*dt*SR); a[k:k+len(x)]+=x
        return a
    s('prezent',seq(['G5','B5','D6','G6'],.075),.6); s('przedmiot',seq(['E5','A5','C#6','E6','A6'],.085),.6); s('ozdoba',seq(['G5','D6','B5','G6','B6','D7'],.12,d=2.2),.62,.35); s('zadanie',seq(['D5','G5','B5','D6'],.11)+0,.55)
    s('dalej',seq(['A5'],.1,d=.25),.25,.05); s('wybor',seq(['E5','B5'],.06,d=.4),.32,.08); s('ruch',seq(['E6'],.1,d=.12),.16,.03)
    for i,n in enumerate(['C5','D5','E5','G5']): t=T(.055); s(f'glos-{i+1}',np.sin(2*np.pi*hz(n)*t+.9*np.sin(2*np.pi*hz(n)*2*t))*np.sin(np.pi*t/.055)**1.2,.22,.02)
    t=T(.5); s('zapal',filt(R.randn(len(t)),200,2600)*np.sin(np.pi*np.clip(t/.5,0,1))**2*.6+np.pad(seq(['D5','A5'],.1,d=.3,v=.8),(0,0))[:len(t)]*1.2,.5,.3)
    for i,n in enumerate(['G4','D5','A5']):
        f=hz(n)*2; t=T(3.2); s(f'dzwon-{["duzy","sredni","maly"][i]}',sum(a*np.exp(-t*k)*np.sin(2*np.pi*f*r*t) for r,a,k in((.5,.4,1.1),(1,1,1.4),(1.19,.35,2),(1.5,.25,2.4),(2,.5,2.8),(2.66,.2,4),(3.76,.14,6)))*np.minimum(1,t/.002),.55,.35)
    s('pomylka',seq(['E4','Eb4'],.16,d=.6,f=harp),.35); t=T(.35); s('drzwi',filt(R.randn(len(t)),120,900)*np.exp(-t*14)+np.sin(2*np.pi*95*t)*np.exp(-t*22),.45,.12)
    t=T(.45); s('slizg',filt(R.randn(len(t)),2600,7500)*np.sin(np.pi*t/.45)**1.5,.13,.05)
    s('magia',sum(np.pad(box(hz(84+[0,4,7,11,12,16,19,23][i%8]),1.5,.4+.3*R.rand()),(int(i*.07*SR),int((16-i)*.07*SR))) for i in range(16)),.5,.45)
    s('fala-swiatel',sum(np.pad(box(hz(60+[0,4,7,12,16,19,24,28,31,36][i//2%10]+(12 if i%2 else 0)),2.2,.5),(int(i*.11*SR),int((22-i)*.11*SR))) for i in range(22)),.62,.45)
    s('kot',(lambda t:np.sin(2*np.pi*np.cumsum(560+260*np.sin(np.pi*t/.5)-120*t/.5)/SR)*np.sin(np.pi*t/.5)**.7*(1+.5*np.sin(2*np.pi*np.cumsum(1120+520*np.sin(np.pi*t/.5)-240*t/.5)/SR)))(T(.5)),.25,.12)
    s('sowa',(lambda t:np.sin(2*np.pi*392*t)*(np.exp(-((t-.12)/.06)**2)+np.exp(-((t-.5)/.14)**2)))(T(.8)),.35,.35)
    n=int(8*SR); w=np.random.RandomState(3).randn(n); X=np.fft.rfft(w); f=np.fft.rfftfreq(n,1/SR); tt=np.arange(n)/SR; w1=np.fft.irfft(X*np.exp(-((f-380)/190)**2),n); w2=np.fft.irfft(X*np.exp(-((f-820)/160)**2),n); w1/=w1.std(); w2/=w2.std(); wind=w1*(.6+.4*np.sin(2*np.pi*tt/8))+.35*w2*(.5+.5*np.sin(2*np.pi*tt/4+1)); J.append(('wiatr',np.vstack([wind,np.roll(wind,9000)]),.4,True))
    n=int(6*SR); a=np.fft.irfft(np.fft.rfft(R.randn(n))*np.exp(-((np.fft.rfftfreq(n,1/SR)-170)/140)**2),n); a/=a.std()*3.5; 
    for i in range(70): k=R.randint(n-900); a[k:k+800]+=filt(R.randn(800),1200,6000)*np.exp(-np.arange(800)/(60+R.rand()*160))*R.uniform(.3,1.6)
    J.append(('ogien',np.vstack([a,np.roll(a,300)]),.5,True))
    return J
if __name__=='__main__':
    jobs=[town,forest,lambda:silent('muzyka-tytul',84,False),lambda:silent('muzyka-final',80,True)]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda f:f(),jobs)); list(ex.map(lambda j:save(j[0],j[1],j[2],len(j)>3,96000),fx()))
    print({f:os.path.getsize(f'{OUT}/{f}')//1024 for f in sorted(os.listdir(OUT))})
