// Lo que dice cada uno. Las de Barbabola están grabadas (voz_pirata.js): si se cambia una letra, esa frase sale solo escrita. La gente del puerto no tiene voz.
// Detrás de @ va lo que hace Barbabola al decirla: una cara o un movimiento de vida.js.

export const DICHOS = {
  // al empezar la partida
  saluda: ['Siéntate, que hay sitio.@pillo', 'Tres vasos y una bolita. ¿Qué puede salir mal?@encoge', '¿Una partidita? Es solo por pasar el rato.@guino', 'Hoy me siento generoso.@contento', 'Pasa, pasa. Que no muerdo.@pillo', 'Justo a tiempo. Acabo de abrir.@asiente'],
  // según lo que te juegas
  poco: ['¿Solo eso? Qué prudencia.@encoge', 'Con eso no pago ni el ron.@resopla', 'Vale. Vamos calentando.@tranquilo', 'Poquito a poco, ¿eh?@pillo', 'Eso es la propina, ¿no?@rie', 'Se nota que miras por tu dinero.@pillo'],
  bastante: ['Eso ya es jugar.@pillo', 'Esto me va gustando.@contento', 'Así se empieza.@asiente', 'Ni mucho ni poco. Muy bien.@asiente', 'Dinero a la mesa.@tranquilo'],
  mucho: ['¡La mitad! Ahora sí.@contento', 'Uy, uy. Qué nervios.@sorprendido', 'Me gusta cómo juegas.@guino', 'Aquí hay confianza.@pillo', 'Con lo tuyo a medias, ¿eh?@pillo'],
  todo: ['¿Todo? ¿Seguro?@sorprendido', '¡Luego no me llores!@rie', 'Madre mía. Todo o nada.@sorprendido', 'A eso lo llamo yo valentía.@pillo', '¿Y cómo vuelves a casa?@rie'],
  tope: ['Uy, uy. Qué nervios.@sorprendido', 'Me gusta cómo juegas.@guino', 'Aquí hay confianza.@pillo', 'Eso ya es jugar.@pillo', 'Esto me va gustando.@contento', '¡Luego no me llores!@rie', 'A eso lo llamo yo valentía.@pillo'],      // lo máximo de la mesa, pero no todo lo que tienes
  // al enseñar la bola y al empezar a mezclar
  ensena: ['Aquí está la bolita.@tranquilo', 'Míralo bien, que no repito.@pillo', 'No le quites ojo.@avisa', 'La ves, ¿no?@pillo', 'Mírala. Despídete de ella.@pillo'],
  mezcla: ['¡Y venga, y dale!@pillo', 'La mano es más rápida que la vista.@pillo', 'Aquí está, aquí no está…@pillo', '¡Hala, a bailar!@contento', 'No pestañees.@guino', 'De aquí para allá, y de allá para acá.@pillo', 'Tú mira, tú mira.@pillo'],
  pregunta: ['¿Dónde está la bolita?@pillo', 'Tú dirás.@encoge', 'Sin prisa, pero elige.@pillo', '¿Cuál te gusta?@guino', 'Venga, que se enfría.@avisa', 'Una de tres. Casi nada.@pillo', 'Yo no digo nada.@encoge'],
  tarda: ['¿Sigues ahí?@desconfiado', 'Que sube la marea.@resopla', 'Si quieres te lo dibujo.@rie', 'Tic, tac, tic, tac.@pillo'],
  // cuando aciertas
  acierta: ['Suerte. Eso es suerte.@serio', 'Bah, te he dejado.@encoge', 'Vaya vista que tienes.@sorprendido', 'Vale, esa era fácil.@resopla', 'Bien visto, hay que reconocerlo.@asiente', 'Disfruta, que dura poco.@serio', 'Me habré despistado.@encoge'],
  aciertaMucho: ['¿Tú de dónde has salido?@desconfiado', 'Me estás dejando tieso.@preocupado', 'Esto ya no me hace gracia.@enfadado', 'Todo de golpe. Qué dolor.@hundido', 'A ver si va a ser que ves.@desconfiado', 'Pero ¿tú cuántos ojos tienes?@sorprendido'],
  // cuando fallas
  falla: ['¡Casi, casi!@rie', 'Otra vez será.@encoge', 'Para casa.@pillo', 'Ay, qué pena más grande.@rie', '¿Ves? No era tan fácil.@pillo', 'Frío, frío.@pillo', 'Ahí no. Ahí nunca está.@rie'],
  fallaMucho: ['¡A la saca!@rie', 'Hoy invito yo. Con lo tuyo.@rie', 'Gracias, gracias. Muy amable.@contento', 'Ya tengo para otro barco.@rie'],
  magia: ['¿Buscabas esto?@rie', '¡Magia!@contento', 'La tenía yo. Qué cosas.@encoge', 'Anda, mira dónde estaba.@pillo', '¡Anda! ¿Y esto?@sorprendido'],
  // cuando lo pillas, y cuando lo acusas sin razón
  pillado: ['¿Eh? ¿Cómo ha llegado eso ahí?@susto', '¡Chsss! Baja la voz.@susto', 'Vale, vale. Toma, y no digas nada.@preocupado', 'Se me habrá caído.@encoge', 'Eso… eso es de otro.@preocupado'],
  limpio: ['¿Trampas, yo? ¡Qué ofensa!@enfadado', 'Manos limpias. ¿Ves?@pillo', 'Me duele que pienses eso.@hundido', '¡Pero bueno! ¡Qué poca fe!@niega', 'Mucha imaginación tienes tú.@pillo'],
  // cuando te asomas donde no debes
  espia: ['¿Qué miras por ahí?@desconfiado', 'Eh, que te veo.@desconfiado', 'Por delante se ve mejor.@pillo', '¿Se te ha perdido algo?@desconfiado', 'Oye, la silla está para algo.@desconfiado'],
  // copas
  invita: ['A esta invito yo.@guino', 'Te veo con mala cara. Toma.@pillo', 'Toma algo, que hay confianza.@contento', 'Para que se te aclare la vista.@guino'],
  // comodines
  salvado: ['¡Eso no vale!@enfadado', 'Creía que no te quedaban.@resopla', 'Siempre con el comodín…@niega', 'Esa carta la he visto yo antes.@desconfiado'],
  // final
  teVas: ['¿Ya te vas? Con lo bien que lo pasábamos.@encoge', 'Vuelve cuando quieras. Y trae dinero.@pillo', 'Hala, con cuidado.@asiente'],
  teVasRico: ['¡Eh, eh! ¿Adónde vas con mi dinero?@enfadado', 'Eso, tú gana y vete.@enfadado', 'No le cuentes a nadie cómo lo has hecho.@preocupado', 'Mañana te quiero aquí. Con eso.@serio'],
  pelado: ['Gracias por venir. A casa se vuelve nadando.@rie', 'No es nada personal. Es negocio.@pillo', '¿Te presto algo? Es broma.@rie', 'Ha sido un placer. Para mí.@contento'],
  arruinado: ['No me queda ni para el loro.@hundido', '¿Y ahora qué le digo a mi madre?@hundido', 'Quédate los vasos, si quieres.@hundido'],
};

