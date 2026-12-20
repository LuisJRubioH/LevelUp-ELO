/**
 * pages/Student/unitPortals.ts — El portal de una unidad de la ruta (spec 008 FR-123, FR-124)
 * ==========================================================================================
 * Como el portal de Kemet en Álgebra de 8.°, la escena de una unidad de 10.° y 11.° abre con su
 * historia: una bienvenida, la escena con el guía de la unidad, la pregunta de KatIA y tres
 * preguntas de «Antes de entrar» que no se califican ni se guardan. Al completar todos los pasos
 * de la unidad aparece su cierre, que lleva a la unidad siguiente.
 *
 * El hilo de cada curso está en la propuesta de la dueña (2026-12-19, «hilo narrativo de 10.° y
 * 11.°»), sobre los lugares de las imágenes de cada unidad. Ya están los cuatro cursos de la ruta,
 * las 4 unidades de cada uno.
 * La clave es `${curso}/${unidad}`, con la unidad como la trae el paso (N1 … N4). Una unidad sin portal abre
 * directamente con sus tarjetas.
 */

export type PortalIcebreaker =
  | { id: string; kind: "numeric"; prompt: string; answer: string; hint: string }
  | {
      id: string;
      kind: "single_select";
      prompt: string;
      options: { id: string; text: string }[];
      expected: string;
      hint: string;
    };

export interface UnitPortal {
  title: string;
  welcome: string;
  /** Párrafos de la escena, en orden. */
  scene: string[];
  /** La pregunta de KatIA con que cierra la escena. */
  question: string;
  icebreakers: PortalIcebreaker[];
  /** Párrafos del cierre, que aparece al completar todos los pasos de la unidad. */
  closing: string[];
  /** Hacia dónde sigue la historia. */
  next: string;
}

