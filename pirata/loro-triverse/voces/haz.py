import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from scipy.signal import butter,sosfilt,resample
import base64,glob
def estira(x,s):            # WSOLA: s>1, más largo
    N=1764;H=N//2;B=440;w=np.hanning(N);n=int(len(x)*s);o=np.zeros(n+2*N);g=np.zeros_like(o);x=np.pad(x,(0,2*N+B));p=0
    for i in range(0,n,H):
        q=int(i/s)
        if i:
            r=x[p+H:p+H+N];a=max(0,q-B);z=x[a:a+2*B+N]
            if len(r)<N or len(z)<N:break
            c=np.correlate(z,r,'valid');e=np.sqrt(np.convolve(z**2,np.ones(N),'valid')+1e-9);q=a+(c/e).argmax()
        o[i:i+N]+=x[q:q+N]*w;g[i:i+N]+=w;p=q
    return (o/np.maximum(g,1e-3))[:n]
def nivel(x,db=-17):
    h=2205;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x),h)]);r=np.sqrt((e[e>.15*e.max()]**2).mean())
    x=x*10**(db/20)/r;L=.89;a=np.abs(x);return np.where(a>.6,np.sign(x)*(.6+(L-.6)*np.tanh((a-.6)/(L-.6))),x)
def bordes(x,t=.012):
    n=int(t*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);return x
def loro(x,tono,rapido,aspero):
    y=resample(x,int(len(x)/tono));y=estira(y,tono/rapido)
    y=sosfilt(butter(3,420,'hp',fs=SR,output='sos'),y);y=sosfilt(butter(2,7500,'lp',fs=SR,output='sos'),y)
    y=y+.9*sosfilt(butter(2,[1900,3800],'bp',fs=SR,output='sos'),y);y/=np.abs(y).max()
    t=np.arange(len(y))/SR;f=72+9*np.sin(2*np.pi*3.1*t);y*=1-aspero*(.5+.5*np.sin(2*np.pi*np.cumsum(f)/SR))
    return np.tanh(2.2*y)
def graba(n,x):
    x=np.pad(x,(int(.05*SR),int(.12*SR)));c=av.open(f'out/{n}.mp3','w');s=c.add_stream('libmp3lame',rate=SR);s.layout='mono';s.bit_rate=128000;s.format='s16p'
    f=av.AudioFrame.from_ndarray((np.clip(x,-1,1)*32767).astype(np.int16)[None],format='s16p',layout='mono');f.rate=SR
    fi=av.AudioFifo();fi.write(f)
    while (q:=fi.read(1152,partial=True)) is not None:
        for k in s.encode(q):c.mux(k)
    for k in s.encode(None):c.mux(k)
    c.close()
CO={1:(0,2.15,4.55,6.02,7.7),2:(0,2.2,4.75,6.35,8.49),3:(0,2.05,4.6,6.15,8.37),4:(0,3.0,5.75,7.1,9.43)}
AJ={1:(1.3,1.12,.35),2:(1.12,1.15,.25),3:(1.6,1.12,.4),4:(1.45,1.25,.35)}
s=lambda t:np.zeros(int(t*SR))
def limpia(x):
    a=tramos(x,um=.04);return bordes(x[max(0,int(a[0][0]*SR)-400):int(a[-1][1]*SR)+1500])
PI='juego/ejemplo_web/sonidos/pirata.mp3'
pir=[nivel(lee(PI,a,d)) for a,d in((116.34,.9),(108.72,2.41),(44.19,1.43))]
rac=.8*nivel(limpia(lee('in/g4.wav')))
for v in CO:
    x=lee(f'in/v{v}.wav');fr=[limpia(x[int(a*SR):int(b*SR)]) for a,b in zip(CO[v],CO[v][1:])]
    lo=[bordes(nivel(loro(f,*AJ[v]))) for f in fr]
    graba(f'v{v}_sin',np.concatenate([np.r_[nivel(f),s(.4)] for f in fr]))
    graba(f'v{v}_loro',np.concatenate([np.r_[f,s(.4)] for f in lo]))
    graba(f'v{v}_duo',np.concatenate([pir[0],s(.15),rac,s(.05),lo[0],s(.9),pir[1],s(.15),lo[1],s(.9),pir[2],s(.15),lo[2],rac]))
    print(v,'f0 loro',f0(np.concatenate(lo)),[round(len(f)/SR,2) for f in lo])
for p in glob.glob('in/[gab]*'):graba(os.path.basename(p).split('.')[0],bordes(nivel(lee(p)),.004))
