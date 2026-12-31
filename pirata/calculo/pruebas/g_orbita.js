await ev(`document.body.classList.add('sinui')`);
const orb=(g,a,d,m=[0,-.10,-.15])=>[[m[0]+d*Math.cos(a)*Math.sin(g),m[1]+d*Math.sin(a),m[2]-d*Math.cos(a)*Math.cos(g)],m,38];
Object.assign(V,{izq45:orb(.7,.25,1.0),der45:orb(-.7,.25,1.0),lado90:orb(1.5,.2,1.1),lado270:orb(-1.5,.2,1.1),arriba1:orb(.3,1.2,1.1),detras1:orb(2.5,.35,1.2),detras2:orb(-2.5,.35,1.2),bajo:orb(.35,-.12,.95),cerca1:orb(0,.15,.75,[0,.02,-.1]),cerca2:orb(.5,.05,.7,[0,.02,-.1]),cerca3:orb(-.6,.1,.7,[0,.02,-.1]),mesa1:orb(.15,.5,.6,[0,-.28,-.42])});
for(const v of['izq45','der45','lado90','lado270','arriba1','detras1','detras2','bajo','cerca1','cerca2','cerca3','mesa1'])await cam(v,'reposo');
