/**
 * api/teacher.ts
 * ==============
 * Clientes HTTP tipados para los endpoints de docente y admin.
 */

import { api } from "./client";
import type { LeagueStats, SubtopicResult } from "./student";

const API_BASE = import.meta.env.VITE_API_URL ?? "";

// ── Tipos compartidos ─────────────────────────────────────────────────────────

export interface Group {
  group_id: number;
  name: string;
  course_id: string | null;
  student_count: number;
}

/** Spec 001 FR-028t: a single-use invitation as its group's teacher sees it. */
export type InvitationStatus = "unused" | "used" | "expired" | "revoked";

export interface Invitation {
  id: number;
  /** XXXXX-XXXXX */
  token: string;
  status: InvitationStatus;
  /** "YYYY-MM-DD HH:MM:SS" */
  created_at: string;
  expires_at: string;
  used_at: string | null;
  /** The student's public name (spec 004 FR-023), for a used invitation. */
  used_by_name: string | null;
}

export interface InvitationList {
  /** Days an unused invitation stays valid (server setting). */
  ttl_days: number;
  invitations: Invitation[];
}

export interface StudentSummary {
  user_id: number;
  /** Spec 004 FR-023: the display name, else the username of an account without one. */
  name: string;
  /** Spec 006 FR-041c: the «Todos» rating (the courses that link the student to the teacher),
   * as screens show it (spec 001 FR-028j); null = pending diagnostic. No other rating is sent. */
  display_rating: number | null;
  rank_label: string | null;
  total_attempts: number;
  accuracy: number;
  last_activity: string | null;
  /** Spec 006 FR-135: the time of the last answer in the window, UTC with its zone. */
  last_answer_at?: string | null;
  group_id?: number | null;
  group_name?: string | null;
  education_level?: string | null;
}

/** Spec 003 L4 (FR-042): one answer — where, right or wrong, the tag; never the value (N11). */
export interface PathAnswer {
  label: string;
  is_expected: boolean | null;
  misconception_tag: string | null;
  answered_at: string;
}

export interface PathRecordNode {
  node_id: string;
  title: string;
  state: string | null;
  answers: PathAnswer[];
  outcome: { diagnostic_correct: number; post_correct: number; items: number; outcome: "gain" | "flat" } | null;
}

/** Spec 005 K3: how a KatIA conversation ended (FR-031) and its kind of difficulty (N2). */
export interface KatiaConversation {
  id: number;
  course_id: string | null;
  course_name: string | null;
  topic: string | null;
  item_id: string;
  turns: number;
  outcome: "superado" | "no_superado" | "abandonado";
  difficulty: string | null;
  misconception_tag: string | null;
  opened_at: string | null;
  closed_at: string | null;
}

export interface StudentPath {
  student_id: number;
  course_id: string;
  nodes: PathRecordNode[];
}

/** Spec 008 FR-131: a step of a student's 10.° and 11.° route, as the student's map shows it. */
export interface TeacherRouteStep {
  step_id: string;
  kind: "subtopic" | "lesson";
  unit: string;
  unit_title: string;
  title: string;
  answers: number;
  correct: number;
  state: "completed" | "current" | "available" | "blocked";
}

export interface StudentRoute {
  student_id: number;
  course_id: string;
  done: number;
  total: number;
  steps: TeacherRouteStep[];
}

/** Spec 008 FR-132: a group's route — each student's steps and, per step, who did it or is on it. */
export interface GroupRoute {
  group_id: number;
  course_id: string;
  total: number;
  students: {
    user_id: number;
    name: string;
    done: number;
    current: string | null;
    /** Spec 006 FR-133: stuck on the step they are on. */
    stuck?: boolean;
  }[];
  steps: {
    step_id: string;
    unit: string;
    unit_title: string;
    title: string;
    completed: number;
    current: number;
  }[];
}

/** Spec 006 FR-041a/b: what a set is ranked on — a course, or the courses that link each student
 * to the teacher. */
export type ConsoleBasis =
  | { kind: "course"; course_id: string; course_name: string }
  | { kind: "linked_courses" };

/** Spec 006 FR-041c: a place, with the rating and label it was ranked on. */
export interface ConsolePlace {
  user_id: number;
  rank: number | null;
  display_rating: number | null;
  rank_label: string | null;
}

/** Spec 006 FR-133: stuck on a step of the route, no answer in the window, or low accuracy. */
export interface AttentionReason {
  reason: "stuck" | "inactive" | "low_accuracy";
  step: string | null;
}

/** Spec 006 FR-041: a set's figures, computed by the server; screens render them as given. */
export interface ConsoleFigures {
  n: number;
  mean: number | null; // mean of rated students' display values; null if none
  accuracy: number | null; // percent, over students with attempts in the window
  attempts: number;
  attention: number[]; // user ids
  /** Spec 006 FR-134: why each flagged student needs attention, by user id as text. */
  attention_reasons?: Record<string, AttentionReason>;
  ranking: ConsolePlace[]; // competition ranks, pending last
  histogram: { label: string; count: number }[];
  basis: ConsoleBasis;
}

export interface ConsoleSummary extends ConsoleFigures {
  groups: Record<string, ConsoleFigures>; // by group id
}

/** Spec 006 FR-043: the last 7 days, the last 30, or the whole history. */
export type ConsoleWindow = "7" | "30" | "all";

export interface DashboardData {
  groups: Group[];
  students: StudentSummary[];
  summary: ConsoleSummary;
}

export interface TopicStat {
  topic: string;
  attempts: number;
  accuracy: number;
  avg_time: number;
}

