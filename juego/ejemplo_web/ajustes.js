// Los números que se pueden tocar. El panel de pruebas (tecla D) los cambia en marcha y copia este archivo entero con los nuevos.
export const DEV = true;     // panel de pruebas; ponlo en false antes de publicar el juego

export const AJUSTES = {
  velocidad: 7,              // velocidad de la mezcla en el nivel 1
  porNivel: 1,               // lo que sube en cada nivel
  maxima: 17,                // tope de velocidad para todos los niveles
  cambios: 4,                // cambios de vasos en el nivel 1
  cambiosPorNivel: 0.5,      // los que se suman en cada nivel (0.5: uno cada dos niveles)
  conBola: 0.7,              // más de esta parte de los cambios mueven la bola
  trampa: 0.35,              // probabilidad de robar la bola en cada ronda (en la primera, nunca)
  maximaRobo: 10,            // tope de velocidad del gesto de robar; el de fingir lleva el mismo, para que el ritmo no lo delate
  farol: 0.65,               // probabilidad de doblar los dedos sin tener nada, cada mano por su cuenta
  copaRacha: 2,              // rondas ganadas seguidas para que Remy empiece a invitarte a copas
  copa: 0,                   // probabilidad de que te invite en cada ronda, mientras sigas ganando (0: nunca; solo se ve desde el panel)
  fuerzaCopa: 0.5,           // cuánto te nubla la vista la primera copa (0 a 1)
  subeCopa: 0.15,            // lo que pega de más cada copa que ya lleves en esa racha
};
