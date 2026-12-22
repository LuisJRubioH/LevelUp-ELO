/**
 * pages/Student/mapBackgrounds.tsx — Fondo del mapa por unidad
 * ============================================================
 * Cada unidad del mapa se dibuja sobre el lugar donde está KatIA en ella (encargo
 * Implementacion/image-prompts/12-fondos-mapa.md): 10.° y 11.° por unidad (N1 … N4),
 * Álgebra básica por nivel (el prefijo del id del paso). Los demás cursos tienen un fondo
 * propio para todo el curso (encargo 24, Implementacion/encargos/ENCARGO_24_fondos_mapa_cursos.md);
 * el que no aparece aquí queda sobre el fondo general del escenario (CourseMap.css).
 * Las tiras WebP y su CSS los genera scripts/build_map_backgrounds.py; las dibuja MapBands.tsx.
 */

/** Cursos con ruta (api/ruta.py ROUTE_COURSES) → prefijo de sus fondos. */
const ROUTE_BACKGROUNDS: Record<string, string> = {
  trigonometria: "t10",
  precalculo_calculo: "c11",
  estadistica_10: "e10",
  estadistica_11: "e11",
};

/** Álgebra básica: el nivel de cada paso, por el prefijo de su id → su fondo. */
const LEVEL_BACKGROUNDS: [RegExp, string][] = [
  [/^PREALG-N1-/, "prealg-n1"],
  [/^PREALG-N2-/, "prealg-n2"],
  [/^PREALG-N3-/, "prealg-n3"],
  [/^PREALG-N4-/, "prealg-n4"],
  [/^ALG-(A00|N1)-/, "alg-n1"], // Kemet: el papiro de las cuatro casas y su nivel
  [/^ALG-(S00|N2)-/, "alg-n2"], // Bagdad: la Casa de la Sabiduría y su nivel
  [/^ALG-N3-/, "alg-n3"], // la caravana
  [/^ALG-(X00|N4)-/, "alg-mexico"], // la ciudad de los dos calendarios
  [/^ALG-(Q00|N5)-/, "alg-peru"], // la casa de los quipus
  [/^ALG-(W00|N6)-/, "alg-islas"], // el puerto de las canoas
  [/^ALG-(Z00|N7)-/, "alg-china"], // el pabellón de las varillas
];

const LEVEL_COURSE = "algebra_basica";

/** Cursos con un solo fondo para todo el mapa (encargo 24) → su fondo. */
const COURSE_BACKGROUNDS: Record<string, string> = {
  aritmetica_basica: "arit",
  geometria: "geo",
  saber11_matematicas: "s11",
  evaluar_para_avanzar_8: "epa8",
  probabilidad: "prob",
  algebra_lineal: "alin",
  calculo_diferencial: "cdif",
  calculo_integral: "cint",
  calculo_varias_variables: "cvv",
  ecuaciones_diferenciales: "edo",
  DIAN: "dian",
  SENA: "sena",
};

/** Los cursos de Semillero (`<materia>_semillero_<grado>`) comparten un fondo. */
const SEMILLERO_COURSE = /_semillero_\d+$/;
const SEMILLERO_BACKGROUND = "sem";

/** Fondo de una unidad de la ruta (10.° y 11.°), o null si el curso no tiene los suyos. */
export function routeUnitBackground(courseId: string, unit: string): string | null {
  const prefix = ROUTE_BACKGROUNDS[courseId];
  const n = /^N([1-4])$/.exec(unit);
  return prefix && n ? `${prefix}-n${n[1]}` : null;
}

/** Fondo de un curso entero (encargo 24), o null si el curso no tiene uno propio. */
export function courseBackground(courseId: string): string | null {
  if (SEMILLERO_COURSE.test(courseId)) return SEMILLERO_BACKGROUND;
  return COURSE_BACKGROUNDS[courseId] ?? null;
}

/**
 * Fondo de un paso del mapa: en Álgebra básica, el de su nivel (o null si el paso no tiene
 * nivel); en los demás cursos, el del curso entero, o null para el fondo general.
 */
export function levelBackground(courseId: string, nodeId: string | null | undefined): string | null {
  if (courseId !== LEVEL_COURSE) return courseBackground(courseId);
  if (!nodeId) return null;
  const hit = LEVEL_BACKGROUNDS.find(([re]) => re.test(nodeId));
  return hit ? hit[1] : null;
}

export interface MapBand {
  bg: string;
  top: number;
  height: number;
  fadeTop: boolean;
  fadeBottom: boolean;
}

/** Alto del fundido entre dos fondos (px). */
export const BAND_FADE = 56;

/**
 * Agrupa las filas seguidas del mismo fondo en franjas. Cada franja va de la mitad del
 * hueco antes de su primera fila a la mitad del hueco después de la última; la primera
 * empieza arriba del lienzo y la última llega al fondo. La franja siguiente se funde
 * sobre la anterior, que se alarga por debajo para que no quede hueco.
 */
export function mapBands(
  rows: { y: number; bg: string | null }[],
  gap: number,
  height: number,
): MapBand[] {
  const groups: { bg: string; first: number; last: number }[] = [];
  for (const row of rows) {
    if (!row.bg) continue;
    const prev = groups[groups.length - 1];
    if (prev && prev.bg === row.bg) prev.last = row.y;
    else groups.push({ bg: row.bg, first: row.y, last: row.y });
  }
  return groups.map((g, k) => {
    const start = k === 0 ? 0 : g.first - gap / 2 - BAND_FADE / 2;
    const isLast = k === groups.length - 1;
    const end = isLast ? height : g.last + gap / 2 + BAND_FADE / 2;
    return { bg: g.bg, top: start, height: end - start, fadeTop: true, fadeBottom: isLast };
  });
}
