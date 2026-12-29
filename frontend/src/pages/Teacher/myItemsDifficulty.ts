/** Las tres dificultades que elige el docente, en la escala del banco (400–2000; spec 008 FR-010). */
export const DIFFICULTIES = [
  { name: "Fácil", value: 800 },
  { name: "Media", value: 1200 },
  { name: "Difícil", value: 1600 },
];

export const difficultyName = (value: number) =>
  DIFFICULTIES.reduce((best, d) => (Math.abs(d.value - value) < Math.abs(best.value - value) ? d : best)).name;
