/**
 * lib/classification.ts
 * =====================
 * Spec 006 CL: how a classification status reads, for the teacher and the observer alike.
 */
import type { ClassificationStatus } from "../api/teacher";

export const STATUS_LABEL: Record<ClassificationStatus, string> = {
  qualifies: "Clasifica",
  out: "No clasifica",
  tied: "Empate: decide la mesa",
  absent: "No presentó",
  ranked: "—",
};
