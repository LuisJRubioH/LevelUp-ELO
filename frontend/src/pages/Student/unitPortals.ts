/**
 * pages/Student/unitPortals.ts — El portal de una unidad de la ruta (spec 008 FR-123, FR-124)
 * ==========================================================================================
 * Como el portal de Kemet en Álgebra de 8.°, la escena de una unidad de 10.° y 11.° abre con su
 * historia: una bienvenida, la escena con el guía de la unidad, la pregunta de KatIA y tres
 * preguntas de «Antes de entrar» que no se califican ni se guardan. Al completar todos los pasos
 * de la unidad aparece su cierre, que lleva a la unidad siguiente.
 *
 * El hilo de cada curso está en la propuesta de la dueña (2026-12-19, «hilo narrativo de 10.° y
 * 11.°»), sobre los lugares de las imágenes de cada unidad. Ya están Trigonometría y Precálculo y
 * cálculo, las 4 unidades de cada uno.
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
};
