/**
 * pages/Student/unitImages.ts — La portada de cada curso y de cada unidad de la ruta (spec 008 FR-121, FR-122)
 * ==========================================================================================================
 * El mapa de un curso con ruta abre con la portada del curso (KatIA en el mundo de ese grado), y
 * la escena de cada unidad (UnitScene.tsx) abre con la imagen de KatIA de esa unidad: el lugar y la
 * época donde está. Las dibujó el constructor el 2026-12-11 y 12 con los prompts de
 * Implementacion/image-prompts/08-trig10-pilotos-kepler.md y 09-pc11-newton-leibniz.md.
 * Estadística tiene una portada para sus dos cursos; sus imágenes de unidad ya abren sus lecciones
 * de entrada, así que su escena no repite ninguna. Un curso o una unidad sin imagen no muestra nada.
 */

/** Portada del curso, por su id (api/ruta.py ROUTE_COURSES). */
export const COURSE_COVERS: Record<string, string> = {
  trigonometria: "/leccion/08-trig10/t10-00-portada-katia.webp",
  precalculo_calculo: "/leccion/09-pc11/c11-00-portada-katia.webp",
  estadistica_10: "/leccion/10-estadistica/e-00-portada-katia.webp",
  estadistica_11: "/leccion/10-estadistica/e-00-portada-katia.webp",
};

/** Imagen de cada unidad: `${curso}/${unidad}`, con la unidad como la trae el paso (N1 … N4). */
export const UNIT_IMAGES: Record<string, string> = {
  "trigonometria/N1": "/leccion/08-trig10/t10-n1-darien-katia.webp",
  "trigonometria/N2": "/leccion/08-trig10/t10-n2-diarios-katia.webp",
  "trigonometria/N3": "/leccion/08-trig10/t10-n3-observatorio-katia.webp",
  "trigonometria/N4": "/leccion/08-trig10/t10-n4-orbita-katia.webp",
  "precalculo_calculo/N1": "/leccion/09-pc11/c11-n1-maquina-katia.webp",
  "precalculo_calculo/N2": "/leccion/09-pc11/c11-n2-polares-katia.webp",
  "precalculo_calculo/N3": "/leccion/09-pc11/c11-n3-woolsthorpe-katia.webp",
  "precalculo_calculo/N4": "/leccion/09-pc11/c11-n4-tangente-katia.webp",
  "estadistica_10/N1": "/leccion/10-estadistica/e10-n1-boletines-katia.webp",
  "estadistica_10/N2": "/leccion/10-estadistica/e10-n2-medidas-katia.webp",
  "estadistica_10/N3": "/leccion/10-estadistica/e10-n3-errores-katia.webp",
  "estadistica_10/N4": "/leccion/10-estadistica/e10-n4-dados-katia.webp",
  "estadistica_11/N1": "/leccion/10-estadistica/e11-n1-hospital-katia.webp",
  "estadistica_11/N2": "/leccion/10-estadistica/e11-n2-imprenta-katia.webp",
  "estadistica_11/N3": "/leccion/10-estadistica/e11-n3-tablero-katia.webp",
  "estadistica_11/N4": "/leccion/10-estadistica/e11-n4-estaturas-katia.webp",
};
