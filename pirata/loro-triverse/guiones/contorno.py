# El borde de cada ojo, del mapa de ojos_ajusta.py -> h/ojos.npz: centro, radio y las direcciones del borde
import numpy as np
from scipy.ndimage import label, binary_closing, binary_opening, binary_fill_holes, gaussian_filter1d, median_filter
sal={}; n=60
for L in 'LR':
    z=np.load(f'ojo_{L}.npz'); R,r,a,u,der,arr,c=z['R'],float(z['r']),z['a'],z['u'],z['der'],z['arr'],z['c']; m=binary_closing(R<r+.0020,iterations=1); m=binary_opening(m,iterations=2); la,_=label(m); G=len(a); X,Y=np.meshgrid(a,a[::-1]); m=binary_fill_holes(la==la[G//2,G//2]); cx,cy=X[m].mean(),Y[m].mean(); th=np.arange(n)*2*np.pi/n; rad=np.zeros(n); pa=a[1]-a[0]
    for i,t in enumerate(th):
        q=np.arange(0,1.8,pa/3); x=cx+q*np.cos(t); y=cy+q*np.sin(t); j=np.clip(((x-a[0])/pa).round().astype(int),0,G-1); k=np.clip(((a[-1]-y)/pa).round().astype(int),0,G-1); d=m[k,j]; rad[i]=q[np.flatnonzero(d)[-1]]
    rad=median_filter(rad,3,mode="wrap"); sua=gaussian_filter1d(rad,1.0,mode='wrap'); pico=np.abs((th-np.pi+np.pi)%(2*np.pi)-np.pi)<0; rad=np.where(np.abs(rad-sua)>.06,.65*rad+.35*sua,sua); x,y=cx+rad*np.cos(th),cy+rad*np.sin(th); t=np.hypot(x,y); D=np.cos(t)[:,None]*u+(np.sin(t)/t)[:,None]*(x[:,None]*der+y[:,None]*arr); print(L,'centro del hueco',cx.round(3),cy.round(3),'de x',x.min().round(2),x.max().round(2),'y',y.min().round(2),y.max().round(2),'celdas',m.sum())
    t=np.hypot(cx,cy); D0=np.cos(t)*u+(np.sin(t)/t)*(cx*der+cy*arr); sal|={L+'_c':c,L+'_r':r,L+'_borde':D,L+'_medio':D0,L+'_u':u,L+'_der':der,L+'_arr':arr,L+'_xy':np.c_[x,y]}
np.savez('h/ojos.npz',**sal)
