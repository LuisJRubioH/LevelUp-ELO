/**
 * pages/Student/Exam.tsx
 * =======================
 * Modo examen cronometrado: configuración → N preguntas → timer → resultados.
 * Sin KatIA ni feedback inmediato. El examen no mueve el rating (spec 001).
 * El reloj del examen es el de pared: el navegador frena los temporizadores en una pestaña de
 * fondo, y el servidor cierra la sesión a su propia hora.
 */

import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi } from "../../api/student";
import { api, ApiError } from "../../api/client";
import { QuestionImage } from "../../components/Question/QuestionImage";
import { MathText } from "../../components/Math/MathContent";
import { displayFractions } from "../../components/Math/displayFractions";
import { PageHeader } from "../../components/ui/PageHeader";
import "./StudentContent.css";
import { Icon } from "../../components/ui/Icon";

// ── Tipos ─────────────────────────────────────────────────────────────────────

interface ExamItem {
  id: string;
  content: string;
  difficulty: number;
  topic: string;
  options: string[];
  image_url?: string;
}

/** Spec 006 FR-061: an open question as the student sees it — its statement and kind, never an
 * accepted answer or a reference solution; on a resume, whether its photo is in. */
interface OpenQuestion {
  id: number;
  statement: string;
  kind: "short" | "procedure";
  has_photo?: boolean;
  /** Spec 006 CO: the code the student writes on the sheet, and nothing else. */
  code?: string | null;
}

const SHORT_MAX = 200;

interface ExamResult {
  item_id: string;
  /** Spec 006 FR-024: false for an item removed from the bank after the start. */
  graded?: boolean;
  is_correct: boolean;
  selected_option: string;
  elo_delta: number;
}

type ExamPhase = "setup" | "loading" | "answering" | "submitting" | "results" | "error";

// ── Persistencia de borrador (sobrevive recarga si falla el submit) ──────────

const DRAFT_KEY = "levelup-exam-draft";
const DRAFT_MAX_AGE_MS = 6 * 60 * 60 * 1000; // 6 horas

interface ExamDraft {
  sessionId: string;
  courseId: string;
  courseName: string;
  nQuestions: number;
  timeLimitMin: number;
  templateId: number | null;
  items: ExamItem[];
  answers: Record<string, string>;
  itemTimes: Record<string, number>;
  startedAt: number; // ms epoch al recibir items del backend
  timeLimitSeconds: number; // tiempo total inicial
  savedAt: number;
  // Spec 006 FR-062: the open questions and what was typed; absent in older drafts.
  openQuestions?: OpenQuestion[];
  openAnswers?: Record<string, string>;
  photos?: Record<string, boolean>;
}

function readDraft(): ExamDraft | null {
  try {
    const raw = localStorage.getItem(DRAFT_KEY);
    if (!raw) return null;
    const d = JSON.parse(raw) as ExamDraft;
    if (
      !d ||
      typeof d !== "object" ||
      typeof d.sessionId !== "string" ||
      !d.sessionId ||
      !Array.isArray(d.items)
    )
      return null;
    if (Date.now() - d.savedAt > DRAFT_MAX_AGE_MS) {
      localStorage.removeItem(DRAFT_KEY);
      return null;
    }
    return d;
  } catch {
    return null;
  }
}

function writeDraft(d: ExamDraft) {
  try {
    localStorage.setItem(DRAFT_KEY, JSON.stringify({ ...d, savedAt: Date.now() }));
  } catch {
    // QuotaExceeded u otro — silencioso, el examen puede continuar igual
  }
}

function clearDraft() {
  try {
    localStorage.removeItem(DRAFT_KEY);
  } catch {
    /* noop */
  }
}

// ── Helpers ───────────────────────────────────────────────────────────────────

