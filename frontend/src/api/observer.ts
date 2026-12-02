/**
 * api/observer.ts
 * ===============
 * Spec 006 OB (FR-085 … FR-088): the read-only view of an institution's teacher.
 */

import { api } from "./client";
import type { ClassificationBlock, OpenGrade } from "./teacher";

export interface ObserverGroup {
  id: number;
  name: string;
  grade: number | null;
  students: number;
}

export interface ObserverStudent {
  user_id: number;
  /** The display name — never the username (spec 009). */
  name: string;
  grade: string | null;
  group_id: number;
  /** Practice answers in the last `participation_days` days. */
  answers: number;
  last_activity: string | null;
}

export interface ObserverTestRow {
  user_id: number;
  name: string;
  group_id: number;
  /** Submitted attempts. */
  attempts: number;
  /** The counted attempt's grade, 0–100; null before a submission. */
  grade: number | null;
  /** A procedure of the counted attempt still waits for its teacher. */
  grade_pending: boolean;
  submitted_at: string | null;
}

export interface ObserverTest {
  template_id: number;
  title: string;
  course_id: string;
  practice: boolean;
  max_attempts: number;
  group_ids: number[];
  taking: number;
  submitted: number;
  students: ObserverTestRow[];
  /** Spec 006 CL: how many go on per institution and grade, and this institution's blocks. */
  quota: number;
  classification: ClassificationBlock[];
}

/** A grade changed by hand: when, from what, to what and why — never who (FR-088). */
export interface ObserverChange {
  template_id: number;
  template_title: string;
  student: string;
  question_position: number;
  kind: "short" | "procedure";
  changed_at: string;
  grade_before: OpenGrade | null;
  grade_after: OpenGrade;
  reason: string;
}

export interface ObserverSummary {
  institution: string;
  participation_days: number;
  groups: ObserverGroup[];
  students: ObserverStudent[];
  tests: ObserverTest[];
  changes: ObserverChange[];
}

export const observerApi = {
  summary: () => api.get<ObserverSummary>("/api/observer/summary"),
};