export interface TeacherMetrics {
  total_attempts: number;
  avg_time_seconds: number;
  abandonment_rate: number;
  topic_stats: TopicStat[];
  daily_attempts: { date: string; count: number }[];
  hourly_distribution: { hour: number; count: number }[];
}

export interface PendingProcedure {
  submission_id: number;
  student_id: number;
  student_name: string;
  item_id: string;
  item_content: string | null;
  ai_score: number | null;
  /** Spec 006 FR-051: the AI's comment, shown beside its score. */
  ai_feedback?: string | null;
  status: string;
  created_at: string;
  has_image: boolean;
  /** Spec 001 FR-024g: the review being graded, sent back with the grade. */
  review_round?: number;
}

export interface GradeResult {
  submission_id: number;
  teacher_score: number;
  /** Spec 001 FR-024f: the amount applied to the rating, never the computed delta. */
  elo_delta: number;
  status: string;
  computed_delta?: number | null;
  contribution?: number | null;
  review_round?: number | null;
}

/** Spec 001 FR-024i: a procedure graded 0 automatically as a copy. */
export interface ProcedureCopy {
  submission_id: number;
  student_id: number;
  student_name: string;
  item_id: string;
  item_content: string | null;
  reviewed_at: string | null;
}

export interface AdminUser {
  id?: number;
  user_id?: number;
  username: string;
  /** Spec 004 FR-024: students only; null on accounts that have none. */
  display_name?: string | null;
  role: string;
  approved: boolean | number;
  active: boolean | number;
  education_level: string | null;
  group_name: string | null;
  /** Spec 004 FR-030: a temporary password is still pending. */
  must_change_password?: boolean;
  /** Spec 004 FR-046: last day of access (YYYY-MM-DD, inclusive, Colombian time); null = none. */
  access_until?: string | null;
  access_expired?: boolean;
  /** Spec 009 FR-013: the linked identification — the admin sees it; null when none. */
  identification?: string | null;
  /** Spec 006 OB (FR-085): set on a read-only account — the institution it observes. */
  observer_institution?: string | null;
}

/** Spec 004 FR-040: a student the admin creates one by one. */
export interface CreateStudentBody {
  username: string;
  display_name: string;
  group_id: number;
  education_level: string;
  grade?: string | null;
  access_until?: string | null;
}

/** Spec 004 E2: shown once to the admin, never stored readable. */
export interface TemporaryPassword {
  user_id: number;
  username?: string;
  temporary_password: string;
}

export interface AccountEvent {
  id: number;
  action: "password_reset" | "teacher_created" | string;
  actor_id: number;
  admin_username?: string | null;
  user_id: number;
  user_username?: string | null;
  user_role?: string | null;
  /** Spec 009 GI: for `group_institution_changed`, a JSON text with the group and the values. */
  detail?: string | null;
  created_at: string | null;
}

export interface AdminGroup {
  id: number;
  name: string;
  teacher_id: number;
  teacher_name: string;
  student_count: number;
  /** Spec 009 N26 (a): the institution and grade the group is for; null when not set. */
  course_id?: string | null;
  institution?: string | null;
  grade?: number | null;
}

/** Spec 009 GI (FR-022): the list, its count and how many groups still have no institution. */
export interface AdminGroupList {
  groups: AdminGroup[];
  count?: number;
  without_institution?: number;
}

/** Spec 009 GI (FR-019, FR-021): the stored values; the students' own grades never change. */
export interface GroupInstitutionResult {
  group_id: number;
  institution: string;
  grade: number | null;
  unchanged: boolean;
  students_with_other_grade: number;
}

/** Spec 009 GI (O-GI5 (a)): the 409's detail — the groups with the same institution and grade. */
export interface SameInstitutionConflict {
  code: "same_institution_and_grade";
  groups: { id: number; name: string; teacher: string | null }[];
}

/** Spec 009 GI (FR-024): a recorded institution, one per key, with its oldest spelling. */
export interface RecordedInstitution {
  institution: string;
  groups: number;
}

// ── Spec 009 I1: the initial import ─────────────────────────────────────────────

/** FR-001, N19: the file's columns for each field; the display name from one or two. */
export interface ImportMapping {
  identification: string;
  name: string[];
  level?: string | null;
  grade?: string | null;
  institution?: string | null;
  recovery_email?: string | null;
}

/** N20: the level and grade where not mapped, and the last day of access. */
export interface ImportBatch {
  level?: string | null;
  grade?: number | null;
  access_until?: string | null;
}

/** N21: one (institution, grade) pair of the file and its group. */
export interface ImportPair {
  institution: string | null;
  grade: number | null;
  group_id: number | null;
  suggested_group_id?: number | null;
}

export type ImportStatus = "new" | "existing" | "duplicate" | "error";
export type ImportChangeField = "group_id" | "access_until" | "recovery_email";

export interface ImportRow {
  row: number;
  status: ImportStatus;
  reasons: string[];
  identification: string | null;
  display_name: string | null;
  level: string | null;
  grade: number | null;
  group_id: number | null;
  recovery_email: string | null;
  account_id: number | null;
  changes: Partial<Record<ImportChangeField, { from: unknown; to: unknown }>>;
}

export interface ImportColumns {
  header: string[];
  examples: string[][];
  rows: number;
  suggested: Partial<ImportMapping>;
}

export interface ImportPreview {
  rows: ImportRow[];
  counts: Record<ImportStatus, number>;
  pairs: ImportPair[];
  digest: string;
}

export type ImportResult = "created" | "updated" | "unchanged" | "skipped" | "duplicate" | "error";

