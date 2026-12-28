/**
 * pages/Student/CourseEntry.tsx — Inicio de materia (P2)
 * =====================================================
 * Al entrar a una materia: si no hay diagnóstico → examen diagnóstico
 * (bienvenida → preguntas → resultado). Si ya está hecho → bifurcación
 * Practicar / Mapa de contenido. El diagnóstico fija el ELO inicial por
 * tópico (backend). Estilos en CourseEntry.css (.lue-dx).
 */

import { useMemo, useState } from "react";
import { Navigate, useNavigate, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  studentApi,
  type DiagnosticQuestion,
  type DiagnosticResult,
} from "../../api/student";
import { usePracticeStore } from "../../stores/practiceStore";
import { ConcoursEntry } from "./ConcoursEntry";
import { MathText } from "../../components/Math/MathContent";
import { displayFractions } from "../../components/Math/displayFractions";
import { QuestionImage } from "../../components/Question/QuestionImage";
import "./CourseEntry.css";
import { Icon } from "../../components/ui/Icon";

const KEYS = ["A", "B", "C", "D", "E", "F"];

/* ── flujo del diagnóstico ───────────────────────────────────────────────── */
function Diagnostic({
  courseId,
  courseName,
  questions,
  onDone,
  onExit,
}: {
  courseId: string;
  courseName: string;
  questions: DiagnosticQuestion[];
  onDone: () => void;
  onExit: () => void;
}) {
  const [phase, setPhase] = useState<"welcome" | "quiz">("welcome");
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const total = questions.length;
  const q = questions[index];
  const selected = q ? answers[q.id] : undefined;
  const progress = Math.round((index / Math.max(1, total)) * 100);

  const advance = async () => {
    if (index + 1 >= total) {
      setSubmitting(true);
      setError("");
      try {
        const payload = questions.map((qq) => ({
          item_id: qq.id,
          selected_option: answers[qq.id] ?? "",
        }));
        await studentApi.submitDiagnostic(courseId, payload, courseName);
        onDone();
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "No se pudo enviar el diagnóstico.");
        setSubmitting(false);
      }
    } else {
      setIndex((i) => i + 1);
    }
  };

  const pick = (opt: string) => setAnswers((a) => ({ ...a, [q.id]: opt }));
  // Spec 001 FR-020f: leaving a diagnostic under way asks first; its answers are not kept.
  const confirmExit = () => {
    const started = index > 0 || Object.keys(answers).length > 0;
    if (started && !confirm("¿Salir del diagnóstico? Se pierden las respuestas que llevas.")) return;
    onExit();
  };
  const skip = (val: string) => {
    setAnswers((a) => ({ ...a, [q.id]: val }));
    advance();
  };

  if (phase === "welcome") {
    return (
      <div className="lue-dx">
        <div className="dx-top">
          <button className="dx-close" onClick={onExit} aria-label="Salir">
            ✕
          </button>
          <div className="dx-progress">
            <i style={{ width: "0%" }} />
          </div>
          <span className="dx-count">
            <b>0</b> / {total}
          </span>
        </div>
        <div className="dx-body">
          <div className="dx-center dx-welcome">
            <span className="dx-eyebrow">Examen diagnóstico</span>
            <h1>
              Antes de empezar, <span className="em">midamos tu nivel.</span>
            </h1>
            <p>
              Son {total} preguntas de <b>{courseName}</b>. No afecta tu ELO de práctica: solo nos sirve para ubicarte
              en el punto justo del mapa y de la práctica adaptativa.
            </p>
            <div className="dx-points">
              <div className="dx-point">
                <span className="pi"><Icon name="practice" /></span>
                <span>
                  Responde con calma. Si no sabes una, usa <b>"No lo sé"</b> — es honesto y no penaliza.
                </span>
              </div>
              <div className="dx-point">
                <span className="pi"><Icon name="chart" /></span>
                <span>
                  Con tus respuestas fijamos tu <b>ELO inicial por tema</b>.
                </span>
              </div>
            </div>
            {error && <p style={{ color: "#f87171" }}>{error}</p>}
            <button className="dx-btn" style={{ margin: "0 auto" }} onClick={() => setPhase("quiz")}>
              Comenzar
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="lue-dx">
      <div className="dx-top">
        <button className="dx-close" onClick={confirmExit} aria-label="Salir">
          ✕
        </button>
        <div className="dx-progress" role="progressbar" aria-valuenow={progress} aria-valuemin={0} aria-valuemax={100}>
          <i style={{ width: progress + "%" }} />
        </div>
        <span className="dx-count">
          <b>{index + 1}</b> / {total}
        </span>
      </div>
      <div className="dx-body">
        <div className="dx-center">
          <div className="dx-qmeta">
            {q.topic && <span className="dx-qtopic">{q.topic}</span>}
          </div>
          <div className="dx-qcard">
            <p className="dx-prompt">
              <MathText text={q.content} />
            </p>
            <QuestionImage key={q.id} imageUrl={q.image_url} className="dx-figure" />
            <div className="dx-options">
              {q.options.map((opt, i) => (
                <button
                  key={i}
                  className={"dx-opt" + (selected === opt ? " on" : "")}
                  onClick={() => pick(opt)}
                >
                  <span className="dx-key">{KEYS[i] ?? i + 1}</span>
                  <span>
                    <MathText text={displayFractions(opt)} />
                  </span>
                </button>
              ))}
            </div>
          </div>
          {error && <p style={{ color: "#f87171", marginTop: 12 }}>{error}</p>}
          <div className="dx-foot">
            {/* Spec 001 FR-020e: one way to pass a question — «No lo sé» (a skipped answer, US3-AS4). */}
            <button className="dx-link" onClick={() => skip("")}>
              No lo sé
            </button>
            <span className="dx-grow" />
            <button className="dx-btn" onClick={advance} disabled={!selected || submitting}>
              {submitting ? "Enviando…" : index + 1 >= total ? "Ver resultado" : "Siguiente"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ── bifurcación / resultado ─────────────────────────────────────────────── */
// Spec 001 FR-020b: the diagnostic's own breakdown, in the student's words (owner, 2026-12-12);
// FR-020d: a topic with fewer than two questions is not rated.
const STATUS_LABEL: Record<string, string> = {
  strong: "Lo dominas",
  mid: "Vas bien",
  gap: "Por reforzar",
  insufficient: "Pocos datos",
};
// Spec 001 FR-020c: the message of the outcome; only a mixed outcome marks, per topic, the ones whose
// rating was kept because the student had already practised them.
const KEPT_MARK = "Ya practicado";
const OUTCOME_MESSAGE: Record<string, string> = {
  initialized: "Esta es tu valoración inicial.",
  kept: "Tu valoración se mantiene. Este diagnóstico te ayuda a identificar qué reforzar.",
  mixed: "Conservamos tu valoración en los temas que ya practicaste y establecimos la inicial en los restantes.",
};

function CourseHub({
  courseId,
  courseName,
  result,
  onRedo,
}: {
  courseId: string;
  courseName: string;
  result: DiagnosticResult;
  onRedo: () => void;
}) {
  const navigate = useNavigate();
  const startSession = usePracticeStore((s) => s.startSession);
  // Spec 001 FR-020a, FR-031a: the one figure is the course's current rating and its rank label,
  // as the backend gives them — never the diagnostic's own estimate or placement league.
  const current = result.course_rating;
  const message = result.outcome_summary ? OUTCOME_MESSAGE[result.outcome_summary] : null;

  const practice = () => {
    startSession(courseId);
    navigate("/student");
  };

  return (
    <div className="lue-dx">
      <div className="dx-body" style={{ alignItems: "flex-start", paddingTop: 36 }}>
        <div className="dx-hub">
          <span className="dx-eyebrow">Diagnóstico de {courseName} completado</span>
          <div className="dx-result-head" style={{ marginTop: 12 }}>
            <div className="dx-elo">
              <div className="ev">
                {current?.display_rating != null ? current.display_rating.toLocaleString("es-CO") : "—"}
              </div>
              <div className="el">
                {current?.status === "pending_diagnostic" ? "Diagnóstico pendiente" : "Tu ELO en la materia"}
              </div>
            </div>
            <div className="dx-result-meta">
              {current?.rank_label && (
                <span className="dx-league">
                  <span className="ld" style={{ background: "var(--accent)" }} />
                  {current.rank_label}
                </span>
              )}
              {message && <p className="dx-outcome-msg">{message}</p>}
              <p>
                Acertaste {result.correct_total} de {result.answered} respondidas ({result.score_pct}%).
              </p>
            </div>
          </div>

          <div className="dx-themes">
            <h3>Tu mapa de fortalezas</h3>
            {result.themes.map((t) => (
              <div className="dx-theme" key={t.topic}>
                <div className="tl">
                  {t.topic}
                  <span>
                    {t.correct}/{t.total} correctas
                    {result.outcome_summary === "mixed" && t.outcome === "kept" && (
                      <em className="dx-outcome kept">{KEPT_MARK}</em>
                    )}
                  </span>
                </div>
                <span className={"dx-tag " + t.status}>{STATUS_LABEL[t.status] ?? t.status}</span>
              </div>
            ))}
            {result.themes.some((t) => t.status === "insufficient") && (
              <p className="dx-themes-note">
                «Pocos datos»: el diagnóstico tuvo una sola pregunta de ese tema, y con una no basta para saber si
                es una fortaleza o algo por reforzar. La práctica lo irá midiendo.
              </p>
            )}
          </div>

          <div className="dx-choices">
            <button className="dx-choice" onClick={practice}>
              <span className="ci"><Icon name="practice" size={22} /></span>
              <h4>Practicar</h4>
              <p>Preguntas de toda la materia a tu nivel, una a la vez.</p>
              <span className="cgo">Ir a practicar</span>
            </button>
            <button className="dx-choice alt" onClick={() => navigate(`/student/course/${courseId}/map`)}>
              <span className="ci"><Icon name="map" size={22} /></span>
              <h4>Mapa de contenido</h4>
              <p>Recorre la materia tema por tema, con lecciones y práctica guiada.</p>
              <span className="cgo">Ir al mapa</span>
            </button>
          </div>

          <button className="dx-redo" onClick={onRedo}>
            ↻ Rehacer diagnóstico
          </button>
        </div>
      </div>
    </div>
  );
}

/* ── root (gating) ───────────────────────────────────────────────────────── */
export function CourseEntry() {
  const { courseId = "" } = useParams();
  const navigate = useNavigate();
  const qc = useQueryClient();
  const [redo, setRedo] = useState(false);
  // Spec 008 FR-138: el resultado del diagnóstico se muestra una vez, al terminarlo.
  const [justFinished, setJustFinished] = useState(false);

  const { data: courses } = useQuery({ queryKey: ["courses"], queryFn: () => studentApi.courses() });
  const course = useMemo(() => courses?.find((c) => c.id === courseId), [courses, courseId]);
  const courseName = course?.name ?? courseId;
  const isConcours = course?.block === "Concursos";

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["diagnostic", courseId, redo],
    queryFn: () => studentApi.diagnostic(courseId, redo),
    enabled: !!courseId && !isConcours,
    // El set de preguntas se genera aleatoriamente en el backend: hay que
    // cargarlo UNA vez y no re-fetchear (si no, cambian las preguntas a media
    // prueba y se reinicia el flujo).
    staleTime: Infinity,
    refetchOnWindowFocus: false,
    refetchOnMount: false,
  });

  // Spec 008 FR-138: en una materia con ruta (10.° y 11.°), con el diagnóstico hecho, entrar
  // lleva directo a la ruta; la práctica libre no avanza sus pasos.
  const diagnosticDone = !!data?.completed && !!data?.result && !redo;
  const { data: map, isLoading: mapLoading } = useQuery({
    queryKey: ["course-map", courseId],
    queryFn: () => studentApi.courseMap(courseId),
    enabled: !!courseId && !isConcours && diagnosticDone && !justFinished,
  });
  const hasRoute = (map?.route?.length ?? 0) > 0;

  const reload = () => {
    setJustFinished(true);
    setRedo(false);
    qc.invalidateQueries({ queryKey: ["diagnostic", courseId] });
  };

  // Cursos de concursos (DIAN/SENA): sin diagnóstico, navegación por bloques
  if (isConcours) {
    return <ConcoursEntry courseId={courseId} courseName={courseName} />;
  }

  if (isLoading) {
    return (
      <div className="lue-dx">
        <div className="dx-body">
          <div className="dx-center" style={{ textAlign: "center", color: "var(--mute)" }}>
            Cargando materia…
          </div>
        </div>
      </div>
    );
  }
  if (isError || !data) {
    return (
      <div className="lue-dx">
        <div className="dx-body">
          <div className="dx-center" style={{ textAlign: "center", color: "#f87171" }} role="alert">
            No se pudo cargar la materia.
            {/* Spec 001 FR-020f: a failed load offers to try again or go back, never a dead end. */}
            <div style={{ display: "flex", gap: 12, justifyContent: "center", marginTop: 16 }}>
              <button className="dx-btn" onClick={() => refetch()}>
                Reintentar
              </button>
              <button className="dx-link" onClick={() => navigate("/student/courses")}>
                Volver a materias
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (diagnosticDone && !justFinished && hasRoute) {
    return <Navigate to={`/student/course/${courseId}/map`} replace />;
  }
  if (diagnosticDone && !justFinished && mapLoading) {
    return (
      <div className="lue-dx">
        <div className="dx-body">
          <div className="dx-center" style={{ textAlign: "center", color: "var(--mute)" }}>
            Cargando materia…
          </div>
        </div>
      </div>
    );
  }

  if (data.completed && data.result && !redo) {
    return (
      <CourseHub
        courseId={courseId}
        courseName={courseName}
        result={data.result}
        onRedo={() => {
          setRedo(true);
          qc.invalidateQueries({ queryKey: ["diagnostic", courseId, true] });
        }}
      />
    );
  }

  return (
    <Diagnostic
      courseId={courseId}
      courseName={courseName}
      questions={data.questions ?? []}
      onDone={reload}
      onExit={() => navigate("/student/courses")}
    />
  );
}