// Lo que remata el loro cuando acaba Barbabola. Sin bocadillo: solo se oye. Están grabadas en voz_loro.js, con lo que cuenta en la repetición
export const DEL_LORO = {
  todo: ['¡Todo, todo!'],
  acierta: ['¡Qué ojo, qué ojo!'], aciertaMucho: ['¡Qué ruina, qué ruina!'],
  falla: ['¡Ha picado, ha picado!'], fallaMucho: ['¡A la saca, a la saca!'], magia: ['¡Ha picado, ha picado!'],
  pillado: ['¡Ladrón, ladrón!'],
  teVas: ['¡Adiós, adiós!'], teVasRico: ['¡Qué ruina, qué ruina!'], pelado: ['¡A la saca, a la saca!'], arruinado: ['¡Qué ruina, qué ruina!'],
  suelto: ['¡Doblones, doblones!'],      // a su aire, mientras apuestas
};

// Los que se acercan a chivarte dónde está. {donde}: izquierda, derecha o centro. Cada uno habla a su manera
export const GENTE = {
  paco: { nombre: 'Paco', vaso: ['La de la {donde}. Fijo.', 'Hazme caso: la {donde}.', 'Llevo cuarenta años viniendo. Está en la {donde}.'], centro: ['La del centro. Fijo.', 'Hazme caso: la del medio.', 'Ni lo pienses. En el centro.'],
    mano: ['Lleva la bola en la mano. Lo he visto yo.', 'Ahí debajo no hay nada. Mírale las manos.'] },
  juani: { nombre: 'La Juani', vaso: ['¡Ay, cariño, la de la {donde}!', 'Corazón, está en la {donde}, que lo he visto.', 'A la {donde}, mi vida, a la {donde}.'], centro: ['¡Ay, cariño, la del centro!', 'Corazón, está en medio, que lo he visto.'],
    mano: ['¡Que la tiene en la mano, mi vida!', 'Cariño, te está engañando. La lleva él.'] },
  rizos: { nombre: 'El Rizos', vaso: ['Buah, la de la {donde}, te lo juro.', 'La {donde}, la {donde}. Confía.', 'Está en la {donde}. Pero fijo, fijo.'], centro: ['Buah, la del medio, te lo juro.', 'En el centro. Confía.'],
    mano: ['¡Se la ha guardado! ¡Que la tiene él!', 'Te la ha colado. La lleva en la mano.'] },
  anselmo: { nombre: 'Don Anselmo', vaso: ['Con permiso: la de la {donde}.', 'Si me lo pregunta, la de la {donde}.', 'No hay duda. A la {donde}.'], centro: ['Con permiso: la del centro.', 'No hay duda. La del medio.'],
    mano: ['Ese hombre tiene la bola en la mano.', 'Observe sus dedos. La lleva él.'] },
};
