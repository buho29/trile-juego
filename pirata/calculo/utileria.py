# Un vaso y un trozo de mesa para las vistas previas de los agarres
import numpy as np
from cine import S
R=[(0,.0385),(.005,.0385),(.018,.0355),(.049,.0327),(.080,.0292),(.1022,.0275)];n=40;a=np.arange(n)*2*np.pi/n
V=np.concatenate([np.c_[r*np.cos(a),r*np.sin(a),np.full(n,z)] for z,r in R]+[[[0,0,.1022]]]);F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(R)-1) for j in range(n)];k=(len(R)-1)*n;F+=[[k+j,k+(j+1)%n,len(V)-1,-1] for j in range(n)]
np.savez(S+'/r/vaso_v.npz',V=V,F=np.array(F));np.savez(S+'/r/mesa_v.npz',V=np.array([[-.4,-.4,0],[.4,-.4,0],[.4,.4,0],[-.4,.4,0]],float),F=np.array([[0,1,2,3]]))