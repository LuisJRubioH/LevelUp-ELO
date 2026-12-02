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
  /** Spec 006 IF: days of the window with practice. */
  active_days?: number;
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

/** Spec 006 IF: a share right — the institution's or the whole municipality's. */
export interface Share {
  right: number;
  total: number;
  pct: number | null;
}

export interface ReportTest {
  template_id: number;
  title: string;
  assigned: number;
  presented: number;
  mean_grade: number | null;
  municipal_mean_grade: number | null;
  qualified: number | null;
  by_pensamiento: { pensamiento: string; institution: Share; municipal: Share }[];
  by_question: {
    label: string;
    topic: string;
    pensamiento: string;
    level: string | null;
    institution: Share;
    municipal: Share;
  }[];
}

export interface InstitutionReport {
  institution: string;
  usage_days: number;
  generated_at: string;
  tests: ReportTest[];
}

export const observerApi = {
  summary: () => api.get<ObserverSummary>("/api/observer/summary"),
  /** Spec 006 IF (FR-106): the institution's report, by thinking and by question. */
  report: () => api.get<InstitutionReport>("/api/observer/report"),
};
