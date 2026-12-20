/**
 * pages/Student/unitPortals.ts — El portal de una unidad de la ruta (spec 008 FR-123, FR-124)
 * ==========================================================================================
 * Como el portal de Kemet en Álgebra de 8.°, la escena de una unidad de 10.° y 11.° abre con su
 * historia: una bienvenida, la escena con el guía de la unidad, la pregunta de KatIA y tres
 * preguntas de «Antes de entrar» que no se califican ni se guardan. Al completar todos los pasos
 * de la unidad aparece su cierre, que lleva a la unidad siguiente.
 *
 * El hilo de cada curso está en la propuesta de la dueña (2026-12-19, «hilo narrativo de 10.° y
 * 11.°»), sobre los lugares de las imágenes de cada unidad. Ya está Trigonometría, sus 4 unidades.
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
};