export interface ImportRecord {
  import_id: string;
  state: "running" | "finished" | "interrupted";
  total_rows: number;
  started_at: string | null;
  finished_at: string | null;
  counts: Record<ImportResult, number>;
  rows?: { row: number; result: ImportResult; user_id: number | null; reason: string | null }[];
}

export interface ImportChoices {
  file: File;
  mapping: ImportMapping;
  batch: ImportBatch;
  /** A null group pairs the pair with no group, even when one would be suggested. */
  pairing: { institution: string | null; grade: number | null; group_id: number | null }[];
}

function importForm({ file, mapping, batch, pairing }: ImportChoices): FormData {
  const form = new FormData();
  form.append("file", file);
  form.append("mapping", JSON.stringify(mapping));
  form.append("batch", JSON.stringify(batch));
  form.append("pairing", JSON.stringify(pairing));
  return form;
}

export interface ProblemReport {
  id: number;
  user_id: number;
  username?: string;
  description: string;
  status: string;
  created_at: string;
}

export interface AuditEntry {
  id: number;
  student_id: number;
  student_username?: string;
  old_group_id: number | null;
  old_group_name: string | null;
  new_group_id: number | null;
  new_group_name: string | null;
  admin_id: number;
  admin_username?: string;
  timestamp: string;
}

// ── Descarga de archivos (blob) ───────────────────────────────────────────────

