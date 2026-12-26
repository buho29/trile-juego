
import sys;sys.argv=['x','lib']
exec(open('seq5.py').read())
FR=list(range(10,40))+list(range(76,120))+list(range(340,NN))
W1.update(dict(r2c=[(.4,(.03,-.06,.14)),(.8,'a',(.07,-.05,.115))],r2l=[(.35,(0,-.05,.15)),(.78,'a',(.06,-.03,.125))],l2c=[(.24,'b',(.06,-.03,.12)),(.52,(.05,-.05,.14)),(.8,'a',(.07,-.05,.09))]))
Hd,q,bR,bL=todo5();informe5(q,bR,bL)
for nm,b in(('R',bR),('L',bL)):print(nm,[(n,b[n].round().tolist()) for n in range(0,NN,14)])
json.dump(dict(N=N,q=q),open('t5.json','w'))
for s in 'RL':
    p=J[s][:,2]*100;ac=np.linalg.norm(np.diff(p,2,axis=0),axis=1);k=np.argsort(-ac)[:12];print('ACEL',s,sorted([(int(x)+1,round(float(ac[x]),1)) for x in k]))
    qq=np.array(q[SIDE[s][0]+'Hand']);an=2*np.degrees(np.arccos(np.clip(np.abs((qq[1:]*qq[:-1]).sum(1)),0,1)));k=np.argsort(-an)[:6];print('GIRO mano/f',s,sorted([(int(x),round(float(an[x]))) for x in k]))
    qq=np.array(q[SIDE[s][0]+'ForeArm']);an=2*np.degrees(np.arccos(np.clip(np.abs((qq[1:]*qq[:-1]).sum(1)),0,1)));print('GIRO antebrazo/f',s,round(float(an.max())),int(an.argmax()))
ev=[(1,"Reposo"),(G1+1,"Ensena la bola"),(S1+1,"Enlace"),(SH+54,"Cambio A-B"),(SH+139,"Cambio A-C"),(SH+229,"Cambio B-C"),(SA+1,"Pausa"),(G2+1,"Izquierda: vacio"),(G3+1,"Centro: la bola")]
json.dump(dict(N=N,q=q,cups=C.tolist(),cq=CQ.tolist(),bola=BOLA.tolist(),ev=ev),open('/tmp/completo_anim.json','w'));print(ev,NN)