export const UNIT_PORTALS: Record<string, UnitPortal> = {
  "trigonometria/N1": {
    title: "La carta que no cierra",
    welcome:
      "La caravana de Bagdad llevó a KatIA hacia el oeste y muchos siglos adelante, hasta un " +
      "puerto de río: Sevilla, hacia 1510. De aquí salen los barcos hacia una costa que nadie ha " +
      "terminado de dibujar. En esta unidad, medir deja de ser contar pasos: se mide con ángulos.",
    scene: [
      "En la sala de cartas de la escuela de pilotos, sobre una mesa larga, está la carta de la " +
        "costa del Darién. Tiene golfos, ríos y cabos, y también huecos: tramos de costa " +
        "dibujados tres veces, cada vez en un lugar distinto. Rodrigo, un marinero gris que acaba " +
        "de volver de allá, pone el dedo en uno de esos huecos.",
      "«Cada piloto trae una medida distinta del mismo cabo», dice Rodrigo. «Uno contó las horas " +
        "de navegación, otro calculó a ojo. Nadie pudo acercarse a la orilla ni subir al cerro " +
        "para medirlo. Mientras no sepamos medir lo que no se alcanza, esta carta no se puede " +
        "cerrar.»",
      "KatIA levanta el astrolabio de la mesa y lo pone contra la luz de la ventana.",
    ],
    question: "¿Cómo se mide una distancia que no se puede recorrer?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "En el muelle, a la misma hora, un bastón de 1 vara hace una sombra de 2 varas. " +
          "¿Cuántas varas mide la sombra de un mástil de 6 varas?",
        answer: "12",
        hint: "La sombra es el doble de lo que mide cada cosa. → ¿Cuánto es el doble de 6?",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt: "La rueda del timón da media vuelta. ¿Cuántos grados giró?",
        answer: "180",
        hint: "Una vuelta completa son 360 grados. → ¿Y la mitad?",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt:
          "Rodrigo conoce un lado de un triángulo y los dos ángulos que hay en sus extremos. " +
          "¿Puede dibujar el triángulo?",
        options: [
          { id: "one", text: "Sí, queda un solo triángulo" },
          { id: "sides", text: "No, le faltan los otros dos lados" },
          { id: "right", text: "Solo si el triángulo es rectángulo" },
        ],
        expected: "one",
        hint:
          "Dibuja el lado y, en cada extremo, una línea con su ángulo. → ¿En cuántos puntos " +
          "se pueden cruzar esas dos líneas?",
      },
    ],
    closing: [
      "De vuelta en la sala de cartas, Rodrigo marca en la carta el ancho del río, la altura del " +
        "faro y la distancia hasta el cerro, todo medido sin pisar la otra orilla. Esa parte de " +
        "la costa del Darién ya no está dibujada tres veces: tiene un solo lugar.",
      "Pero Inés llega con las bitácoras del último viaje. «La altura del Sol al mediodía no es la " +
        "misma en todo el año, y la marea sube y baja en la estaca del muelle», dice. «Si eso no " +
        "se entiende, las medidas de mañana no van a cuadrar con las de hoy.»",
    ],
    next: "Las bitácoras del piloto, con Inés",
  },
  "trigonometria/N2": {
    title: "Lo que vuelve cada día",
    welcome:
      "Con esa parte de la costa ya medida, KatIA sube a bordo para el viaje de vuelta al Darién. " +
      "De noche, en la cabina del piloto, las cuentas no cuadran: la altura del Sol y la marea " +
      "cambian de un día a otro, y nadie las puede medir antes de que ocurran.",
    scene: [
      "Una linterna se mece sobre la mesa de la cabina. Inés, la aprendiz atigrada de la escuela " +
        "de pilotos, abre la bitácora del último viaje y pasa el dedo por una columna de anotaciones.",
      "«Mira un mes entero», dice Inés. «La altura del Sol al mediodía sube, baja y vuelve a " +
        "empezar. La marea hace lo mismo en la estaca del muelle. Si supiera cómo se repiten, " +
        "podría escribir la marea de mañana sin esperar a verla.»",
      "KatIA sujeta con el astrolabio una tira de papel y dibuja sobre ella una línea que sube y " +
        "baja, una y otra vez.",
    ],
    question: "¿Cómo se describe algo que se repite siempre igual?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt: "La noria de un molino da una vuelta cada 8 minutos. ¿Cuántas vueltas da en una hora?",
        answer: "7.5",
        hint: "Una hora tiene 60 minutos. → ¿Cuántas veces cabe 8 en 60? Puede no ser un número entero.",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt:
          "La marea alta llega cada 12 horas. Si hoy hubo marea alta a las 6 de la mañana, ¿a qué " +
          "hora es la siguiente? Escríbela en formato de 24 horas.",
        answer: "18",
        hint: "Súmale 12 horas a las 6. → En formato de 24 horas, las 6 de la tarde son las 18.",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt: "Un balde de la noria está en lo más alto. Si la rueda da media vuelta, ¿dónde queda?",
        options: [
          { id: "bottom", text: "En lo más bajo" },
          { id: "axis", text: "A la altura del eje" },
          { id: "top", text: "Otra vez arriba" },
        ],
        expected: "bottom",
        hint: "Media vuelta lo lleva al lado opuesto de la rueda. → ¿Qué hay al otro lado de lo más alto?",
      },
    ],
    closing: [
      "En la bitácora de Inés ya está la marea de toda la semana, escrita antes de que llegue. La " +
        "altura del Sol también cuadra con la onda que dibujó KatIA.",
      "Pero las tablas que usan los pilotos son largas, y multiplicar sus números a mano cuesta " +
        "noches enteras. En una isla del norte, un observatorio conoce un atajo.",
    ],
    next: "El observatorio de la isla, con Sofie",
  },
  "trigonometria/N3": {
    title: "El atajo de las tablas",
    welcome:
      "KatIA cruza hacia el norte, hasta una isla pequeña donde un observatorio mide los planetas " +
      "noche tras noche, hacia 1580. Las medidas son exactas. El problema es convertirlas en números " +
      "a tiempo.",
    scene: [
      "Un cuadrante de latón enorme ocupa toda una pared de piedra. Sofie, la ayudante blanca y " +
        "negra del observatorio, ajusta su mira a la luz de una vela.",
      "«Cada medida exige multiplicar números enormes, a mano», dice Sofie. «Una sola de esas " +
        "multiplicaciones nos cuesta horas, y el cielo no espera.»",
      "KatIA abre sobre la mesa dos libros gruesos de tablas, junto a una hoja con dos filas " +
        "largas de cifras que todavía nadie ha multiplicado.",
    ],
    question: "¿Hay igualdades que valgan para cualquier ángulo y ahorren el trabajo?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt: "Sin hacer la cuenta larga: si 25 × 48 = 1200, ¿cuánto es 48 × 25?",
        answer: "1200",
        hint: "Cambiar el orden de los factores no cambia el producto.",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt: "¿Cuál de estas igualdades se cumple con cualquier número x?",
        options: [
          { id: "always", text: "2(x + 3) = 2x + 6" },
          { id: "once", text: "x + 3 = 7" },
          { id: "twice", text: "x² = 9" },
        ],
        expected: "always",
        hint: "Prueba con x = 0 y con x = 1. → ¿Cuál se cumple las dos veces?",
      },
      {
        id: "ICE3",
        kind: "numeric",
        prompt:
          "El seno de un ángulo es la altura de su punto en el círculo. Entre 0° y 360°, contando el " +
          "propio 30°, ¿cuántos ángulos tienen el mismo seno que 30°?",
        answer: "2",
        hint: "Traza una línea horizontal a esa altura. → ¿En cuántos puntos corta al círculo?",
      },
    ],
    closing: [
      "Con las igualdades de las tablas, las multiplicaciones de Sofie se hacen en minutos, y el " +
        "observatorio pone al día años de medidas.",
      "Entre todas, las de Marte no caben en ningún círculo, por más que se ajuste. Sofie las ata " +
        "con una cinta y KatIA las lleva a Praga.",
    ],
    next: "El jardín de Praga, con Jan",
  },
  "trigonometria/N4": {
    title: "La forma de la órbita",
    welcome:
      "En Praga, a comienzos del siglo XVII, las medidas de la isla llegan a un estudio con jardín. " +
      "Hay años de observaciones de Marte sobre la mesa, y ningún círculo pasa por todas.",
    scene: [
      "Es de noche y el punto rojo de Marte se ve sobre el muro del jardín. Jan, el jardinero del " +
        "estudio, clava dos estacas en la tierra blanda y les pasa un lazo de cuerda.",
      "«Dicen que los planetas van en círculo, pero estos puntos se salen», dice Jan, señalando la " +
        "hoja de observaciones. «Yo los canteros ovalados los trazo así, con dos estacas y una " +
        "cuerda.»",
      "KatIA mira los puntos de Marte en la hoja y la curva que empieza a aparecer en la tierra.",
    ],
    question: "¿Qué condición cumplen todos los puntos de una curva?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "Un punto del jardín está 3 pasos al este y 4 pasos al norte de la fuente. ¿A cuántos " +
          "pasos de la fuente está, en línea recta?",
        answer: "5",
        hint: "Los dos caminos y la línea recta forman un triángulo rectángulo. → Usa Pitágoras.",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt: "Jan ata una cuerda a una sola estaca y camina alrededor con la cuerda tensa. ¿Qué traza?",
        options: [
          { id: "circle", text: "Una circunferencia" },
          { id: "oval", text: "Un óvalo" },
          { id: "line", text: "Una recta" },
        ],
        expected: "circle",
        hint: "Todos los puntos quedan a la misma distancia de la estaca. → ¿Qué curva es esa?",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt: "¿Qué hace falta para ubicar un punto en una hoja plana?",
        options: [
          { id: "two", text: "Dos números" },
          { id: "one", text: "Un número" },
          { id: "angle", text: "Un ángulo, solo" },
        ],
        expected: "two",
        hint: "En una regla basta un número. → ¿Y si además puedes moverte hacia arriba?",
      },
    ],
    closing: [
      "Con la cuerda y las dos estacas, KatIA y Jan trazan la órbita: Marte cabe en una elipse, con " +
        "el Sol en uno de sus focos. De vuelta en Sevilla, la carta del Darién por fin cierra.",
      "Esa noche Jan pregunta por qué Marte sigue justo esa forma, y KatIA todavía no lo sabe.",
    ],
    next: "Esa pregunta abre Precálculo y cálculo, en 11.°",
  },
  "precalculo_calculo/N1": {
    title: "El dial que se quedó a medio camino",
    welcome:
      "La pregunta de Jan viaja con KatIA: ¿por qué Marte sigue una elipse? La lleva a finales del " +
      "siglo XVII, a un estudio con dos escritorios espalda con espalda, uno inglés y uno alemán. " +
      "Los dos persiguen la misma idea: cómo medir un cambio que ocurre en un instante. Antes hay " +
      "que saber qué número marca algo que se quedó entre dos.",
    scene: [
      "Londres, 1673. En el taller de instrumentos, sobre una mesa cubierta con un paño, está la " +
        "máquina de calcular de bronce del escritorio alemán. Tobías, el fabricante de " +
        "instrumentos gris, gira la manivela y la máquina se detiene con un dial trabado entre " +
        "dos marcas.",
      "«¿Marca el 3 o marca el 4?», dice Tobías, con un destornillador diminuto en la mano. «Ni lo " +
        "uno ni lo otro. Y si no sé cuánto se puede alejar del número correcto, no puedo confiar " +
        "en ninguna cuenta de esta máquina.»",
      "KatIA pone junto al dial una regla de marcas finas y, sobre una tira de papel, clava dos " +
        "cintas que encierran un tramo de la línea.",
    ],
    question: "¿Qué número marca algo que se quedó entre dos, y con cuánta seguridad?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "single_select",
        prompt: "¿Cuál de estos números está entre 3,4 y 3,5?",
        options: [
          { id: "345", text: "3,45" },
          { id: "36", text: "3,6" },
          { id: "304", text: "3,04" },
        ],
        expected: "345",
        hint: "Escribe los extremos con dos decimales: 3,40 y 3,50. → ¿Cuál queda en medio?",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt:
          "La regla de Tobías tiene una marca cada milímetro. Entre la marca de 2 cm y la de 3 cm, " +
          "¿cuántos espacios de un milímetro hay?",
        answer: "10",
        hint: "De 2 cm a 3 cm hay 1 cm. → ¿Cuántos milímetros tiene un centímetro?",
      },
      {
        id: "ICE3",
        kind: "numeric",
        prompt:
          "Una pieza debe medir 50 mm, y Tobías la acepta si se equivoca 2 mm o menos. ¿Cuál es la " +
          "medida más grande que acepta, en milímetros?",
        answer: "52",
        hint: "Puede pasarse de 50 hasta 2 mm. → ¿Cuánto es 50 + 2?",
      },
    ],
    closing: [
      "El dial queda calibrado: Tobías sabe entre qué marcas está cada número y cuánto se puede " +
        "equivocar cada medida. La máquina vuelve al escritorio alemán y sus cuentas ya son de fiar.",
      "En el estudio, Hanna, la copista, tiene un problema nuevo: le pidieron copiar la misma curva " +
        "en dos hojas distintas, y en cada una tiene que seguir una regla diferente.",
    ],
    next: "Dos cuadrículas, con Hanna",
  },
  "precalculo_calculo/N2": {
    title: "Una curva, dos cuadrículas",
    welcome:
      "Con la máquina arreglada, las cuentas salen bien. Ahora el problema es otro: decir cómo una " +
      "cantidad depende de otra, para que una curva se pueda dibujar en cualquier hoja sin perderla.",
    scene: [
      "En el estudio, hacia 1680, la luz entra color pergamino. Hanna, la copista, tiene dos hojas " +
        "sobre la mesa: una con una cuadrícula de líneas finas y otra con círculos alrededor de un " +
        "centro y rayos que salen de él. En las dos empezó la misma espiral.",
      "«En la cuadrícula cada punto se ubica con dos distancias», dice Hanna. «En la de círculos, " +
        "con un ángulo y la distancia al centro. Es la misma curva, y en cada hoja tengo que seguir " +
        "una regla distinta para saber dónde va el punto siguiente.»",
      "KatIA apoya la punta del compás en el centro de la hoja de círculos y, con la otra mano, " +
        "sigue la espiral con la pluma sobre la cuadrícula.",
    ],
    question: "¿Cómo se escribe la regla que dice dónde va cada punto?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt: "Una máquina recibe un número, lo multiplica por 3 y le suma 1. Si entra 4, ¿qué sale?",
        answer: "13",
        hint: "Primero multiplica: 4 × 3. → Después súmale 1.",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt:
          "Una máquina duplica el número que entra, y lo que sale de ella entra en otra que le resta " +
          "5. Si a la primera entra 6, ¿qué sale de la segunda?",
        answer: "7",
        hint: "La primera da 6 × 2 = 12. → La segunda le quita 5 a ese 12.",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt:
          "En la hoja de círculos, 0° apunta a la derecha. Un punto está a 3 pasos del centro, en la " +
          "dirección de 90°. En la cuadrícula, ¿dónde queda?",
        options: [
          { id: "up", text: "3 pasos arriba del centro" },
          { id: "right", text: "3 pasos a la derecha del centro" },
          { id: "far", text: "90 pasos arriba del centro" },
        ],
        expected: "up",
        hint:
          "90° es un cuarto de vuelta desde la derecha, en contra de las agujas del reloj. → ¿Hacia " +
          "dónde queda? La distancia sigue siendo 3.",
      },
    ],
    closing: [
      "Con una regla para cada hoja, Hanna termina la espiral en las dos y se ven iguales. KatIA " +
        "ya sabe escribir cómo una cantidad depende de otra.",
      "Pero la velocidad de un instante no se ve en ninguna hoja: hay que mirar tramos cada vez más " +
        "cortos. Hanna le da a KatIA una carta del escritorio inglés. Habla de una granja donde, en " +
        "1665, alguien esperó a que pasara la peste pensando justo en eso.",
    ],
    next: "La granja de 1665, con Martha",
  },
  "precalculo_calculo/N3": {
    title: "Partir sin terminar nunca",
    welcome:
      "KatIA viaja unos años atrás, al campo inglés de 1665. La peste cerró la universidad de " +
      "Cambridge y la gente se quedó en sus casas. En una granja, una pregunta que parece un juego " +
      "de palabras no deja dormir a nadie.",
    scene: [
      "Es una tarde de verano en el cuarto de arriba de una casa de piedra. Por la ventana se ven el " +
        "huerto y un camino vacío. Martha, la ayudante de la granja, aserró una vara por la mitad, " +
        "y una mitad otra vez por la mitad, y otra vez: los trozos quedan en fila, del más largo al " +
        "más diminuto.",
      "«En esta casa alguien se pasa el día preguntando qué velocidad tiene algo en un instante, si " +
        "en un instante no recorre nada», dice Martha. «Yo sigo cortando la vara, y cada trozo es " +
        "la mitad del anterior. ¿Cuándo se acaba?»",
      "KatIA sostiene el trozo más pequeño entre dos dedos de metal. Al lado, en una hoja, hay un " +
        "círculo con polígonos dibujados adentro, cada uno con más lados que el anterior.",
    ],
    question: "¿A qué se acerca algo que se parte a la mitad sin terminar nunca?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "Martha corta una cinta de 1 metro por la mitad, y una de las mitades otra vez por la " +
          "mitad. ¿Cuánto mide, en metros, el trozo más pequeño?",
        answer: "0.25",
        hint: "La mitad de 1 es 0,5. → ¿Cuánto es la mitad de 0,5?",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt:
          "Dentro de un círculo dibujas polígonos, cada uno con más lados que el anterior. ¿A qué se " +
          "parecen cada vez más?",
        options: [
          { id: "circle", text: "Al círculo" },
          { id: "square", text: "A un cuadrado" },
          { id: "point", text: "A un punto" },
        ],
        expected: "circle",
        hint: "Con muchos lados, cada lado es muy corto y casi toca el borde. → ¿Qué borde es ese?",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt: "¿El número 0,999…, con nueves que no se acaban nunca, es igual a 1?",
        options: [
          { id: "yes", text: "Sí, es igual a 1" },
          { id: "less", text: "No, es un poquito menor" },
          { id: "depends", text: "Depende de cuántos nueves escribas" },
        ],
        expected: "yes",
        hint:
          "Si fueran distintos, habría algún número entre los dos. → ¿Qué número cabe entre " +
          "0,999… y 1?",
      },
    ],
    closing: [
      "Con Martha, KatIA aprende a decir a qué se acerca algo que nunca llega: los trozos se acercan " +
        "a cero, los polígonos al círculo, y 0,999… es 1. Lo que es muy pequeño no es cero.",
      "Con esa idea, el instante tiene sentido: su velocidad es aquello a lo que se acercan las " +
        "velocidades de tramos cada vez más cortos. KatIA vuelve al estudio de los dos escritorios " +
        "para medirla.",
    ],
    next: "El estudio al amanecer, con Lotte",
  },
  "precalculo_calculo/N4": {
    title: "La recta que toca la elipse",
    welcome:
      "KatIA vuelve al estudio de los dos escritorios, al amanecer. En la pared sigue la elipse de " +
      "Marte que trajo de Praga. Ya sabe a qué se acercan los tramos cada vez más cortos: ahora " +
      "toca medir con eso la velocidad de un instante.",
    scene: [
      "Lotte, la ayudante del estudio, suelta una bola de bronce por una rampa de madera. Al lado, " +
        "un péndulo cuelga de su soporte y un reloj de arena va por la mitad.",
      "«Cuando la bola pasa por esta marca, ¿qué tan rápido va?», pregunta Lotte. «No en promedio, " +
        "sino justo ahí. En el escritorio inglés lo escriben con puntos sobre las letras, y en el " +
        "alemán con otras señales, pero los dos preguntan lo mismo.»",
      "KatIA apoya una regla contra la elipse de la pared, de modo que la toque en un solo punto, y " +
        "mira la bola por encima del hombro.",
    ],
    question: "¿Cuánto cambia algo justo en un instante?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "Una bola cae 5 metros en el primer segundo y 20 metros en los dos primeros segundos. " +
          "¿Cuántos metros recorre durante el segundo segundo?",
        answer: "15",
        hint: "Quita lo que recorrió en el primer segundo. → ¿Cuánto es 20 − 5?",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt:
          "Con un cartón cuadrado de 12 cm de lado se hace una caja: se corta un cuadrado de 2 cm en " +
          "cada esquina y se doblan los bordes. ¿Cuál es su volumen, en cm³?",
        answer: "128",
        hint: "El fondo queda de 12 − 2 − 2 = 8 cm de lado y la altura es 2 cm. → ¿Cuánto es 8 × 8 × 2?",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt:
          "Una regla toca una circunferencia en un solo punto, sin cortarla. ¿Cómo queda respecto al " +
          "radio que llega a ese punto?",
        options: [
          { id: "perp", text: "Perpendicular al radio" },
          { id: "par", text: "Paralela al radio" },
          { id: "45", text: "A 45° del radio" },
        ],
        expected: "perp",
        hint: "Dibuja la circunferencia, un radio y la regla que solo la roza. → ¿Qué ángulo hacen?",
      },
    ],
    closing: [
      "La regla de Lotte toca la elipse de Marte en un solo punto: es la recta tangente, y su " +
        "pendiente es la derivada. Con ella KatIA mide cómo cambia la velocidad de Marte en cada " +
        "punto de su órbita, y la cuenta de la elipse sale: el Sol atrae a Marte con más fuerza " +
        "cuando lo tiene más cerca.",
      "Los dos escritorios, cada uno con su notación, habían llegado a la misma idea. Jan ya tiene " +
        "su respuesta.",
    ],
    next: "Medir cualquier cambio, ahora con la derivada",
  },
  "estadistica_10/N1": {
    title: "La ciudad en una canasta",
    welcome:
      "KatIA entra en la sala de una vieja oficina de registros. Hay estantes hasta el techo con " +
        "boletines, cuentas y medidas de toda la ciudad, y el registrador tiene una sola " +
        "pregunta: ¿se puede saber algo cierto de toda la ciudad mirando solo una parte? En este " +
        "curso KatIA reúne las herramientas para responderla.",
    scene: [
      "En un rincón de la oficina hay un mueble de casillas, cada una repleta de boletines " +
        "semanales. Sam, el escribiente de los registros, deja sobre la mesa una canasta con " +
        "cientos de ellos y un libro abierto con las columnas vacías.",
      "«El registrador quiere saber cuántas familias de la ciudad tienen pozo propio», dice Sam. " +
        "«Leer todos los boletines me tomaría el invierno entero. Si leo solo unos cuantos, " +
        "¿cuáles? Si saco los de encima, todos son de la misma calle.»",
      "KatIA cierra los ojos y saca un puñado de boletines del fondo de la canasta.",
    ],
    question: "¿Cómo se escoge una parte que hable bien por el todo?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "single_select",
        prompt:
          "Quieres saber cuál es el deporte favorito de tu colegio. ¿A quién le preguntas?",
        options: [
          { id: "random", text: "A estudiantes de todos los cursos, sacados al azar" },
          { id: "court", text: "A los que están en la cancha de fútbol" },
          { id: "friends", text: "A tus amigos" },
        ],
        expected: "random",
        hint:
          "Los que están en la cancha ya escogieron un deporte. → ¿Qué grupo se parece más a " +
            "todo el colegio?",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt:
          "En la tabla de Sam, la fila «pozo propio» tiene 5 marcas y la fila «fuente del " +
            "barrio» tiene 15. ¿Qué porcentaje de los boletines tiene pozo propio?",
        answer: "25",
        hint:
          "En total son 5 + 15 = 20 boletines. → 5 de 20 es un cuarto: ¿qué porcentaje es eso?",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt:
          "Dos barras muestran 50 y 52 familias, pero el eje empieza en 48, así que la segunda " +
            "barra se ve el doble de alta. ¿La segunda cantidad es el doble?",
        options: [
          { id: "no", text: "No, solo son 2 familias más" },
          { id: "yes", text: "Sí, es el doble" },
          { id: "unknown", text: "No se puede saber" },
        ],
        expected: "no",
        hint:
          "Lee los números, no la altura de las barras. → ¿Cuánto es 52 − 50?",
      },
    ],
    closing: [
      "Con un puñado de boletines bien escogidos, Sam llena la tabla en una tarde y el " +
        "registrador tiene su primera respuesta. KatIA aprende que preguntarles a muchos no " +
        "sirve si no son los que representan a todos.",
      "Pero en el taller de al lado, Clara tiene que decidir qué talla de abrigo coser en " +
        "cantidad, y sus medidas no se ponen de acuerdo.",
    ],
    next: "El taller de los abrigos, con Clara",
  },
  "estadistica_10/N2": {
    title: "El abrigo que le sirve a la mayoría",
    welcome:
      "El registrador también guarda las medidas de un regimiento entero. Una sastre las " +
        "necesita: tiene que coser cientos de abrigos y no puede tomarle la medida a cada " +
        "soldado.",
    scene: [
      "En el cuarto de medidas del taller, filas de abrigos iguales cuelgan de una barra, cada " +
        "uno de una talla un poco distinta. Clara, la sastre, tiene sobre la mesa montones de " +
        "papelitos con medidas, unos altos y otros bajos.",
      "«Si coso todos los abrigos de la talla promedio, ¿cuántos soldados quedan bien?», dice " +
        "Clara. «Puede que ninguno tenga justo esa medida. Y un solo soldado muy grande me corre " +
        "el promedio hacia arriba.»",
      "KatIA rodea con la cinta de medir el pecho de un abrigo puesto en el maniquí.",
    ],
    question: "¿Qué número representa bien a todo un grupo?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "Las tallas de zapatos de un grupo son 36, 37, 37, 38, 37 y 39. ¿Cuál es la talla más " +
            "común?",
        answer: "37",
        hint:
          "Cuenta cuántas veces aparece cada talla. → ¿Cuál se repite más?",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt:
          "Tres familias tienen 1, 2 y 4 hijos. El promedio es 2,33 hijos. ¿Alguna familia tiene " +
            "2,33 hijos?",
        options: [
          { id: "no", text: "No, ninguna puede tenerlos" },
          { id: "middle", text: "Sí, la del medio" },
          { id: "all", text: "Sí, todas en promedio" },
        ],
        expected: "no",
        hint:
          "Los hijos se cuentan con números enteros. → ¿Puede una familia tener 2,33 hijos?",
      },
      {
        id: "ICE3",
        kind: "numeric",
        prompt:
          "Cinco medidas de pecho: 90, 92, 94, 96 y 200 cm (la última es un error de anotación). " +
            "¿Cuál es la mediana, en cm?",
        answer: "94",
        hint:
          "Ordénalas y toma la del medio. → El 200 queda en un extremo y no la mueve.",
      },
    ],
    closing: [
      "Clara cose sobre todo la talla que más se repite y la del medio, y casi todo el " +
        "regimiento queda bien. El abrigo promedio que nadie iba a llevar no se cose.",
      "Saber dónde está el centro no basta. En la azotea, Félix tiene diez medidas de una misma " +
        "estrella que no coinciden, y no sabe cuánto confiar en ellas.",
    ],
    next: "La azotea de las estrellas, con Félix",
  },
  "estadistica_10/N3": {
    title: "Diez medidas de una estrella",
    welcome:
      "Por la escalera de la oficina se sube a una azotea con un pequeño observatorio. Sus " +
        "medidas también llegan al registro, y no siempre dicen lo mismo.",
    scene: [
      "Es de noche y el telescopio de bronce apunta a una estrella brillante. Félix, el ayudante " +
        "del observatorio, clavó en un tablero diez alfileres, uno por cada medida de la " +
        "posición de la estrella. Casi todos quedaron juntos, pero unos pocos quedaron lejos.",
      "«Medí diez veces lo mismo y me dio diez cosas distintas», dice Félix. «Si los alfileres " +
        "estuvieran más juntos confiaría más. ¿Pero cómo se dice con un número qué tan juntos " +
        "están?»",
      "KatIA tiende un hilo rojo entre los dos alfileres de los extremos.",
    ],
    question: "¿Cómo se mide qué tan esparcidos están unos datos?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "Félix midió 12, 14, 13, 15 y 16. ¿Cuál es la diferencia entre la medida más grande y " +
            "la más pequeña?",
        answer: "4",
        hint:
          "La más grande es 16 y la más pequeña es 12. → ¿Cuánto es 16 − 12?",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt:
          "Ana llegó a clase a las 7:00, 7:01 y 7:02. Beto llegó a las 6:50, 7:01 y 7:12. Los " +
            "dos llegan en promedio a las 7:01. ¿Quién es más parejo?",
        options: [
          { id: "ana", text: "Ana" },
          { id: "beto", text: "Beto" },
          { id: "same", text: "Los dos por igual" },
        ],
        expected: "ana",
        hint:
          "Mira cuánto se aleja cada llegada de las 7:01. → ¿Quién se aleja menos?",
      },
      {
        id: "ICE3",
        kind: "numeric",
        prompt:
          "Ordena 8, 3, 10, 5 y 6 de menor a mayor. ¿Qué número queda en el medio?",
        answer: "6",
        hint:
          "Empieza por el más pequeño, que es 3. → De cinco números, el del medio es el tercero.",
      },
    ],
    closing: [
      "Con el hilo rojo y una caja con dos bigotes, Félix ve de un vistazo dónde se amontonan " +
        "sus medidas y cuáles quedaron lejos. Ya sabe cuánto confiar en la estrella.",
      "Abajo, el registrador tiene una carta sin responder: una partida de dados se cortó a la " +
        "mitad, y nadie sabe cómo repartir lo que estaba en juego.",
    ],
    next: "La partida interrumpida, con Bruno",
  },
  "estadistica_10/N4": {
    title: "La partida interrumpida",
    welcome:
      "En el registro también se guardan cartas. Una de ellas, sellada con cera, trae un " +
        "problema que no es de medir sino de prever: qué tan posible es algo que todavía no ha " +
        "pasado.",
    scene: [
      "A la luz de una vela quedó un tablero con una partida a medio jugar, un par de dados y un " +
        "montón de monedas partido en dos pilas desiguales. Bruno, que guarda el tablero, abre " +
        "las dos cartas.",
      "«Dos jugadores apostaron a quien ganara primero tres rondas», dice Bruno. «Uno llevaba " +
        "dos y el otro una cuando los llamaron a casa. ¿Partimos el dinero por la mitad? No " +
        "parece justo: el que iba ganando tenía más posibilidades.»",
      "KatIA lanza un dado en la palma de la mano y mira del tablero a las cartas.",
    ],
    question: "¿Cómo se mide qué tan posible es algo que todavía no ha pasado?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "single_select",
        prompt:
          "Al lanzar un dado, ¿qué es más fácil: sacar un número par o sacar un 6?",
        options: [
          { id: "even", text: "Un número par" },
          { id: "six", text: "Un 6" },
          { id: "same", text: "Los dos por igual" },
        ],
        expected: "even",
        hint:
          "Los pares son tres: 2, 4 y 6. → ¿Cuántas caras tienen el 6?",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt:
          "Lanzas una moneda 1000 veces. ¿Qué es lo más probable?",
        options: [
          { id: "near", text: "Que salga cara cerca de 500 veces" },
          { id: "exact", text: "Que salga cara exactamente 500 veces" },
          { id: "most", text: "Que salga cara casi siempre" },
        ],
        expected: "near",
        hint:
          "Con tantos lanzamientos, las caras se acercan a la mitad, pero rara vez caen justo en " +
            "ella. → ¿Qué opción dice «cerca»?",
      },
      {
        id: "ICE3",
        kind: "numeric",
        prompt:
          "Lanzas dos monedas. ¿Cuántas salidas posibles hay?",
        answer: "4",
        hint:
          "Escríbelas: cara-cara, cara-sello… → No olvides sello-cara y sello-sello.",
      },
    ],
    closing: [
      "Bruno y KatIA cuentan las formas en que podía terminar la partida: el que iba ganando se " +
        "llevaba tres de cada cuatro. Reparten las monedas en esa proporción y los dos jugadores " +
        "quedan conformes.",
      "Ahora el registrador sabe leer sus estantes: escoger una buena muestra, hallar su centro, " +
        "medir cuánto se esparce y calcular qué tan posible es algo. Le queda una pregunta más " +
        "difícil: cuándo una conclusión se sostiene.",
    ],
    next: "Esa pregunta sigue en Estadística 11.°",
  },
  "estadistica_11/N1": {
    title: "¿Funcionó o fue casualidad?",
    welcome:
      "KatIA vuelve a la casa de los registros. El registrador ya sabe leer sus estantes, pero " +
        "ahora le llegan conclusiones de otros, y no todas se sostienen. La primera viene de un " +
        "hospital.",
    scene: [
      "En la oficina de registros de un hospital militar, ordenada y luminosa, hay pilas de " +
        "libros y una hoja grande con una gráfica circular a medio colorear. Agnes, la enfermera " +
        "blanca de los registros, se asoma a la puerta con su lámpara.",
      "«Desde que lavamos las sábanas todos los días mueren menos soldados», dice Agnes. «Pero " +
        "también llegó el invierno y vinieron menos heridos. ¿Fue lo que cambiamos, o fue " +
        "casualidad?»",
      "KatIA señala con un dedo de metal la cuña más grande de la gráfica.",
    ],
    question: "¿Cómo se sabe si un cambio de verdad funcionó?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "single_select",
        prompt:
          "Quieres saber si estudiar con música ayuda. ¿Qué comparación sirve más?",
        options: [
          { id: "groups", text: "Dos grupos parecidos, sorteados: uno con música y otro sin ella" },
          { id: "years", text: "Tus notas de este año contra las del año pasado" },
          { id: "ask", text: "Preguntarles a los que ya estudian con música" },
        ],
        expected: "groups",
        hint:
          "Para comparar, los grupos deben diferir en una sola cosa. → ¿Qué opción lo asegura?",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt:
          "Una encuesta dice que el 60 % prefiere el parque, con un margen de error de 3 puntos. " +
            "¿Cuál es el porcentaje más alto que podría ser en realidad?",
        answer: "63",
        hint:
          "El margen se suma y se resta. → ¿Cuánto es 60 + 3?",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt:
          "Un remedio se probó en 2 personas y las dos mejoraron. ¿Ya se puede decir que " +
            "funciona?",
        options: [
          { id: "notyet", text: "Todavía no: son muy pocas y no hay con quién compararlas" },
          { id: "yes", text: "Sí, funcionó en todos" },
          { id: "fast", text: "Sí, si mejoraron rápido" },
        ],
        expected: "notyet",
        hint:
          "Dos personas pueden mejorar solas. → ¿Con quién las comparas?",
      },
    ],
    closing: [
      "Agnes compara dos salas parecidas, una con el cambio y otra sin él, y la diferencia se " +
        "mantiene: el cambio funcionó. La gráfica circular queda terminada y convence a los " +
        "médicos.",
      "Para el siguiente registro hace falta contar sin escribirlo todo. En la imprenta, Pip " +
        "quiere saber de cuántas formas se puede componer el título de un cartel.",
    ],
    next: "La imprenta, con Pip",
  },
  "estadistica_11/N2": {
    title: "Contar sin hacer la lista",
    welcome:
      "El registrador quiere imprimir carteles con lo que dicen sus registros. En la imprenta el " +
        "problema ya no es medir sino contar: de cuántas formas se puede ordenar y escoger.",
    scene: [
      "En una imprenta pequeña, los tipos de metal esperan en una caja inclinada. Pip, el " +
        "aprendiz, entinta la prensa al fondo. KatIA tiene en la mano el componedor y prueba un " +
        "orden de tipos, mientras otros esperan a un lado.",
      "«Para el título hay cinco adornos y quiero probar todos los órdenes antes de escoger " +
        "uno», dice Pip. «Llevo veinte y no se acaban. ¿Cuántos son?»",
      "KatIA cambia de lugar dos tipos y cuenta en voz baja.",
    ],
    question: "¿Cuántas formas hay, sin escribir la lista entera?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "¿De cuántas formas se pueden sentar tres amigos en una fila de tres sillas?",
        answer: "6",
        hint:
          "El primero puede escoger entre 3 sillas, el segundo entre 2 y el tercero ocupa la que " +
            "queda. → ¿Cuánto es 3 × 2 × 1?",
      },
      {
        id: "ICE2",
        kind: "numeric",
        prompt:
          "De 4 estudiantes hay que escoger 2 para un comité, sin importar el orden. ¿Cuántos " +
            "comités distintos hay?",
        answer: "6",
        hint:
          "Llama a los estudiantes A, B, C y D y escribe las parejas: AB, AC, AD… → BA es la " +
            "misma que AB: no la cuentes dos veces.",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt:
          "De una bolsa con 3 bolas rojas y 1 azul sacas una roja y no la devuelves. Para la " +
            "segunda sacada, ¿cuántas rojas quedan?",
        options: [
          { id: "two", text: "Quedan 2 rojas" },
          { id: "three", text: "Siguen 3 rojas" },
          { id: "four", text: "Hay 4 rojas" },
        ],
        expected: "two",
        hint:
          "La bola que sacaste ya no está en la bolsa. → ¿Cuánto es 3 − 1?",
      },
    ],
    closing: [
      "KatIA le muestra a Pip la cuenta: 5 × 4 × 3 × 2 × 1 = 120 órdenes. Pip escoge el suyo sin " +
        "probarlos todos, y los carteles salen ese mismo día.",
      "En el taller de la esquina, Otto suelta bolas por un tablero de clavos, y siempre se " +
        "juntan en el fondo formando una campana. Nadie sabe por qué.",
    ],
    next: "El tablero de clavos, con Otto",
  },
  "estadistica_11/N3": {
    title: "La campana de los clavos",
    welcome:
      "En un taller cercano hay un tablero de madera con un triángulo de clavos. Cada bola que " +
        "cae rebota a la izquierda o a la derecha sin que nadie pueda adivinar hacia dónde, y " +
        "sin embargo todas juntas dibujan siempre la misma forma.",
    scene: [
      "Otto, el del taller del tablero, abre la compuerta de arriba y deja caer una bola. Rebota " +
        "en un clavo, en otro, y cae en una de las columnas del fondo, donde las demás ya forman " +
        "una campana. Al lado hay una bandeja de dos compartimentos con bolas repartidas.",
      "«Ninguna bola sabe adónde va», dice Otto. «Pero si ya sé que una rebotó a la derecha en " +
        "el primer clavo, ¿cambia adónde puede llegar? Yo creo que sí, pero no sé cuánto.»",
      "KatIA sostiene la compuerta con un dedo de metal y sigue la bola con su ojo turquesa.",
    ],
    question: "¿Cómo cambia una probabilidad cuando ya se sabe algo?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "numeric",
        prompt:
          "Del compartimento izquierdo de la bandeja, que tiene 3 bolas rojas y 1 blanca, sacas " +
            "una al azar. ¿Cuál es la probabilidad de que sea roja? Escríbela como decimal.",
        answer: "0.75",
        hint:
          "Son 4 bolas y 3 son rojas. → ¿Cuánto es 3 ÷ 4?",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt:
          "Lanzas una moneda y sale cara. ¿Qué tan probable es que el siguiente lanzamiento " +
            "también sea cara?",
        options: [
          { id: "same", text: "Igual que siempre: la mitad de las veces" },
          { id: "less", text: "Menos, porque ya salió cara" },
          { id: "more", text: "Más, porque va en racha" },
        ],
        expected: "same",
        hint:
          "La moneda no recuerda lo que salió antes. → ¿Cambia algo para el lanzamiento " +
            "siguiente?",
      },
      {
        id: "ICE3",
        kind: "numeric",
        prompt:
          "Un juego paga 10 monedas si sale cara y nada si sale sello. En promedio, ¿cuánto " +
            "ganas por partida?",
        answer: "5",
        hint:
          "Ganas 10 la mitad de las veces y 0 la otra mitad. → ¿Cuál es el promedio de 10 y 0?",
      },
    ],
    closing: [
      "Otto marca adónde llegan las bolas que rebotaron primero a la derecha: casi todas " +
        "terminan en la mitad derecha. Saber algo cambia la probabilidad, y la campana es la " +
        "suma de muchos rebotes al azar.",
      "Queda la pregunta más vieja del registrador: si dos medidas suben juntas, ¿una sirve para " +
        "predecir la otra? En el cobertizo del jardín, Rosa mide estaturas.",
    ],
    next: "El cobertizo de las estaturas, con Rosa",
  },
  "estadistica_11/N4": {
    title: "Lo que va junto",
    welcome:
      "La última pregunta del registrador es de las más viejas: si dos medidas suben juntas, ¿se " +
        "puede predecir una con la otra? En el cobertizo de un jardín, convertido en cuarto de " +
        "medidas, una jardinera lleva años anotando estaturas.",
    scene: [
      "En la pared del cobertizo hay un tablero con muchos alfileres que forman una nube que " +
        "sube de izquierda a derecha. Junto a la puerta, Rosa, la jardinera, mide a un gatito al " +
        "lado de una vara, mientras el gato adulto espera su turno.",
      "«Cada alfiler es una familia: la estatura de los padres y la del hijo ya grande», dice " +
        "Rosa. «Los padres altos tienen hijos altos, pero no tanto como ellos. Si me dan la " +
        "estatura de unos padres, ¿puedo decir cuánto va a medir su hijo?»",
      "KatIA tensa una cuerda por el medio de la nube y ajusta uno de sus extremos.",
    ],
    question: "¿Qué tanto dice una medida de la otra?",
    icebreakers: [
      {
        id: "ICE1",
        kind: "single_select",
        prompt:
          "Unos padres miden mucho más que el promedio. Según lo que vio Rosa, ¿cuánto medirá " +
            "probablemente su hijo ya adulto?",
        options: [
          { id: "less", text: "Será alto, pero menos que ellos" },
          { id: "same", text: "Medirá lo mismo que ellos" },
          { id: "more", text: "Será más alto que ellos" },
        ],
        expected: "less",
        hint:
          "Rosa lo dijo en la escena. → ¿Cómo eran los hijos de padres altos?",
      },
      {
        id: "ICE2",
        kind: "single_select",
        prompt:
          "En una nube de puntos, cuando una medida es mayor, la otra casi siempre también lo " +
            "es. ¿Cómo se ve la nube?",
        options: [
          { id: "up", text: "Sube de izquierda a derecha" },
          { id: "down", text: "Baja de izquierda a derecha" },
          { id: "flat", text: "No tiene ninguna dirección" },
        ],
        expected: "up",
        hint:
          "A la derecha están los valores grandes de la primera medida. → Si la segunda también " +
            "crece, ¿los puntos suben o bajan?",
      },
      {
        id: "ICE3",
        kind: "single_select",
        prompt:
          "En los meses en que se venden más paraguas también hay más resfriados. ¿Los paraguas " +
            "causan resfriados?",
        options: [
          { id: "no", text: "No: los dos suben con la temporada de lluvias" },
          { id: "yes", text: "Sí, los paraguas enferman" },
          { id: "together", text: "Sí, porque suben juntos" },
        ],
        expected: "no",
        hint:
          "Piensa en qué pasa en la temporada de lluvias. → ¿Hay algo que haga subir las dos " +
            "cosas a la vez?",
      },
    ],
    closing: [
      "La cuerda de KatIA pasa por el medio de la nube: con ella Rosa calcula la estatura más " +
        "probable de un hijo según la de sus padres, sabiendo que es solo una estimación.",
      "De vuelta en la casa de los registros, KatIA le deja al registrador una regla para todos " +
        "sus estantes: una conclusión vale lo que vale el estudio que la produjo.",
    ],
    next: "Las herramientas del registro ya son tuyas",
  },
};
