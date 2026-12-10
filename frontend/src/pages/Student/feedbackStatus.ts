/** El estado de un procedimiento enviado, reducido a los cuatro que pinta la pantalla. */
export type StatusKind = "pending" | "ai_reviewed" | "validated" | "unknown";

export function classifyStatus(s: string): StatusKind {
  const v = s.toLowerCase();
  if (v === "validated_by_teacher" || v === "graded" || v === "validated") return "validated";
  if (v === "pending_teacher_validation" || v === "ai_reviewed") return "ai_reviewed";
  if (v === "pending") return "pending";
  return "unknown";
}
