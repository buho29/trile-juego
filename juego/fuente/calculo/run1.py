exec(open('clips.py').read());t=time.time()
Hd,q,bR,bL=anima();Z,dif=fijar(q);print('NN',NN,INI,'pose final dif grados',round(dif,2),'t',round(time.time()-t));medir_clips(Z)
print('reach',round(max(reach),3),'vel',[(round(float(vel(s).max()),1),int(vel(s).argmax())) for s in 'RL'],'codo z',[round(float((J[s][:,1,2]-ZT).max()),3) for s in 'RL'],'flex/desv',np.abs(bR).max(0).round(),np.abs(bL).max(0).round())
import pickle;pickle.dump(dict(Z=Z,C=C,CQ=CQ,INI=INI,H0=H0),open('r1.pkl','wb'))

print(sorted([(round(v,1),k) for k,v in DI.items()],reverse=True)[:10])