function formatTime(seconds: number) {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m}:${s.toString().padStart(2, "0")}`;
}

// ── Intentos de una prueba (spec 006 IN) ──────────────────────────────────────

/** «Simulacro», «2 intentos restantes» or nothing for a test taken once. */
function attemptsNote(
  tpl: { max_attempts?: number; attempts_left?: number | null; practice?: boolean },
  t: (key: string, options?: Record<string, unknown>) => string,
): string {
  if (tpl.practice) return t("exam.practiceTest");
  if ((tpl.max_attempts ?? 1) <= 1) return "";
  if (tpl.attempts_left === null || tpl.attempts_left === undefined) return t("exam.attemptsUnlimited");
  return t("exam.attemptsLeft", { count: tpl.attempts_left });
}

// ── Preguntas abiertas ya calificadas (spec 006 FR-066) ───────────────────────

/** The student's own open answers: the grade that counts and, for each grade a teacher set by
 *  hand, when and why — never who. */
function OpenReview() {
  const { t } = useTranslation();
  const { data: templates = [] } = useQuery({
    queryKey: ["exam-open-results"],
    queryFn: () => studentApi.examOpenResults(),
  });
  if (!Array.isArray(templates) || templates.length === 0) return null;
  return (
    <section aria-label={t("exam.openReviewTitle")} className="mb-6">
      <h2 className="text-xs text-slate-400 mb-1">{t("exam.openReviewTitle")}</h2>
      <p className="text-xs text-slate-500 mb-2">{t("exam.openReviewIntro")}</p>
      <div className="space-y-3">
        {templates.map((tpl) => (
          <article
            key={tpl.template_id}
            className="rounded-lg border border-slate-700 bg-slate-800/60 px-3 py-2"
          >
            <h3 className="text-sm font-medium text-slate-200 mb-1.5">{tpl.title}</h3>
            <ol className="space-y-2">
              {tpl.questions.map((q) => {
                const grade =
                  q.status === "pending"
                    ? t("exam.openPending")
                    : q.kind === "short"
                      ? q.points
                        ? t("exam.openRight")
                        : t("exam.openWrong")
                      : t("exam.openPoints", { points: q.points, max: q.max });
                return (
                  <li key={q.position} className="text-xs text-slate-300">
                    <div className="flex justify-between gap-2">
                      <span className="text-slate-500">
                        {q.position + 1}.{" "}
                        {q.kind === "short" ? t("exam.openKindShort") : t("exam.openKindProcedure")}
                      </span>
                      <span
                        className={
                          q.status === "pending" ? "text-amber-300" : "text-slate-100 font-medium"
                        }
                      >
                        {grade}
                      </span>
                    </div>
                    <div className="text-slate-400 mt-0.5">
                      <MathText text={q.statement} />
                    </div>
                    {q.kind === "short" ? (
                      <p className="text-slate-400">
                        {t("exam.openYourAnswer", { text: q.answer_text || t("exam.openBlank") })}
                      </p>
                    ) : (
                      !q.has_photo && <p className="text-slate-500">{t("exam.openNoPhoto")}</p>
                    )}
                    {q.changes.length > 0 && (
                      <div className="mt-1 border-l-2 border-amber-500/50 pl-2">
                        <p className="text-amber-200">{t("exam.openManual")}</p>
                        <ul>
                          {q.changes.map((c, i) => (
                            <li key={i} className="text-slate-400">
                              {t("exam.openChange", {
                                date: String(c.changed_at).slice(0, 16).replace("T", " "),
                                reason: c.reason,
                              })}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </li>
                );
              })}
            </ol>
          </article>
        ))}
      </div>
    </section>
  );
}

// ── Pantalla de configuración ─────────────────────────────────────────────────

function ExamSetup({
  onStart,
  onResume,
}: {
  onStart: (
    courseId: string,
    courseName: string,
    n: number,
    t: number,
    templateId?: number,
  ) => void;
  onResume: (draft: ExamDraft) => void;
}) {
  const { t } = useTranslation();
  const [selectedCourse, setSelectedCourse] = useState("");
  const [nQuestions, setNQuestions] = useState(10);
  const [timeLimitMin, setTimeLimitMin] = useState(20);
  const [mode, setMode] = useState<"standard" | "template">("standard");
  const [selectedTemplate, setSelectedTemplate] = useState<number | null>(null);
  const [pendingDraft, setPendingDraft] = useState<ExamDraft | null>(() => readDraft());
  // When this screen opened: the pending draft's "saved N minutes ago" counts from here.
  const [openedAt] = useState(() => Date.now());

  const { data: courses = [], isLoading } = useQuery({
    queryKey: ["courses"],
    queryFn: () => studentApi.courses(),
  });

  const { data: templates = [], isLoading: loadingTemplates } = useQuery({
    queryKey: ["exam-templates", selectedCourse],
    queryFn: () => studentApi.examTemplates(selectedCourse),
    enabled: !!selectedCourse,
  });

  // Spec 006 FR-022: the exams assigned to the student and not yet submitted.
  const { data: assigned = [] } = useQuery({
    queryKey: ["exam-pending"],
    queryFn: () => studentApi.examPending(),
  });

  const enrolled = courses.filter((c) => c.enrolled);
  const activeTemplate = templates.find((t) => t.id === selectedTemplate) ?? null;

  return (
    <div className="max-w-md mx-auto py-10 px-4">
      <PageHeader eyebrow={t("exam.eyebrow")} title={t("exam.title")} />
      <p className="sp-subtitle">
        {t("exam.description")}{" "}
        <span className="text-amber-400">{t("exam.noEloWarning")}</span>
        {t("exam.noEloExplain")}
      </p>

      {pendingDraft && (
        <div
          role="alert"
          className="mb-6 border border-amber-500/40 bg-amber-500/10 rounded-xl p-4"
        >
          <p className="text-sm font-medium text-amber-200">
            {t("exam.pendingTitle")}
          </p>
          <p className="text-xs text-amber-300/80 mt-1 mb-3">
            {(() => {
              const mins = Math.max(
                0,
                Math.round((openedAt - pendingDraft.savedAt) / 60000),
              );
              const time = mins === 0 ? t("exam.timeNow") : t("exam.timeAgo", { mins });
              return t("exam.pendingMeta", {
                course: pendingDraft.courseName,
                answered: Object.keys(pendingDraft.answers).length,
                total: pendingDraft.items.length,
                time,
              });
            })()}
          </p>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => onResume(pendingDraft)}
              className="flex-1 bg-amber-500 hover:bg-amber-400 text-slate-900 font-medium text-xs py-2 rounded-lg transition-colors"
            >
              {t("exam.resume")}
            </button>
            <button
              type="button"
              onClick={() => {
                // Spec 006 FR-141: a saved exam is thrown away only once the student says so.
                if (!confirm(t("exam.discardConfirm"))) return;
                clearDraft();
                setPendingDraft(null);
              }}
              className="px-3 text-xs text-amber-300/70 hover:text-amber-200 transition-colors"
            >
              {t("exam.discard")}
            </button>
          </div>
        </div>
      )}

      {assigned.length > 0 && (
        <section aria-label={t("exam.assignedTitle")} className="mb-6">
          <h2 className="text-xs text-slate-400 mb-2">{t("exam.assignedTitle")}</h2>
          <ul className="space-y-1.5">
            {assigned.map((a) => (
              <li key={a.template_id}>
                <button
                  type="button"
                  onClick={() => {
                    setSelectedCourse(a.course_id);
                    setMode("template");
                    setSelectedTemplate(a.template_id);
                  }}
                  className={[
                    "w-full text-left rounded-lg border px-3 py-2 text-sm transition-colors",
                    selectedTemplate === a.template_id
                      ? "border-violet-500 bg-violet-600/15 text-slate-100"
                      : "border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700",
                  ].join(" ")}
                >
                  <span className="font-medium">{a.title}</span>
                  <span className="block text-xs text-slate-500">
                    {a.course_name} · {a.time_limit_min} {t("exam.minutes")}
                    {attemptsNote(a, t) && <> · {attemptsNote(a, t)}</>}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}

      <OpenReview />

      <div className="space-y-5">
        {/* Selector de curso */}
        <div>
          <label className="block text-xs text-slate-400 mb-1.5">{t("exam.courseLabel")}</label>
          {isLoading ? (
            <div className="h-10 bg-slate-800 rounded-lg animate-pulse" />
          ) : enrolled.length === 0 ? (
            <p className="text-sm text-slate-500 italic">
              {t("exam.noEnrolledCourses")}{" "}
              <a href="/student/courses" className="text-violet-400 hover:underline">
                {t("exam.goToCourses")}
              </a>
            </p>
          ) : (
            <select
              value={selectedCourse}
              onChange={(e) => setSelectedCourse(e.target.value)}
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2.5 text-slate-200 text-sm focus:outline-none focus:border-violet-500 transition-colors"
            >
              <option value="">{t("exam.coursePlaceholder")}</option>
              {enrolled.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          )}
        </div>

        {/* Selector de tipo de examen — visible solo si hay curso elegido */}
        {selectedCourse && (
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">{t("exam.typeLabel")}</label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => { setMode("standard"); setSelectedTemplate(null); }}
                className={[
                  "text-xs px-3 py-2 rounded-lg border transition-colors",
                  mode === "standard"
                    ? "bg-violet-600 border-violet-500 text-white font-medium"
                    : "bg-slate-800 border-slate-700 text-slate-300 hover:bg-slate-700",
                ].join(" ")}
              >
                {t("exam.typeStandard")}
              </button>
              <button
                type="button"
                onClick={() => setMode("template")}
                disabled={!loadingTemplates && templates.length === 0}
                className={[
                  "text-xs px-3 py-2 rounded-lg border transition-colors",
                  mode === "template"
                    ? "bg-violet-600 border-violet-500 text-white font-medium"
                    : "bg-slate-800 border-slate-700 text-slate-300 hover:bg-slate-700",
                  "disabled:opacity-40 disabled:cursor-not-allowed",
                ].join(" ")}
                title={templates.length === 0 ? t("exam.typeTemplateDisabled") : ""}
              >
                {t("exam.typeTemplate")}
                {!loadingTemplates && (
                  <span className="text-xs ml-1 opacity-80">
                    ({templates.length})
                  </span>
                )}
              </button>
            </div>
          </div>
        )}

        {/* Dropdown de plantillas (solo modo template) */}
        {selectedCourse && mode === "template" && (
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">{t("exam.teacherExamLabel")}</label>
            {loadingTemplates ? (
              <div className="h-10 bg-slate-800 rounded-lg animate-pulse" />
            ) : templates.length === 0 ? (
              <p className="text-xs text-slate-500 italic">{t("exam.teacherExamEmpty")}</p>
            ) : (
              <select
                value={selectedTemplate ?? ""}
                onChange={(e) => setSelectedTemplate(e.target.value ? Number(e.target.value) : null)}
                className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2.5 text-slate-200 text-sm focus:outline-none focus:border-violet-500 transition-colors"
              >
                <option value="">{t("exam.teacherExamPlaceholder")}</option>
                {templates.map((tpl) => (
                  <option key={tpl.id} value={tpl.id}>
                    {tpl.title} · {tpl.n_questions} · {tpl.time_limit_min} {t("exam.minutes")}
                    {attemptsNote(tpl, t) ? ` · ${attemptsNote(tpl, t)}` : ""}
                  </option>
                ))}
              </select>
            )}
          </div>
        )}

        {/* Sliders solo en modo estándar */}
        {mode === "standard" && (
          <>
            <div>
              <label className="block text-xs text-slate-400 mb-1.5">
                {t("exam.questionsLabel")}:{" "}
                <span className="text-violet-400 font-semibold">{nQuestions}</span>
              </label>
              <input
                type="range"
                min={5}
                max={30}
                step={5}
                value={nQuestions}
                onChange={(e) => setNQuestions(Number(e.target.value))}
                className="w-full accent-violet-500"
              />
              <div className="flex justify-between text-xs text-slate-600 mt-1">
                {[5, 10, 15, 20, 25, 30].map((v) => (
                  <span key={v}>{v}</span>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs text-slate-400 mb-1.5">
                {t("exam.timeLimitLabel")}:{" "}
                <span className="text-violet-400 font-semibold">{timeLimitMin} {t("exam.minutes")}</span>
              </label>
              <input
                type="range"
                min={5}
                max={60}
                step={5}
                value={timeLimitMin}
                onChange={(e) => setTimeLimitMin(Number(e.target.value))}
                className="w-full accent-violet-500"
              />
              <div className="flex justify-between text-xs text-slate-600 mt-1">
                <span>5 {t("exam.minutes")}</span>
                <span>30 {t("exam.minutes")}</span>
                <span>60 {t("exam.minutes")}</span>
              </div>
            </div>
          </>
        )}

        {/* Resumen */}
        {selectedCourse && (
          <div className="sp-card sp-dim text-xs space-y-1" style={{ padding: "14px 16px" }}>
            <div className="flex justify-between">
              <span>{t("exam.courseLabel")}</span>
              <span className="text-slate-200">
                {enrolled.find((c) => c.id === selectedCourse)?.name ?? selectedCourse}
              </span>
            </div>
            {mode === "template" && activeTemplate ? (
              <>
                <div className="flex justify-between">
                  <span>{t("exam.teacherExamLabel")}</span>
                  <span className="text-slate-200">{activeTemplate.title}</span>
                </div>
                <div className="flex justify-between">
                  <span>{t("exam.questionsLabel")}</span>
                  <span className="text-slate-200">{activeTemplate.n_questions}</span>
                </div>
                <div className="flex justify-between">
                  <span>{t("exam.timeLimitLabel")}</span>
                  <span className="text-slate-200">{activeTemplate.time_limit_min} {t("exam.minutesFull")}</span>
                </div>
              </>
            ) : (
              <>
                <div className="flex justify-between">
                  <span>{t("exam.summaryMode")}</span>
                  <span className="text-slate-200">{t("exam.summaryCurve")}</span>
                </div>
                <div className="flex justify-between">
                  <span>{t("exam.questionsLabel")}</span>
                  <span className="text-slate-200">{nQuestions}</span>
                </div>
                <div className="flex justify-between">
                  <span>{t("exam.timeLimitLabel")}</span>
                  <span className="text-slate-200">{timeLimitMin} {t("exam.minutesFull")}</span>
                </div>
              </>
            )}
          </div>
        )}

        <button
          onClick={() => {
            const name = enrolled.find((c) => c.id === selectedCourse)?.name ?? selectedCourse;
            if (mode === "template" && activeTemplate) {
              onStart(
                selectedCourse,
                name,
                activeTemplate.n_questions,
                activeTemplate.time_limit_min,
                activeTemplate.id,
              );
            } else {
              onStart(selectedCourse, name, nQuestions, timeLimitMin);
            }
          }}
          disabled={
            !selectedCourse ||
            (mode === "template" && !activeTemplate)
          }
          aria-describedby={!selectedCourse ? "exam-pick-first" : undefined}
          className="w-full bg-violet-600 hover:bg-violet-700 disabled:bg-slate-800 disabled:text-slate-500 disabled:hover:bg-slate-800 disabled:cursor-not-allowed text-white font-medium py-2.5 rounded-xl text-sm transition-colors"
        >
          {t("exam.start")}
        </button>
        {/* Un botón apagado sin razón parece roto: se dice qué falta. */}
        {!selectedCourse && (
          <p id="exam-pick-first" className="mt-2 text-center text-xs text-slate-400">
            {t("exam.pickFirst")}
          </p>
        )}
      </div>
    </div>
  );
}

// ── Componente principal ───────────────────────────────────────────────────────

export function Exam() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const courseIdParam = searchParams.get("course") ?? "";
  const nParam = parseInt(searchParams.get("n") ?? "10", 10);
  const tParam = parseInt(searchParams.get("t") ?? "20", 10);

  // Si hay un borrador pendiente, siempre arrancar en setup para que el
  // estudiante decida si continuar o descartar — los params de URL pueden
  // llevarlo a un examen nuevo y perder lo que tenía guardado.
  const [phase, setPhase] = useState<ExamPhase>(() =>
    readDraft() ? "setup" : courseIdParam ? "loading" : "setup",
  );
  const [courseId, setCourseId] = useState(courseIdParam);
  const [courseName, setCourseName] = useState(courseIdParam);
  const [nQuestions, setNQuestions] = useState(nParam);
  const [timeLimitMin, setTimeLimitMin] = useState(tParam);
  const [sessionId, setSessionId] = useState("");

  const [items, setItems] = useState<ExamItem[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [timeLeft, setTimeLeft] = useState(0);
  const [results, setResults] = useState<ExamResult[]>([]);
  const [score, setScore] = useState<{ correct: number; total: number; pct: number; eloAfter: number | null }>(
    { correct: 0, total: 0, pct: 0, eloAfter: null }
  );
  const [error, setError] = useState("");
  const [showConfirm, setShowConfirm] = useState(false);
  const [templateId, setTemplateId] = useState<number | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submitAttempt, setSubmitAttempt] = useState(0);
  // Spec 006 FR-025: the server resumed a session already begun, maybe on another device.
  const [resumed, setResumed] = useState(false);
  // Spec 006 FR-061, FR-062: the template's open questions and the typed answers.
  const [openQuestions, setOpenQuestions] = useState<OpenQuestion[]>([]);
  const [openAnswers, setOpenAnswers] = useState<Record<string, string>>({});
  const [openPending, setOpenPending] = useState(0);
  // Spec 006 FR-063: the procedures whose photo is in, and the one uploading now.
  const [photos, setPhotos] = useState<Record<string, boolean>>({});
  const [uploading, setUploading] = useState<number | null>(null);
  const [photoError, setPhotoError] = useState<string | null>(null);
  const [openResults, setOpenResults] = useState<{ question_id: number; correct: boolean }[]>([]);
  // Spec 006 GU: whether the last mark reached the server ("saved"), is on its way, or stayed on
  // this device only ("offline"); the draft keeps it either way.
  const [saveState, setSaveState] = useState<"idle" | "saving" | "saved" | "offline">("idle");
  const textTimers = useRef<Record<string, ReturnType<typeof setTimeout>>>({});

  // Both clocks are set when the exam starts or a draft resumes (handleStart, resume).
  const itemStartTime = useRef<number>(0);
  const itemTimes = useRef<Record<string, number>>({});
  const submitRef = useRef<(() => void) | null>(null);
  const startedAtRef = useRef<number>(0);
  const timeLimitSecondsRef = useRef<number>(0);

  const handleStart = useCallback(
    (cId: string, cName: string, n: number, t: number, tplId?: number) => {
      setCourseId(cId);
      setCourseName(cName);
      setNQuestions(n);
      setTimeLimitMin(t);
      setTemplateId(tplId ?? null);
      setSessionId("");
      setItems([]);
      setCurrentIdx(0);
      setAnswers({});
      itemTimes.current = {};
      setSubmitError(null);
      setSubmitAttempt(0);
      setResumed(false);
      setSaveState("idle");
      setOpenQuestions([]);
      setOpenAnswers({});
      setOpenPending(0);
      setPhotos({});
      setOpenResults([]);
      setPhase("loading");
    },
    [],
  );

  const handleResume = useCallback((draft: ExamDraft) => {
    setSessionId(draft.sessionId);
    setCourseId(draft.courseId);
    setCourseName(draft.courseName);
    setNQuestions(draft.nQuestions);
    setTimeLimitMin(draft.timeLimitMin);
    setTemplateId(draft.templateId);
    setItems(draft.items);
    setAnswers(draft.answers);
    setOpenQuestions(draft.openQuestions ?? []);
    setOpenAnswers(draft.openAnswers ?? {});
    setPhotos(draft.photos ?? {});
    itemTimes.current = { ...draft.itemTimes };
    startedAtRef.current = draft.startedAt;
    timeLimitSecondsRef.current = draft.timeLimitSeconds;
    const elapsedSeconds = (Date.now() - draft.startedAt) / 1000;
    setTimeLeft(Math.max(0, Math.floor(draft.timeLimitSeconds - elapsedSeconds)));
    setCurrentIdx(0);
    itemStartTime.current = Date.now();
    setSubmitError(null);
    setSubmitAttempt(0);
    setPhase("answering");
  }, []);

  // ── Cargar examen ──────────────────────────────────────────────────────────

  useEffect(() => {
    if (phase !== "loading" || !courseId) return;

    // The server starts its clock after this moment, so counting from here never runs late.
    const requestedAt = Date.now();
    api
      .post<{
        session_id: string;
        items: ExamItem[];
        n_questions: number;
        time_limit_seconds: number;
        course_id: string;
        resumed?: boolean;
        open_questions?: OpenQuestion[];
        saved_answers?: Record<string, string>;
        saved_open_answers?: Record<string, string>;
      }>("/api/student/exam/start", {
        course_id: courseId,
        n_questions: nQuestions,
        time_limit_minutes: timeLimitMin,
        template_id: templateId ?? undefined,
      })
      .then((data) => {
        if (data.resumed) {
          // The answers chosen on this device before it left come back; on another device the
          // student starts the same items with the time left (spec 006 FR-025).
          // Spec 006 GU (FR-080): what the server saved comes back on any device; what this
          // device still holds for the same session is newer and wins.
          const draft = readDraft();
          const local = draft && draft.sessionId === data.session_id ? draft : null;
          setAnswers({ ...(data.saved_answers ?? {}), ...(local?.answers ?? {}) });
          setOpenAnswers({ ...(data.saved_open_answers ?? {}), ...(local?.openAnswers ?? {}) });
          if (local) itemTimes.current = { ...local.itemTimes };
        }
        setOpenQuestions(data.open_questions ?? []);
        // The server knows which photos are in, whatever device sent them (FR-061).
        setPhotos(
          Object.fromEntries(
            (data.open_questions ?? []).filter((q) => q.has_photo).map((q) => [String(q.id), true]),
          ),
        );
        setResumed(Boolean(data.resumed));
        setSessionId(data.session_id);
        setItems(data.items);
        setTimeLeft(data.time_limit_seconds);
        itemStartTime.current = Date.now();
        startedAtRef.current = requestedAt;
        timeLimitSecondsRef.current = data.time_limit_seconds;
        setPhase("answering");
      })
      .catch((err: unknown) => {
        // A 409 says why the exam cannot start: already submitted, or its time ran out (FR-026).
        setError(
          err instanceof ApiError && err.status === 409 ? err.detail : t("exam.errorStart"),
        );
        setPhase("error");
      });
  }, [phase, courseId, nQuestions, timeLimitMin, templateId, t]);

  // ── Auto-guardar borrador para resistir caídas de red al enviar ──────────
  useEffect(() => {
    if (phase !== "answering" || items.length === 0) return;
    writeDraft({
      sessionId,
      courseId,
      courseName,
      nQuestions,
      timeLimitMin,
      templateId,
      items,
      answers,
      itemTimes: itemTimes.current,
      startedAt: startedAtRef.current,
      timeLimitSeconds: timeLimitSecondsRef.current,
      savedAt: Date.now(),
      openQuestions,
      openAnswers,
      photos,
    });
  }, [
    phase,
    items,
    answers,
    openQuestions,
    openAnswers,
    photos,
    currentIdx,
    sessionId,
    courseId,
    courseName,
    nQuestions,
    timeLimitMin,
    templateId,
  ]);

  // ── Enviar examen ──────────────────────────────────────────────────────────

  const handleSubmit = useCallback(async () => {
    setPhase("submitting");
    setSubmitError(null);

    const elapsed = (Date.now() - itemStartTime.current) / 1000;
    if (items[currentIdx]) {
      itemTimes.current[items[currentIdx].id] =
        (itemTimes.current[items[currentIdx].id] ?? 0) + elapsed;
    }
    // Reset para que reintentos posteriores no doble-cuenten el tiempo en pantalla
    itemStartTime.current = Date.now();

    const payload = {
      session_id: sessionId,
      course_id: courseId,
      course_name: courseName,
      template_id: templateId ?? undefined,
      answers: items.map((item) => ({
        item_id: item.id,
        selected_option: answers[item.id] ?? "",
        time_taken: itemTimes.current[item.id] ?? 0,
      })),
      // Only short answers are typed; a procedure travels as its photo (FR-062, FR-063).
      open_answers: openQuestions
        .filter((q) => q.kind === "short")
        .map((q) => ({ question_id: q.id, text: openAnswers[q.id] ?? "" })),
    };

    // Reintentos con backoff: 0s, 3s, 8s. Cada api.post ya añade su propio retry
    // de cold start, así que en el peor caso son 3 × (1 + 1 cold) = 6 intentos.
    const backoffs = [0, 3000, 8000];
    let lastError: unknown = null;

    for (let attempt = 0; attempt < backoffs.length; attempt++) {
      if (backoffs[attempt] > 0) {
        await new Promise((r) => setTimeout(r, backoffs[attempt]));
      }
      setSubmitAttempt(attempt + 1);
      try {
        const res = await api.post<{
          results: ExamResult[];
          correct_count: number;
          total_questions: number;
          score_pct: number;
          global_elo_after: number | null;
          open_pending?: number;
          open_results?: { question_id: number; correct: boolean }[];
        }>("/api/student/exam/submit", payload);

        setResults(res.results);
        setScore({
          correct: res.correct_count,
          total: res.total_questions,
          pct: res.score_pct,
          eloAfter: res.global_elo_after,
        });
        setOpenPending(res.open_pending ?? 0);
        setOpenResults(res.open_results ?? []);
        clearDraft();
        setSubmitAttempt(0);
        setPhase("results");
        return;
      } catch (err) {
        lastError = err;
        // The server refused the submission (expired, already closed, invalid): retrying cannot
        // change that, and its reason is what the student needs to read.
        if (err instanceof ApiError && err.status >= 400 && err.status < 500) break;
      }
    }

    // Los intentos fallaron — mantener al estudiante en "answering" con
    // el banner de error visible. El borrador sigue en localStorage, así
    // que aunque recargue la página puede reintentar.
    const refused =
      lastError instanceof ApiError && lastError.status >= 400 && lastError.status < 500;
    setSubmitError(refused ? (lastError as ApiError).detail : t("exam.submitErrorDetail"));
    setSubmitAttempt(0);
    setPhase("answering");
  }, [items, currentIdx, answers, openQuestions, openAnswers, sessionId, courseId, courseName, templateId, t]);

  // Mantener ref estable para el timer
  useEffect(() => {
    submitRef.current = handleSubmit;
  }, [handleSubmit]);

  // ── Temporizador ───────────────────────────────────────────────────────────

  useEffect(() => {
    if (phase !== "answering") return;
    // Each tick reads the wall clock: a background tab may fire this once a minute.
    const tick = () => {
      const elapsed = (Date.now() - startedAtRef.current) / 1000;
      const left = Math.max(0, Math.ceil(timeLimitSecondsRef.current - elapsed));
      setTimeLeft(left);
      if (left <= 0) {
        clearInterval(interval);
        document.removeEventListener("visibilitychange", tick);
        submitRef.current?.();
      }
    };
    const interval = setInterval(tick, 1000);
    document.addEventListener("visibilitychange", tick);
    return () => {
      clearInterval(interval);
      document.removeEventListener("visibilitychange", tick);
    };
  }, [phase]);

  // ── Navegación entre preguntas ─────────────────────────────────────────────

  const goToQuestion = useCallback(
    (idx: number) => {
      const elapsed = (Date.now() - itemStartTime.current) / 1000;
      if (items[currentIdx]) {
        itemTimes.current[items[currentIdx].id] =
          (itemTimes.current[items[currentIdx].id] ?? 0) + elapsed;
      }
      itemStartTime.current = Date.now();
      setCurrentIdx(idx);
    },
    [currentIdx, items]
  );

  // Spec 006 GU (FR-078): each mark leaves for the server at once; a failure leaves it in the
  // draft on this device, and the submission carries every answer anyway.
  const persist = (request: Promise<unknown>) => {
    setSaveState("saving");
    request.then(
      () => setSaveState("saved"),
      () => setSaveState("offline"),
    );
  };

  const selectAnswer = (itemId: string, option: string) => {
    setAnswers((prev) => ({ ...prev, [itemId]: option }));
    if (sessionId) persist(studentApi.saveExamAnswer(sessionId, itemId, option));
  };

  // Spec 006 GU (FR-079): the short answer is saved once the student stops typing for a moment.
  const typeShortAnswer = (questionId: number, text: string) => {
    setOpenAnswers((prev) => ({ ...prev, [questionId]: text }));
    if (!sessionId) return;
    clearTimeout(textTimers.current[questionId]);
    textTimers.current[questionId] = setTimeout(
      () => persist(studentApi.saveExamOpenAnswer(sessionId, questionId, text)),
      700,
    );
  };

  // ── Derivados ──────────────────────────────────────────────────────────────

  const currentItem = items[currentIdx];
  const totalQuestions = items.length + openQuestions.length;
  const openIdx = currentIdx - items.length;
  const currentOpen = openIdx >= 0 ? openQuestions[openIdx] : undefined;
  const isAnswered = (q: OpenQuestion) =>
    q.kind === "procedure" ? Boolean(photos[q.id]) : Boolean((openAnswers[q.id] ?? "").trim());
  const openAnswered = openQuestions.filter(isAnswered).length;

  const uploadPhoto = async (q: OpenQuestion, file: File) => {
    setUploading(q.id);
    setPhotoError(null);
    const form = new FormData();
    form.append("session_id", sessionId);
    form.append("question_id", String(q.id));
    form.append("file", file);
    try {
      await api.postForm("/api/student/exam/open-photo", form);
      setPhotos((prev) => ({ ...prev, [q.id]: true }));
    } catch (err) {
      setPhotoError(err instanceof ApiError ? err.detail : t("exam.photoError"));
    } finally {
      setUploading(null);
    }
  };
  const answeredCount = Object.keys(answers).length + openAnswered;
  const timerColor =
    timeLeft < 60
      ? "text-red-400"
      : timeLeft < 300
      ? "text-amber-400"
      : "text-emerald-400";

  // ── Render: setup ──────────────────────────────────────────────────────────

  if (phase === "setup") return <ExamSetup onStart={handleStart} onResume={handleResume} />;

  // ── Render: cargando ───────────────────────────────────────────────────────

  if (phase === "loading") {
    return (
      <div className="flex items-center justify-center h-full text-slate-400">
        <div className="text-center space-y-3">
          <div className="w-10 h-10 border-2 border-violet-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-sm">{t("exam.preparing")}</p>
        </div>
      </div>
    );
  }

  // ── Render: error ──────────────────────────────────────────────────────────

  if (phase === "error") {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center max-w-sm px-4">
          <div className="mb-3 flex justify-center text-amber-400"><Icon name="alert" size={40} /></div>
          <p className="text-slate-300 mb-4 text-sm">{error}</p>
          <button
            onClick={() => { setPhase("setup"); setAnswers({}); setItems([]); setCurrentIdx(0); }}
            className="bg-violet-600 hover:bg-violet-700 text-white px-5 py-2 rounded-xl text-sm transition-colors"
          >
            {t("exam.backToSetup")}
          </button>
        </div>
      </div>
    );
  }

  // ── Render: resultados ─────────────────────────────────────────────────────

  if (phase === "results") {
    const resultIcon = score.pct >= 80 ? "trophy" : score.pct >= 60 ? "practice" : "book";
    const label =
      score.pct >= 80 ? t("exam.excellent") : score.pct >= 60 ? t("exam.goodResult") : t("exam.keepPracticing");

    return (
      <div className="max-w-2xl mx-auto p-6">
        {/* Encabezado de resultados */}
        <div className="text-center mb-8">
          <div className="mb-3 flex justify-center text-violet-300"><Icon name={resultIcon} size={48} /></div>
          <h1 className="sp-title" style={{ fontSize: 24, marginBottom: 16 }}>{label}</h1>
          <div className="flex items-center justify-center gap-6">
            <div className="text-center">
              <p className="text-3xl font-bold text-slate-100 tabular-nums">{score.pct}%</p>
              <p className="text-xs text-slate-500 mt-0.5">{t("exam.score")}</p>
            </div>
            <div className="w-px h-10 bg-slate-700" />
            <div className="text-center">
              <p className="text-3xl font-bold text-emerald-400 tabular-nums">{score.correct}</p>
              <p className="text-xs text-slate-500 mt-0.5">{t("exam.correctAnswers")}</p>
            </div>
            <div className="w-px h-10 bg-slate-700" />
            <div className="text-center">
              <p className="text-3xl font-bold text-red-400 tabular-nums">
                {score.total - score.correct}
              </p>
              <p className="text-xs text-slate-500 mt-0.5">{t("exam.incorrectAnswers")}</p>
            </div>
          </div>
          <p className="text-xs text-slate-500 mt-4">{t("exam.autoGraded")}</p>
          {openResults.length > 0 && (
            <p className="text-xs text-slate-400 mt-1">
              {t("exam.shortResults", {
                right: openResults.filter((r) => r.correct).length,
                total: openResults.length,
              })}
            </p>
          )}
          {openPending > 0 && (
            <p className="text-xs text-sky-300 mt-1" role="status">
              {t("exam.openPendingNote", { count: openPending })}
            </p>
          )}
          <p className="text-xs text-amber-400 mt-1">{t("exam.examNoEloNote")}</p>
        </div>

        {/* Mini-mapa de resultados */}
        <div className="flex flex-wrap gap-1.5 justify-center mb-6 max-w-md mx-auto" role="group" aria-label={t("exam.answersSummary")}>
          {results.map((r, i) => (
            <span
              key={r.item_id}
              title={
                r.graded === false
                  ? t("exam.questionNotGraded", { n: i + 1 })
                  : r.is_correct
                    ? t("exam.questionCorrect", { n: i + 1 })
                    : t("exam.questionIncorrect", { n: i + 1 })
              }
              className={[
                "w-8 h-8 rounded text-xs font-bold flex items-center justify-center border",
                r.graded === false
                  ? "bg-slate-700 text-slate-300 border-slate-500"
                  : r.is_correct
                    ? "bg-emerald-600 text-white border-emerald-400"
                    : "bg-red-600 text-white border-red-400",
              ].join(" ")}
            >
              {i + 1}
            </span>
          ))}
        </div>

        {/* Detalle por pregunta */}
        <div className="space-y-2 mb-8">
          {results.map((r, i) => {
            const item = items.find((it) => it.id === r.item_id);
            return (
              <div
                key={r.item_id}
                className={[
                  "rounded-xl border p-3.5 flex items-start gap-3",
                  r.graded === false
                    ? "border-slate-600/40 bg-slate-800/40"
                    : r.is_correct
                      ? "border-emerald-700/40 bg-emerald-900/10"
                      : "border-red-700/40 bg-red-900/10",
                ].join(" ")}
              >
                <span className="text-base shrink-0 mt-0.5">
                  {r.graded === false ? (
                    "—"
                  ) : (
                    <span className={r.is_correct ? "text-green-400" : "text-red-400"}>
                      <Icon name={r.is_correct ? "check" : "x"} size={18} label={r.is_correct ? t("exam.correct") : t("exam.incorrect")} />
                    </span>
                  )}
                </span>
                <div className="flex-1 min-w-0">
                  <p className="text-xs text-slate-500 mb-0.5 uppercase tracking-wide">
                    {t("exam.questionShort")} {i + 1}
                  </p>
                  <p className="text-sm text-slate-300 leading-snug line-clamp-2">
                    {item ? <MathText text={item.content} /> : r.item_id}
                  </p>
                  {r.graded === false && (
                    <p className="text-xs text-slate-400 mt-1">{t("exam.notGraded")}</p>
                  )}
                </div>
                {r.elo_delta !== 0 && (
                  <span
                    className={[
                      "text-xs font-mono shrink-0 mt-0.5",
                      r.elo_delta > 0 ? "text-emerald-500" : "text-red-500",
                    ].join(" ")}
                  >
                    {r.elo_delta > 0 ? "+" : ""}
                    {r.elo_delta}
                  </span>
                )}
              </div>
            );
          })}
        </div>

        <div className="flex flex-wrap gap-3 justify-center">
          <button
            onClick={() => { setPhase("setup"); setAnswers({}); setItems([]); setCurrentIdx(0); }}
            className="bg-slate-700 hover:bg-slate-600 text-slate-100 px-5 py-2 rounded-xl text-sm transition-colors"
          >
            {t("exam.newExam")}
          </button>
          <button
            onClick={() => navigate("/student")}
            className="bg-slate-700 hover:bg-slate-600 text-slate-100 px-5 py-2 rounded-xl text-sm transition-colors"
          >
            {t("exam.practiceCta")}
          </button>
          <button
            onClick={() => navigate("/student/stats")}
            className="bg-violet-600 hover:bg-violet-700 text-white px-5 py-2 rounded-xl text-sm transition-colors"
          >
            {t("exam.viewStats")}
          </button>
        </div>
      </div>
    );
  }

  // ── Render: examen en progreso (answering / submitting) ───────────────────

  return (
    <div className="h-full flex flex-col">
      {/* Banner de error de envío — visible si fallaron los reintentos */}
      {submitError && (
        <div
          role="alert"
          className="px-4 md:px-6 py-3 border-b border-red-700/50 bg-red-900/30 flex items-center justify-between gap-3 shrink-0"
        >
          <div className="min-w-0">
            <p className="text-sm font-medium text-red-200">{t("exam.submitError")}</p>
            <p className="text-xs text-red-300/80 mt-0.5 truncate">{submitError}</p>
          </div>
          <button
            type="button"
            onClick={handleSubmit}
            disabled={phase === "submitting"}
            className="shrink-0 bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white text-xs font-medium px-4 py-2 rounded-lg transition-colors"
          >
            {t("exam.retrySubmit")}
          </button>
        </div>
      )}

      {/* Banner de progreso de reintentos */}
      {phase === "submitting" && submitAttempt > 1 && (
        <div
          role="status"
          aria-live="polite"
          className="px-4 md:px-6 py-2 border-b border-amber-700/50 bg-amber-900/30 text-xs text-amber-200 shrink-0"
        >
          {t("exam.retrying", { current: submitAttempt })}
        </div>
      )}

      {resumed && (
        <div
          role="status"
          className="px-4 md:px-6 py-2 border-b border-sky-700/50 bg-sky-900/30 text-xs text-sky-200 shrink-0"
        >
          {t("exam.resumedNotice")}
        </div>
      )}

      {saveState !== "idle" && (
        <div
          role="status"
          aria-live="polite"
          className={[
            "px-4 md:px-6 py-1 text-xs shrink-0 text-right",
            saveState === "offline" ? "text-amber-300" : "text-slate-500",
          ].join(" ")}
        >
          {t(
            saveState === "saved"
              ? "exam.savedOnServer"
              : saveState === "saving"
                ? "exam.savingAnswer"
                : "exam.savedOnDevice",
          )}
        </div>
      )}

      {/* Header con timer */}
      <div className="flex items-center justify-between px-4 md:px-6 py-3 border-b border-slate-700 bg-slate-800/80 backdrop-blur-sm shrink-0">
        <div className="min-w-0">
          <span className="text-xs text-slate-500 uppercase tracking-wide">{t("exam.examLabel")}</span>
          <p className="text-sm text-slate-300 font-medium truncate max-w-[120px] md:max-w-none">
            {courseName}
          </p>
        </div>

        {/* Timer */}
        <div
          className={`text-xl md:text-2xl font-mono font-bold tabular-nums ${timerColor}`}
          aria-live={timeLeft < 60 ? "assertive" : "off"}
          aria-label={t("exam.timeRemaining", { time: formatTime(timeLeft) })}
          role="timer"
        >
          {formatTime(timeLeft)}
        </div>

        <div className="text-right">
          <p className="text-xs text-slate-500">
            {t("exam.answeredOfTotal", { answered: answeredCount, total: totalQuestions })}
          </p>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden">
        {/* Mapa de preguntas */}
        <div className="w-14 md:w-20 border-r border-slate-700 py-3 px-1.5 flex flex-col gap-1 overflow-y-auto shrink-0">
          {items.map((item, idx) => {
            const answered = item.id in answers;
            const active = idx === currentIdx;
            return (
              <button
                key={item.id}
                onClick={() => goToQuestion(idx)}
                aria-label={
                  active
                    ? t("exam.questionAriaCurrent", { n: idx + 1 })
                    : answered
                      ? t("exam.questionAriaAnswered", { n: idx + 1 })
                      : `${t("exam.questionShort")} ${idx + 1}`
                }
                aria-current={active ? "true" : undefined}
                className={[
                  "w-full h-8 rounded text-xs font-bold transition-all border",
                  active
                    ? "bg-violet-600 text-white border-violet-400 ring-2 ring-violet-400"
                    : answered
                    ? "bg-amber-500 text-slate-900 border-amber-400 hover:bg-amber-400"
                    : "bg-slate-700 text-slate-300 border-slate-600 hover:bg-slate-600",
                ].join(" ")}
              >
                {idx + 1}
              </button>
            );
          })}
          {openQuestions.map((q, n) => {
            const idx = items.length + n;
            const active = idx === currentIdx;
            const answered = isAnswered(q);
            return (
              <button
                key={`open-${q.id}`}
                onClick={() => goToQuestion(idx)}
                aria-label={t("exam.openAria", { n: n + 1 })}
                aria-current={active ? "true" : undefined}
                className={[
                  "w-full h-8 rounded text-xs font-bold transition-all border border-dashed",
                  active
                    ? "bg-violet-600 text-white border-violet-400 ring-2 ring-violet-400"
                    : answered
                    ? "bg-amber-500 text-slate-900 border-amber-400 hover:bg-amber-400"
                    : "bg-slate-700 text-slate-300 border-slate-500 hover:bg-slate-600",
                ].join(" ")}
              >
                {t("exam.openShort")}
                {n + 1}
              </button>
            );
          })}
        </div>

        {/* Modal de confirmación */}
        {showConfirm && (
          <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
            <div className="grp-modal mx-4">
              <h3 className="text-xl font-bold mb-2" style={{ color: "var(--text)" }}>{t("exam.confirmTitle")}</h3>
              <div className="sp-dim text-sm space-y-1 mb-5">
                <p>
                  {t("exam.confirmAnsweredPrefix")}{" "}
                  <span className="text-emerald-400 font-semibold">{answeredCount}</span>{" "}
                  {t("exam.confirmAnsweredSuffix", { total: totalQuestions })}
                </p>
                {answeredCount < totalQuestions && (
                  <p className="text-amber-400">
                    {t("exam.confirmUnanswered", {
                      count: totalQuestions - answeredCount,
                      plural: totalQuestions - answeredCount !== 1 ? "s" : "",
                    })}
                  </p>
                )}
                <p className="text-slate-500 text-xs mt-2">{t("exam.confirmBlankNote")}</p>
              </div>
              <div className="flex gap-3">
                <button
                  onClick={() => setShowConfirm(false)}
                  className="flex-1 bg-slate-700 hover:bg-slate-600 text-slate-200 py-2.5 rounded-xl text-sm transition-colors"
                >
                  {t("exam.confirmCancel")}
                </button>
                <button
                  onClick={() => { setShowConfirm(false); handleSubmit(); }}
                  className="flex-1 bg-violet-600 hover:bg-violet-700 text-white py-2.5 rounded-xl text-sm font-medium transition-colors"
                >
                  {t("exam.confirmYes")}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Pregunta actual */}
        <div className="flex-1 overflow-y-auto p-4 md:p-6">
          {(currentItem || currentOpen) && (
            <div className="max-w-2xl mx-auto">
              {currentItem ? (
              <>
              <p className="text-xs text-slate-500 mb-3 uppercase tracking-wide">
                {t("exam.questionLabel", { n: currentIdx + 1, total: totalQuestions })}
              </p>

              <div className="sp-card mb-5">
                <p className="leading-relaxed text-base" style={{ color: "var(--text)" }}>
                  <MathText text={currentItem.content} />
                </p>
                <QuestionImage imageUrl={currentItem.image_url} />

              </div>

              <div className="space-y-3">
                {currentItem.options.map((opt) => {
                  const selected = answers[currentItem.id] === opt;
                  return (
                    <button
                      key={opt}
                      onClick={() => selectAnswer(currentItem.id, opt)}
                      className={[
                        "w-full text-left px-4 py-3 rounded-xl border text-sm transition-all",
                        selected
                          ? "border-violet-500 bg-violet-600/20 text-violet-200 ring-1 ring-violet-500"
                          : "border-slate-600 bg-slate-800/60 text-slate-300 hover:border-slate-500 hover:bg-slate-700/60",
                      ].join(" ")}
                    >
                      <MathText text={displayFractions(opt)} />
                    </button>
                  );
                })}
              </div>
              </>
              ) : currentOpen ? (
                <>
                  <p className="text-xs text-slate-500 mb-3 uppercase tracking-wide">
                    {t("exam.openLabel", { n: openIdx + 1, total: openQuestions.length })}
                  </p>
                  <div className="sp-card mb-4">
                    <p className="leading-relaxed text-base" style={{ color: "var(--text)" }}>
                      <MathText text={currentOpen.statement} />
                    </p>
                  </div>
                  {currentOpen.kind === "short" ? (
                    <>
                      <label htmlFor={`open-${currentOpen.id}`} className="block text-xs text-slate-400 mb-2">
                        {t("exam.shortHint")}
                      </label>
                      <input
                        id={`open-${currentOpen.id}`}
                        type="text"
                        inputMode="text"
                        autoComplete="off"
                        value={openAnswers[currentOpen.id] ?? ""}
                        maxLength={SHORT_MAX}
                        onChange={(e) => typeShortAnswer(currentOpen.id, e.target.value)}
                        placeholder={t("exam.shortPlaceholder")}
                        className="w-full rounded-xl border border-slate-600 bg-slate-800/60 text-slate-200 text-base px-4 py-3 focus:border-violet-500 focus:outline-none"
                      />
                    </>
                  ) : (
                    <>
                      {currentOpen.code && (
                        <div className="mb-3 rounded-xl border border-amber-500/40 bg-amber-500/10 px-4 py-3 text-center">
                          <p className="text-xs text-amber-200">{t("exam.sheetCodeLabel")}</p>
                          <p
                            className="font-mono text-2xl tracking-widest text-amber-100"
                            aria-label={t("exam.sheetCodeAria", { code: currentOpen.code })}
                          >
                            {currentOpen.code}
                          </p>
                        </div>
                      )}
                      <p className="text-xs text-slate-400 mb-3">{t("exam.photoHint")}</p>
                      <label
                        htmlFor={`photo-${currentOpen.id}`}
                        className="flex items-center justify-center gap-2 w-full rounded-xl border-2 border-dashed border-slate-500 hover:border-violet-500 bg-slate-800/40 text-slate-200 text-sm px-4 py-5 cursor-pointer"
                      >
                        {uploading === currentOpen.id
                          ? t("exam.photoUploading")
                          : photos[currentOpen.id]
                            ? t("exam.photoReplace")
                            : t("exam.photoTake")}
                      </label>
                      <input
                        id={`photo-${currentOpen.id}`}
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        capture="environment"
                        className="sr-only"
                        disabled={uploading !== null}
                        onChange={(e) => {
                          const file = e.target.files?.[0];
                          if (file) void uploadPhoto(currentOpen, file);
                          e.target.value = "";
                        }}
                      />
                      {photos[currentOpen.id] && uploading !== currentOpen.id && (
                        <p className="text-xs text-emerald-400 mt-2" role="status">
                          {t("exam.photoDone")}
                        </p>
                      )}
                      {photoError && (
                        <p className="text-xs text-red-400 mt-2" role="alert">
                          {photoError}
                        </p>
                      )}
                    </>
                  )}
                </>
              ) : null}

              {/* Navegación + finalizar */}
              <div className="mt-6 space-y-3">
                <div className="flex gap-3">
                  {currentIdx > 0 && (
                    <button
                      onClick={() => goToQuestion(currentIdx - 1)}
                      className="bg-slate-700 hover:bg-slate-600 text-slate-300 px-4 py-2 rounded-lg text-sm transition-colors"
                    >
                      {t("exam.previous")}
                    </button>
                  )}
                  {currentIdx < totalQuestions - 1 && (
                    <button
                      onClick={() => goToQuestion(currentIdx + 1)}
                      className="ml-auto bg-slate-700 hover:bg-slate-600 text-slate-300 px-4 py-2 rounded-lg text-sm transition-colors"
                    >
                      {t("exam.next")}
                    </button>
                  )}
                </div>

                <div className="flex items-center justify-between pt-3 border-t border-slate-700">
                  <span className="text-xs text-slate-500">
                    {t("exam.answeredOfTotal", { answered: answeredCount, total: totalQuestions })}
                  </span>
                  <button
                    onClick={() => setShowConfirm(true)}
                    disabled={phase === "submitting"}
                    className="bg-violet-600 hover:bg-violet-700 disabled:opacity-50 text-white text-sm px-5 py-2 rounded-xl transition-colors font-medium"
                  >
                    {phase === "submitting" ? t("exam.finishing") : t("exam.finishExam")}
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
