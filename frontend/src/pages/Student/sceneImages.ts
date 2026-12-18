/**
 * pages/Student/sceneImages.ts — El dibujo de cada paso en la escena de su unidad (spec 008 FR-120)
 * ===========================================================================================
 * La escena de una unidad de 10.° y 11.° (UnitScene.tsx) muestra una tarjeta por paso. Una lección
 * de entrada usa su imagen de KatIA (la de su archivo en Implementacion/fichas_10_11/); un subtema,
 * el dibujo de los encargos 15 y 16 del constructor. Un paso sin dibujo muestra solo su nombre.
 * La clave es el id del mapa (RouteStep.step_id), que nunca se muestra.
 */

export const SCENE_IMAGES: Record<string, string> = {
  "C11.D0": "/leccion/09-pc11/c11-d0-caida-katia.webp",
  "C11.F0": "/leccion/09-pc11/c11-f0-maquina-katia.webp",
  "C11.L0": "/leccion/09-pc11/c11-l0-infinitesimal-katia.webp",
  "C11.P0": "/leccion/09-pc11/c11-p0-caja-katia.webp",
  "C11.R0": "/leccion/09-pc11/c11-r0-baul-katia.webp",
  "E10.C0": "/leccion/10-estadistica/e10-n2-medidas-katia.webp",
  "E10.D0": "/leccion/10-estadistica/e10-n3-errores-katia.webp",
  "E10.M0": "/leccion/10-estadistica/e10-n1-boletines-katia.webp",
  "E10.P0": "/leccion/10-estadistica/e10-n4-dados-katia.webp",
  "E11.E0": "/leccion/10-estadistica/e11-n1-hospital-katia.webp",
  "E11.P0": "/leccion/10-estadistica/e11-n3-tablero-katia.webp",
  "E11.R0": "/leccion/10-estadistica/e11-n4-estaturas-katia.webp",
  "E11.T0": "/leccion/10-estadistica/e11-n2-imprenta-katia.webp",
  "T10.A0": "/leccion/08-trig10/t10-a0-astrolabio-katia.webp",
  "T10.A1": "/leccion/escenas-10-11/t10-a1-rosa.webp",
  "T10.A2": "/leccion/escenas-10-11/t10-a2-vela.webp",
  "T10.A3": "/leccion/escenas-10-11/t10-a3-cabrestante.webp",
  "T10.A4": "/leccion/escenas-10-11/t10-a4-roldanas.webp",
  "T10.F0": "/leccion/08-trig10/t10-f0-noria-katia.webp",
  "T10.G0": "/leccion/08-trig10/t10-g0-conicas-katia.webp",
  "T10.I0": "/leccion/08-trig10/t10-i0-cuerdas-katia.webp",
  "T10.O0": "/leccion/08-trig10/t10-o0-triangulacion-katia.webp",
  "T10.O1": "/leccion/escenas-10-11/t10-o1-estacas.webp",
  "T10.O2": "/leccion/escenas-10-11/t10-o2-botes.webp",
  "T10.O3": "/leccion/escenas-10-11/t10-o3-parcela.webp",
  "T10.R0": "/leccion/08-trig10/t10-r0-sombra-katia.webp",
  "T10.R1": "/leccion/escenas-10-11/t10-r1-cuerda.webp",
  "T10.R2": "/leccion/escenas-10-11/t10-r2-sombras.webp",
  "T10.R3": "/leccion/escenas-10-11/t10-r3-cofa.webp",
  "T10.R4": "/leccion/escenas-10-11/t10-r4-escala.webp",
};
