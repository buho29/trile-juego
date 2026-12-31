# Puntos de la cara elegidos a ojo sobre las fotos con cuadrícula (rg_*): los pasa a las medidas de cara_ajuste.py
import json
from cine import S
W=.36;cz=.02
def z(p,c,o):return [round(500-(c[0]-(p[0]-500)/1000*o)/W*1000,1),round(500-(c[1]-(p[1]-500)/1000*o-cz)/W*1000,1)]
ojo=lambda P:[z(p,(.06,.075),.09) for p in P];boca=lambda p:z(p,(0,-.045),.2);lado=lambda p,x:[round(500+(-.06+(p[0]-500)/1000*.5)/W*1000,1),round(500-(.02-(p[1]-500)/1000*.5-cz)/W*1000,1),x]
json.dump(dict(escala=.59,ojos_en=[-.0225,.115,.080],ancho=W,cx=0,cz=cz,cy=0,eje_x=0.,ojo_radio=.0288,iris=.0077,cuello=[-.0225,.055,-.120],cuello_radio=[.068,.068],hunde=.008,peso_ref=8,
 ojo_arriba=ojo([[812,590],[808,510],[760,450],[650,393],[520,369],[390,397],[280,490],[225,605]]),ojo_abajo=ojo([[812,590],[770,635],[690,645],[560,660],[430,658],[330,645],[225,605]]),
 de_frente=dict(nariz_punta=[500,490],nariz_ala=[382,492],nariz_lado=[440,410],nariz_bajo=[500,556],puente=[500,355],comisura=[312,622],labio_med=boca([497,480]),labio_aba=boca([497,560]),frente=[500,165],ceja_in=[440,228],ceja_med=[330,212],ceja_out=[225,262],mofl=[165,640],pomulo=[150,480],mejilla=[240,480],bajo_ojo=[320,425]),
 de_lado=dict(oreja_arr=lado([610,430],.158),oreja_aba=lado([600,598],.154),oreja_fuera=lado([556,500],.1764))),open(S+'/r/refs_wsonrisa.json','w'),indent=0)
