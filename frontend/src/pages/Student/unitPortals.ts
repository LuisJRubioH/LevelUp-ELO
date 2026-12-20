/**
 * pages/Student/unitPortals.ts — El portal de una unidad de la ruta (spec 008 FR-123, FR-124)
 * ==========================================================================================
 * Como el portal de Kemet en Álgebra de 8.°, la escena de una unidad de 10.° y 11.° abre con su
 * historia: una bienvenida, la escena con el guía de la unidad, la pregunta de KatIA y tres
 * preguntas de «Antes de entrar» que no se califican ni se guardan. Al completar todos los pasos
 * de la unidad aparece su cierre, que lleva a la unidad siguiente.
 *
 * El hilo de cada curso está en la propuesta de la dueña (2026-12-19, «hilo narrativo de 10.° y
 * 11.°»), sobre los lugares de las imágenes de cada unidad. Piloto: Trigonometría, unidad 1. La clave
 * es `${curso}/${unidad}`, con la unidad como la trae el paso (N1 … N4). Una unidad sin portal abre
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
};
