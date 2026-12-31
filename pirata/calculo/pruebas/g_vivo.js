await ev(`document.body.classList.add('sinui')`);
V.cara1=[[-.12,.06,-.80],[-.02,.04,-.05],20];V.cara2=[[.30,.12,-.75],[-.02,.04,-.05],20];V.cara3=[[-.55,.12,-.60],[-.02,.04,-.05],20];
for(const v of['cara1','cara2','cara3'])await cam(v,'reposo');
await ev(`vista.vida.hacer('rie');0`);await av(.5);await cam('jugador','rie');await cam('cara1','rie');await cam('cara2','rie');await av(1.8);
await ev(`vista.vida.hacer('guino');0`);await av(.3);await cam('jugador','guiño');await cam('cara1','guiño');await av(1);
for(const m of['contento','enfadado','sorprendido','hundido','pillo','preocupado']){await ev(`vista.vida.poner('${m}',3);0`);await av(1.2);await cam('cara1',m)}
