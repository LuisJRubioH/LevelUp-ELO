/**
 * lib/openGrade.ts
 * ================
 * Spec 006 AB3, OB: how an open answer's grade reads — «correcta»/«incorrecta» for a short answer,
 * the rubric's total over 12 for a procedure, «pendiente» when no grade counts yet.
 */
import type { OpenGrade } from "../api/teacher";

const RUBRIC = ["comprension", "estrategia", "ejecucion", "justificacion"] as const;

export function openGradeLabel(grade: OpenGrade | null): string {
  if (!grade) return "pendiente";
  if ("correct" in grade) return grade.correct ? "correcta" : "incorrecta";
  const total = RUBRIC.reduce((sum, key) => sum + (grade[key] ?? 0), 0);
  return `${total}/12`;
}
