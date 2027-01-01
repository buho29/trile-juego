import av,numpy as np
SR=44100
def lee(p,a=None,d=None):
    c=av.open(p); r=av.AudioResampler(format='fltp',layout='mono',rate=SR); o=[]
    if a: c.seek(int(max(0,a-1)*1e6))
    t0=None
    for f in c.decode(audio=0):
        if t0 is None: t0=f.time
        if a is not None and f.time>a+d+.2: break
        for g in r.resample(f): o.append(g.to_ndarray()[0])
    x=np.concatenate(o).astype(np.float64)
    if a is not None:
        i=int((a-t0)*SR); x=x[i:i+int(d*SR)]
    return x
def f0(x):
    N=2048;v=[]
    for i in range(0,len(x)-N,1024):
        w=x[i:i+N]*np.hanning(N)
        if np.sqrt((w**2).mean())<.03*np.abs(x).max():continue
        a=np.fft.irfft(np.abs(np.fft.rfft(w,2*N))**2); L=SR//1000;H=SR//70
        k=L+a[L:H].argmax()
        if a[k]>.45*a[0]:v.append(SR/k)
    return np.percentile(v,[25,50,75]).round() if v else None
def tramos(x,hueco=.18,um=.03):
    h=441;e=np.array([np.abs(x[i:i+h]).max() for i in range(0,len(x),h)]);on=np.where(e>um*e.max())[0];s=[[on[0],on[0]]]
    for i in on[1:]:
        if i-s[-1][1]>hueco*100:s.append([i,i])
        else:s[-1][1]=i
    return [(round(a/100,2),round((b+1)/100,2)) for a,b in s]