async function _downloadBlob(path: string, filename: string): Promise<void> {
  const { useAuthStore } = await import("../stores/authStore");
  const token = useAuthStore.getState().accessToken;
  const res = await fetch(`${API_BASE}${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    credentials: "include",
  });
  if (!res.ok) throw new Error(`Error al descargar: HTTP ${res.status}`);
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

// ── API Docente ───────────────────────────────────────────────────────────────

export const teacherApi = {
  dashboard: (days: ConsoleWindow = "30") =>
    api.get<DashboardData>(`/api/teacher/dashboard?days=${days}`),

  groups: () => api.get<Group[]>("/api/teacher/groups"),

  createGroup: (course_id: string, group_name: string) =>
    api.post<Group>("/api/teacher/groups", { course_id, group_name }),

  invitations: (group_id: number) =>
    api.get<InvitationList>(`/api/teacher/groups/${group_id}/invitations`),

  createInvitations: (group_id: number, count: number) =>
    api.post<{ tokens: string[]; ttl_days: number }>(
      `/api/teacher/groups/${group_id}/invitations`,
      { count },
    ),

  revokeInvitation: (invitation_id: number) =>
    api.delete<void>(`/api/teacher/invitations/${invitation_id}`),
  /** Spec 001 FR-028x: the students of another of the teacher's groups join this one too. */
  addMembersFromGroup: (group_id: number, source_group_id: number) =>
    api.post<{ added: number; already: number; skipped: number }>(
      `/api/teacher/groups/${group_id}/members/from/${source_group_id}`,
      {},
    ),
  /** Spec 004 FR-097: a temporary password for one of the teacher's students, shown once. */
  resetStudentPassword: (student_id: number) =>
    api.post<{ user_id: number; temporary_password: string }>(
      `/api/teacher/student/${student_id}/reset-password`,
      {},
    ),

  procedures: () => api.get<PendingProcedure[]>("/api/teacher/procedures"),

  gradeProcedure: (
    submission_id: number,
    teacher_score: number,
    teacher_feedback?: string,
    review_round?: number,
  ) =>
    api.post<GradeResult>("/api/teacher/procedures/grade", {
      submission_id,
      teacher_score,
      teacher_feedback,
      review_round,
    }),

  procedureCopies: () => api.get<ProcedureCopy[]>("/api/teacher/procedures/copies"),

  /** Spec 003 L4: the student's learning path — states, answer history, outcomes. */
  studentPath: (student_id: number, course_id: string) =>
    api.get<StudentPath>(
      `/api/teacher/student/${student_id}/path/${encodeURIComponent(course_id)}`,
    ),

  /** Spec 005 FR-033: the student's closed KatIA conversations — summaries, never text. */
  studentKatiaHistory: (student_id: number) =>
    api.get<{ conversations: KatiaConversation[] }>(
      `/api/teacher/student/${student_id}/katia-history`,
    ),

  /** Spec 007 FR-070: the student's League answers, in the courses that link them to you. */
  studentLeague: (student_id: number) =>
    api.get<LeagueStats>(`/api/teacher/student/${student_id}/league`),

  /** Spec 008 FR-042: the student's results per subtopic (from the student report). */
  /** Spec 008 FR-131: 404 when the course has no 10.° and 11.° route. */
  studentRoute: (student_id: number, course_id: string) =>
    api.get<StudentRoute>(
      `/api/teacher/student/${student_id}/route/${encodeURIComponent(course_id)}`,
    ),
  /** Spec 008 FR-132: 404 when the group's course has no 10.° and 11.° route. */
  groupRoute: (group_id: number) => api.get<GroupRoute>(`/api/teacher/groups/${group_id}/route`),
  studentSubtopics: (student_id: number) =>
    api.get<{ subtopics: SubtopicResult[] }>(`/api/teacher/student/${student_id}`),
  /** Spec 005 FR-010/FR-011: the server picks provider and model from the key. */
  studentAiAnalysis: (student_id: number, api_key?: string) =>
    api.post<{ analysis: string }>(`/api/teacher/student/${student_id}/ai-analysis`, {
      api_key,
    }),

  /** Spec 006 CL (FR-092 … FR-097): the template's classification per institution and grade. */
  classification: (template_id: number) =>
    api.get<Classification>(`/api/teacher/exam-templates/${template_id}/classification`),

  /** Spec 006 FR-065: a template's open answers, by code. */
  openAnswers: (template_id: number) =>
    api.get<OpenAnswerReview[]>(`/api/teacher/exam-templates/${template_id}/open-answers`),

  /** Spec 006 FR-066: the teacher's grade, with its reason, recorded. */
  gradeOpenAnswer: (answer_id: number, grade: OpenGrade, reason: string) =>
    api.put<{ id: number; grade: OpenGrade; manual: boolean }>(
      `/api/teacher/open-answers/${answer_id}/grade`,
      { grade, reason },
    ),

  /** Spec 006 FR-065: a procedure's photo as an object URL. */
  openAnswerPhoto: async (answer_id: number): Promise<string> => {
    const { useAuthStore } = await import("../stores/authStore");
    const token = useAuthStore.getState().accessToken;
    const r = await fetch(`${API_BASE}/api/teacher/open-answers/${answer_id}/photo`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      credentials: "include",
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return URL.createObjectURL(await r.blob());
  },

  /** The submitted file as an object URL with its type: a photo, or a PDF as uploaded. */
  procedureImage: async (submission_id: number): Promise<{ url: string; type: string }> => {
    const { useAuthStore } = await import("../stores/authStore");
    const token = useAuthStore.getState().accessToken;
    const r = await fetch(`${API_BASE}/api/teacher/procedures/${submission_id}/image`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      credentials: "include",
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const blob = await r.blob();
    return { url: URL.createObjectURL(blob), type: blob.type };
  },

  metrics: (days: ConsoleWindow = "30") =>
    api.get<TeacherMetrics>(`/api/teacher/metrics?days=${days}`),

  downloadCsv: () => _downloadBlob("/api/teacher/export/csv", "levelup_intentos.csv"),

  downloadXlsx: () => _downloadBlob("/api/teacher/export/xlsx", "levelup_datos_completos.xlsx"),

  /** Spec 006 TB (FR-107, FR-108): the final's board while the finalists answer. */
  boardLive: (templates: string) =>
    api.get<BoardLive>(`/api/teacher/board/live?templates=${encodeURIComponent(templates)}`),

  /** Spec 006 TB (FR-109 … FR-111): the podium and the main prize, once every grade is decided. */
  boardAwards: (templates: string, criterion: BoardCriterion) =>
    api.get<BoardAwards>(
      `/api/teacher/board/awards?templates=${encodeURIComponent(templates)}&criterion=${criterion}`,
    ),

  /** Spec 007 EX (FR-080): the teacher's League exhibitions, the latest first. */
  exhibitions: () => api.get<{ exhibitions: LeagueExhibition[] }>("/api/teacher/league/exhibitions"),

  /** Spec 007 EX (FR-080): opens a subject's exhibition for some minutes. */
  openExhibition: (body: { course_id: string; minutes: number; title: string }) =>
    api.post<LeagueExhibition>("/api/teacher/league/exhibitions", body),

  /** Spec 007 EX (FR-080): ends an open exhibition now. */
  closeExhibition: (id: number) => api.delete<void>(`/api/teacher/league/exhibitions/${id}`),

  /** Spec 006 IF (FR-106): the institutions of the teacher's groups. */
  institutions: () => api.get<{ institutions: string[] }>("/api/teacher/institutions"),

  /** Spec 006 IF (FR-106): an institution's report as a PDF or an Excel sheet. */
  downloadInstitutionReport: (institution: string, format: RecordFormat) =>
    _downloadBlob(
      `/api/teacher/institution-report?institution=${encodeURIComponent(institution)}&format=${format}`,
      `informe.${format}`,
    ),

  /** Spec 006 AC (FR-099): a template's record — a PDF to sign or an Excel sheet. */
  downloadRecord: (template_id: number, format: RecordFormat) =>
    _downloadBlob(
      `/api/teacher/exam-templates/${template_id}/record?format=${format}`,
      `acta-${template_id}.${format}`,
    ),

  // ── Sprint C: plantillas de examen del docente ───────────────────────────
  allCourses: () =>
    api.get<{ id: string; name: string; block: string; bank_only?: boolean }[]>("/api/teacher/courses"),

  examTemplates: (course_id?: string, include_archived = false) => {
    const qs = new URLSearchParams();
    if (course_id) qs.set("course_id", course_id);
    if (include_archived) qs.set("include_archived", "true");
    return api.get<ExamTemplate[]>(
      `/api/teacher/exam-templates${qs.toString() ? "?" + qs.toString() : ""}`,
    );
  },

  createExamTemplate: (input: {
    course_id: string;
    title: string;
    time_limit_min: number;
    item_ids: string[];
    open_questions?: OpenQuestionInput[];
    max_attempts?: number;
    practice?: boolean;
    open_weight?: number;
    draw_count?: number;
    /** Spec 006 CL: how many of each institution and grade go on, ties, previous phase. */
    quota?: number;
    tie_rule?: TieRule;
    previous_template_id?: number | null;
  }) => api.post<ExamTemplate>("/api/teacher/exam-templates", input),

  updateExamTemplate: (
    id: number,
    patch: {
      title?: string;
      time_limit_min?: number;
      item_ids?: string[];
      open_questions?: OpenQuestionInput[];
      max_attempts?: number;
      practice?: boolean;
      open_weight?: number;
      draw_count?: number;
      /** Spec 006 CL: how many of each institution and grade go on, ties, previous phase. */
      quota?: number;
      tie_rule?: TieRule;
      previous_template_id?: number | null;
    },
  ) => api.patch<ExamTemplate>(`/api/teacher/exam-templates/${id}`, patch),

  archiveExamTemplate: (id: number) =>
    api.delete<void>(`/api/teacher/exam-templates/${id}`),

  /** Spec 006 OR (FR-112): the teachers who may co-organise a template. */
  colleagues: () => api.get<Colleague[]>("/api/teacher/colleagues"),

  /** Spec 006 OR (FR-113): a template's co-organisers. */
  templateOrganizers: (id: number) =>
    api.get<TemplateOrganizer[]>(`/api/teacher/exam-templates/${id}/organizers`),

  /** Spec 006 OR (FR-112): the author adds colleagues to one or several templates. */
  addOrganizers: (template_ids: number[], teacher_ids: number[]) =>
    api.post<{ added: number }>("/api/teacher/exam-templates/organizers", {
      template_ids,
      teacher_ids,
    }),

  /** Spec 006 OR (FR-112): the author removes a co-organiser, or a co-organiser leaves. */
  removeOrganizer: (id: number, teacher_id: number) =>
    api.delete<void>(`/api/teacher/exam-templates/${id}/organizers/${teacher_id}`),

  /** Spec 006 PA (FR-117): the template's finalists and their sheets on paper. */
  paperOverview: (id: number) =>
    api.get<PaperOverview>(`/api/teacher/exam-templates/${id}/paper`),

  /** Spec 006 PA (FR-117): one sheet per chosen finalist. */
  prepareSheets: (id: number, student_ids: number[]) =>
    api.post<PreparedSheets>(`/api/teacher/exam-templates/${id}/paper/sheets`, { student_ids }),

  /** Spec 006 PA (FR-118): the sheets to print. */
  printSheets: (id: number, sessions: string[]) =>
    api.get<PrintedSheets>(
      `/api/teacher/exam-templates/${id}/paper/print?sessions=${encodeURIComponent(sessions.join(","))}`,
    ),

  /** Spec 006 PA (FR-120, FR-121): one sheet, to capture or to correct. */
  paperSheet: (session_id: string) =>
    api.get<PaperSheetDetail>(`/api/teacher/paper-sheets/${session_id}`),

  /** Spec 006 PA (FR-120): the photo of a procedure's page. */
  paperPhoto: (session_id: string, question_id: number, file: File) => {
    const form = new FormData();
    form.append("question_id", String(question_id));
    form.append("file", file);
    return api.postForm<{ question_id: number }>(
      `/api/teacher/paper-sheets/${session_id}/photo`,
      form,
    );
  },

  /** Spec 006 PA (FR-120): the sheet captured. */
  captureSheet: (session_id: string, body: PaperCapture) =>
    api.post<PaperGrade>(`/api/teacher/paper-sheets/${session_id}/capture`, body),

  /** Spec 006 PA (FR-121): a captured sheet corrected, with a reason. */
  correctSheet: (session_id: string, body: PaperCorrection) =>
    api.post<PaperGrade>(`/api/teacher/paper-sheets/${session_id}/correction`, body),

  /** Spec 006 FR-031: a copy, unassigned and unlocked, of a template already taken. */
  duplicateExamTemplate: (id: number) =>
    api.post<ExamTemplate>(`/api/teacher/exam-templates/${id}/duplicate`, {}),

  itemsCatalog: (course_id: string) =>
    api.get<ItemCatalogEntry[]>(
      `/api/teacher/items?course_id=${encodeURIComponent(course_id)}`,
    ),

  // ── Asignación de plantillas a grupos + ventana de tiempo ──────────────
  listAssignments: (template_id: number) =>
    api.get<ExamAssignment[]>(`/api/teacher/exam-templates/${template_id}/assignments`),

  createAssignments: (
    template_id: number,
    body: { group_ids: number[]; starts_at?: string | null; ends_at?: string | null },
  ) =>
    api.post<ExamAssignment[]>(
      `/api/teacher/exam-templates/${template_id}/assignments`,
      body,
    ),

  deleteAssignment: (template_id: number, assignment_id: number) =>
    api.delete<void>(
      `/api/teacher/exam-templates/${template_id}/assignments/${assignment_id}`,
    ),

  examResults: (template_id: number) =>
    api.get<ExamResults>(`/api/teacher/exam-templates/${template_id}/results`),
};

export interface ExamQuestionStat {
  item_id: string;
  content: string;
  topic: string | null;
  total: number;
  correct: number;
  accuracy: number;
  /** Spec 006 FR-033: how many students chose each wrong option. */
  choices?: Record<string, number>;
}
export interface ExamTopicStat {
  topic: string;
  total: number;
  correct: number;
  accuracy: number;
}
/** Spec 006 FR-033, IN (FR-070): the attempt that counts for one student. */
export interface ExamStudentResult {
  user_id: number;
  name: string;
  submitted_at: string;
  correct: number;
  total: number;
  score_pct: number;
  /** Spec 006 IN (FR-072): the attempt's grade, weighted; pending while a procedure waits. */
  grade?: number;
  grade_pending?: boolean;
  attempts?: number;
  answers: { item_id: string; is_correct: boolean; selected_option: string | null }[];
}

export interface ExamResults {
  title: string;
  max_attempts?: number;
  practice?: boolean;
  open_weight?: number;
  students?: ExamStudentResult[];
  n_sessions: number;
  n_students: number;
  avg_score: number;
  questions: ExamQuestionStat[];
  topics: ExamTopicStat[];
  best_question: ExamQuestionStat | null;
  worst_question: ExamQuestionStat | null;
  reinforce_topic: ExamTopicStat | null;
}

export interface ExamAssignment {
  id: number;
  template_id: number;
  group_id: number;
  group_name: string;
  starts_at: string | null;
  ends_at: string | null;
  created_at: string;
}

export interface ExamTemplate {
  id: number;
  teacher_id: number;
  course_id: string;
  title: string;
  time_limit_min: number;
  item_ids: string[];
  archived: boolean;
  created_at: string;
  /** Spec 006: false = a draft no student sees (FR-030); true = items locked (FR-031). */
  assigned?: boolean;
  locked?: boolean;
  /** Spec 006 FR-060: the open questions, with the reference solution only the teacher sees. */
  open_questions?: OpenQuestionStored[];
  /** Spec 006 IN: attempts (0 = unlimited), practice test, weight (%) of the open questions. */
  max_attempts?: number;
  practice?: boolean;
  open_weight?: number;
  /** Spec 006 SO: multiple-choice items each attempt draws from the template (0 = all). */
  draw_count?: number;
  /** Spec 006 CL: quota per institution and grade (0 = a ranking), tie rule, previous phase. */
  quota?: number;
  tie_rule?: TieRule;
  previous_template_id?: number | null;
  /** Spec 006 OR: "organizer" for a template the teacher co-organises, by `author_name`. */
  role?: "author" | "organizer";
  author_name?: string | null;
}

/** Spec 006 OR: a teacher, as colleagues see them. */
export interface Colleague {
  teacher_id: number;
  name: string;
}

export interface TemplateOrganizer extends Colleague {
  added_at: string;
}

/** Spec 006 TB: the main prize's criterion — option A or option B of the project. */
export type BoardCriterion = "percentage" | "standardized";

/** Spec 006 PA: what a sheet would do for a finalist — a new one, continue the running attempt
 * on paper, the one already waiting — or that no attempt is left. */
export type PaperState = "available" | "online" | "sheet" | "done";

export interface PaperLogEntry {
  kind: "capture" | "correction";
  by: string;
  at: string;
  reason: string | null;
}

export interface PaperFinalist {
  user_id: number;
  name: string;
  institution: string;
  code: string;
  state: PaperState;
  attempts_used: number;
  sheets: { session_id: string; captured: boolean; printed_at: string | null; log: PaperLogEntry[] }[];
}

export interface PaperOverview {
  template_id: number;
  title: string;
  time_limit_min: number;
  finalists: PaperFinalist[];
}

export interface PreparedSheets {
  sheets: { user_id: number; session_id: string; made: "new" | "continued" | "existing" }[];
  refused: { user_id: number; name: string | null; reason: string }[];
}

export interface PaperSheet {
  session_id: string;
  user_id: number;
  name: string;
  institution: string;
  code: string;
  captured: boolean;
  items: { number: number; item_id: string; content: string; image_url: string | null; image_size?: "small" | "medium" | "wide" | null; options: string[] }[];
  short_questions: { id: number; statement: string }[];
  procedures: { id: number; statement: string; code: string; has_photo: boolean }[];
}

export interface PrintedSheets {
  template_id: number;
  title: string;
  time_limit_min: number;
  sheets: PaperSheet[];
}

export interface PaperSheetDetail extends PaperSheet {
  title: string;
  prefill: { items: Record<string, string | null>; open: Record<string, string> };
  prefill_source: "phone" | "capture" | null;
}

export interface PaperCapture {
  answers: { item_id: string; selected_option: string | null }[];
  open_answers: { question_id: number; text: string }[];
  blank_procedures: number[];
}

export interface PaperCorrection {
  answers: { item_id: string; selected_option: string | null }[];
  open_answers: { question_id: number; text: string }[];
  reason: string;
}

export interface PaperGrade {
  correct_count: number;
  total_questions: number;
  score_pct: number;
  open_pending?: number;
}

export interface BoardLive {
  generated_at: string;
  tests: {
    template_id: number;
    title: string;
    weights: { multiple_choice: number; open: number; open_kinds: string[] };
  }[];
  institutions: {
    institution: string;
    finalists: {
      code: string;
      template_id: number;
      right: number;
      answered: number;
      total: number;
      status: "not_started" | "answering" | "submitted" | "paper";
    }[];
  }[];
}

export interface BoardPlace {
  name: string;
  institution: string;
  grade: number | null;
}

export interface BoardAwards {
  ready: boolean;
  pending: number;
  criterion: BoardCriterion;
  grades: {
    template_id: number;
    title: string;
    level: number | null;
    podium: (BoardPlace & { position: number; tied: boolean })[];
  }[];
  prize: (BoardPlace & { score: number; title: string })[];
}

/** Spec 007 EX: a subject's League exhibition. */
export interface LeagueExhibition {
  id: number;
  course_id: string;
  teacher_id: number;
  title: string;
  starts_at: string;
  ends_at: string;
  open: boolean;
}

/** Spec 006 AC: a record's file. */
export type RecordFormat = "pdf" | "xlsx";

export interface AdminExamTemplate {
  id: number;
  title: string;
  course_id: string;
  teacher: string | null;
  created_at: string;
}

/** Spec 006 CL: `all` — every student tied at the cut goes on; `break` — the tie-breaks. */
export type TieRule = "all" | "break";

export type ClassificationStatus = "qualifies" | "out" | "tied" | "absent" | "ranked";

export interface ClassificationRow {
  user_id: number;
  name: string;
  grade: number | null;
  pending: boolean;
  open_score: number | null;
  top_score: number | null;
  previous: number | null;
  attempts: number;
  rank: number | null;
  status: ClassificationStatus;
  /** Spec 006 PA: the attempt that counts came from paper; a sheet still waits for capture. */
  paper?: boolean;
  paper_waiting?: boolean;
  paper_corrections?: number;
}

export interface ClassificationBlock {
  institution: string;
  level: number | null;
  closed: boolean;
  unresolved: boolean;
  rows: ClassificationRow[];
}

export interface Classification {
  template_id: number;
  title: string;
  practice: boolean;
  quota: number;
  tie_rule: TieRule;
  previous_template_id: number | null;
  blocks: ClassificationBlock[];
}

export interface OpenQuestionInput {
  kind: "short" | "procedure";
  statement: string;
  accepted_answers: string[];
  reference_solution: string;
}

export interface OpenQuestionStored extends OpenQuestionInput {
  id: number;
}

/** Spec 006 FR-065, FR-066: a short answer's grade, or a procedure's four levels 0–3. */
export type OpenGrade =
  | { correct: boolean }
  | { comprension: number; estrategia: number; ejecucion: number; justificacion: number };

export interface OpenGradeChange {
  changed_at: string;
  grade_before: OpenGrade | null;
  grade_after: OpenGrade;
  reason: string;
}

/** Spec 006 FR-065: an open answer as the template's teacher reviews it — by code, never by name. */
export interface OpenAnswerReview {
  id: number;
  code: string;
  question_id: number;
  position: number;
  kind: "short" | "procedure";
  statement: string;
  accepted_answers: string[];
  reference_solution: string;
  answer_text: string;
  has_photo: boolean;
  /** Spec 006 CO: the codes of other answers of the template sent with the same photo. */
  same_photo_as?: string[];
  auto_correct: boolean | null;
  ai_status: string;
  ai_levels: Record<string, number> | null;
  ai_feedback: string | null;
  grade: OpenGrade | null;
  manual: boolean;
  changes: OpenGradeChange[];
}

export interface ItemCatalogEntry {
  id: string;
  content: string;
  difficulty: number;
  topic: string;
  tags: string[];
  /** Spec 008 FR-172: written by the teacher who reads the catalogue. */
  own?: boolean;
  /** Solo de las preguntas propias. */
  image_url?: string | null;
}

/** Spec 008 IM: one question of the committee's file, as reviewed. */
export interface ItemImportRow {
  index: number;
  id?: string;
  grade?: string;
  topic?: string;
  course: string | null;
  result: "create" | "exists" | "error";
  message: string | null;
}

export interface ItemImportResult {
  rows: ItemImportRow[];
  counts: { create: number; exists: number; error: number };
  unused_images: string[];
  stored: number | null;
}

export interface ImportedItem {
  id: string;
  course_id: string;
  course: string;
  topic: string;
  content: string;
  difficulty: number;
  image_url: string | null;
  imported_at: string;
  retired: boolean;
}

// ── API Admin ─────────────────────────────────────────────────────────────────

export const adminApi = {
  users: () => api.get<{ users: AdminUser[] }>("/api/admin/users"),

  pendingTeachers: () => api.get<{ teachers: AdminUser[] }>("/api/admin/teachers/pending"),

  approveTeacher: (user_id: number, action: "approve" | "reject") =>
    api.post<{ message: string }>("/api/admin/teachers/approve", { user_id, action }),

  deactivate: (user_id: number) =>
    api.patch<void>(`/api/admin/users/${user_id}/deactivate`),

  reactivate: (user_id: number) =>
    api.patch<void>(`/api/admin/users/${user_id}/reactivate`),

  changeGroup: (student_id: number, new_group_id: number | null) =>
    api.patch<void>("/api/admin/students/group", { student_id, new_group_id }),

  allGroups: () => api.get<AdminGroupList>("/api/admin/groups"),

  /** Spec 009 GI (FR-022): only the groups without institution, with their count. */
  groupsWithoutInstitution: () =>
    api.get<AdminGroupList>("/api/admin/groups?without_institution=true"),

  /** Spec 009 GI (FR-019, O-GI5): a 409 names the groups with the same institution and grade. */
  setGroupInstitution: (
    group_id: number,
    body: { institution: string; grade: number | null; confirm_same: boolean },
  ) => api.put<GroupInstitutionResult>(`/api/admin/groups/${group_id}/institution`, body),

  /** Spec 009 GI (FR-024): the recorded institutions, for the form's suggestions. */
  institutions: () => api.get<{ institutions: RecordedInstitution[] }>("/api/admin/institutions"),

  deleteGroup: (group_id: number) => api.delete<void>(`/api/admin/groups/${group_id}`),

  reports: () => api.get<{ reports: ProblemReport[] }>("/api/admin/reports"),

  resolveReport: (report_id: number) =>
    api.patch<void>(`/api/admin/reports/${report_id}/resolve`),

  audit: (limit: number = 100) =>
    api.get<{ entries: AuditEntry[] }>(`/api/admin/audit?limit=${limit}`),

  // Spec 004 E2 (FR-029, FR-031)
  resetPassword: (user_id: number) =>
    api.post<TemporaryPassword>(`/api/admin/users/${user_id}/reset-password`),

  /** Spec 006 AC (FR-102): every template not archived, to pick a record. */
  examTemplates: () =>
    api.get<{ templates: AdminExamTemplate[] }>("/api/admin/exam-templates"),

  /** Spec 006 AC (FR-102): the record with each student's identification — the admin's alone. */
  downloadRecord: (template_id: number, format: RecordFormat) =>
    _downloadBlob(
      `/api/admin/exam-templates/${template_id}/record?format=${format}`,
      `acta-${template_id}.${format}`,
    ),

  createTeacher: (body: { username: string; email?: string }) =>
    api.post<TemporaryPassword>("/api/admin/teachers", body),

  /** Spec 006 OB (FR-085): a read-only account of an institution; the password comes back once. */
  createObserver: (body: { username: string; institution: string }) =>
    api.post<TemporaryPassword & { institution: string }>("/api/admin/observers", body),

  /** Spec 004 FR-040: the temporary password comes back once. */
  createStudent: (body: CreateStudentBody) =>
    api.post<TemporaryPassword>("/api/admin/students", body),

  /** Spec 004 FR-050: set, change, extend or remove (null) an account's last day of access. */
  setAccessUntil: (user_id: number, access_until: string | null) =>
    api.put<{ user_id: number; access_until: string | null; access_expired: boolean }>(
      `/api/admin/users/${user_id}/access-until`,
      { access_until }
    ),

  /** Spec 004 FR-025: the admin corrects any student's display name. */
  setDisplayName: (user_id: number, display_name: string) =>
    api.put<{ user_id: number; display_name: string }>(
      `/api/admin/users/${user_id}/display-name`,
      { display_name }
    ),

  accountAudit: (limit: number = 100) =>
    api.get<{ events: AccountEvent[] }>(`/api/admin/account-audit?limit=${limit}`),

  // Spec 009 I1 — the initial import. The file goes again with the confirmation (FR-003).
  importColumns: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api.postForm<ImportColumns>("/api/admin/imports/columns", form);
  },

  importPreview: (choices: ImportChoices) =>
    api.postForm<ImportPreview>("/api/admin/imports/preview", importForm(choices)),

  importConfirm: (
    choices: ImportChoices,
    digest: string,
    confirm: { row: number; changes: ImportChangeField[] }[]
  ) => {
    const form = importForm(choices);
    form.append("digest", digest);
    form.append("confirm", JSON.stringify(confirm));
    return api.postForm<{ import_id: string; state: string; retry: boolean }>(
      "/api/admin/imports",
      form
    );
  },

  getImport: (import_id: string) => api.get<ImportRecord>(`/api/admin/imports/${import_id}`),

  imports: () => api.get<{ imports: ImportRecord[] }>("/api/admin/imports"),

  /** FR-007: links an identification to a student account without one. */
  linkIdentification: (user_id: number, identification: string) =>
    api.put<{ user_id: number; identification: string }>(
      `/api/admin/users/${user_id}/identification`,
      { identification }
    ),

  /** Spec 008 IM (FR-050 … FR-053): reviews the committee's file, or imports it with `apply`. */
  importItems: (file: File, images: File[], apply: boolean) => {
    const form = new FormData();
    form.append("file", file);
    for (const image of images) form.append("images", image);
    form.append("apply", apply ? "true" : "false");
    return api.postForm<ItemImportResult>("/api/admin/items/import", form);
  },

  /** Spec 008 IM (FR-055): every imported question, never its correct option. */
  importedItems: () => api.get<{ items: ImportedItem[] }>("/api/admin/items/imported"),

  setImportedItemRetired: (item_id: string, retired: boolean) =>
    api.put<void>(`/api/admin/items/imported/${encodeURIComponent(item_id)}/retired`, { retired }),

  /** FR-017: removes a link made by mistake; the username and password stay. */
  unlinkIdentification: (user_id: number) =>
    api.delete<void>(`/api/admin/users/${user_id}/identification`),

  /** N25: the catalogue's courses, for a teacher's group. */
  courses: () =>
    api.get<{ courses: { id: string; name: string; block: string | null }[] }>(
      "/api/admin/courses"
    ),

  /** N25, N26 (a): a group owned by a teacher, for an institution and grade. */
  createGroupForTeacher: (
    teacher_id: number,
    body: { name: string; course_id: string | null; institution: string | null; grade: number | null }
  ) => api.post<{ group_id: number; name: string }>(`/api/admin/teachers/${teacher_id}/groups`, body),

  /** Spec 009 GB: one group per institution × grade for a teacher — the plan, then the groups. */
  createGroupsBatch: (
    teacher_id: number,
    body: { institutions: string[]; grades: number[]; olympiad: boolean; dry_run: boolean }
  ) => api.post<GroupBatchReply>(`/api/admin/teachers/${teacher_id}/groups/batch`, body),
  // Spec 009 EA (FR-028 … FR-031): one last day of access for whole institutions.
  accessUntilBatch: (body: {
    institutions: string[];
    access_until: string;
    include_observers: boolean;
    dry_run: boolean;
    digest?: string;
  }) => api.post<AccessBatchReply>("/api/admin/access-until/batch", body),
};

export interface AccessBatchInstitution {
  institution: string;
  students: number;
  observers: number;
  test_users: number;
  change: number;
  kept: number;
}

export interface AccessBatchReply {
  dry_run: boolean;
  access_until: string;
  institutions: AccessBatchInstitution[];
  change: number;
  kept: number;
  digest: string;
  changed?: number;
}

export interface GroupBatchRow {
  institution: string;
  grade: number;
  name: string;
  course_id: string | null;
  action: "create" | "exists";
  result?: "created" | "exists" | "error";
  message?: string | null;
}

export interface GroupBatchReply {
  dry_run: boolean;
  rows: GroupBatchRow[];
  to_create?: number;
  created?: number;
}
