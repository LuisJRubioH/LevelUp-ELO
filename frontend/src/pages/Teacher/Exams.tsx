/**
 * pages/Teacher/Exams.tsx — Exámenes (rediseño)
 * =============================================
 * Gestión de plantillas de examen + asignación a grupos. Reskin al diseño
 * del console (.lue-tc); la lógica real (templates, catálogo de ítems,
 * asignaciones con ventana de tiempo) se conserva intacta.
 */

import { Icon } from "../../components/ui/Icon";
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { MathText } from "../../components/Math/MathContent";
import { resolveImageUrl } from "../../api/client";
import { OpenAnswersDrawer } from "./OpenAnswersDrawer";
import { ClassificationDrawer } from "./ClassificationDrawer";
import { OrganizersDialog } from "./OrganizersDialog";
import { PaperDrawer } from "./PaperDrawer";
import "./MyItems.css";
import { useAuthStore } from "../../stores/authStore";
import {
  teacherApi,
  type ExamAssignment,
  type ExamResults,
  type ExamTemplate,
  type Group,
  type ItemCatalogEntry,
  type OpenQuestionInput,
  type TieRule,
} from "../../api/teacher";

type Tab = "list" | "form";

/** Spec 006 FR-060: what is saved — empty answer lines dropped, a kind's other field emptied. */
const cleanOpen = (questions: OpenQuestionInput[]): OpenQuestionInput[] =>
  questions.map((q) => ({
    ...q,
    accepted_answers: q.kind === "short" ? q.accepted_answers.map((a) => a.trim()).filter(Boolean) : [],
    reference_solution: q.kind === "procedure" ? q.reference_solution : "",
  }));
interface Course {
  id: string;
  name: string;
  block: string;
}

const accColor = (a: number) => (a >= 80 ? "#34d399" : a >= 60 ? "#fbbf24" : "#f87171");

/* ── drawer de resultados del examen ─────────────────────────────────────── */
function ExamResultsDrawer({ template, onClose }: { template: ExamTemplate; onClose: () => void }) {
  const [data, setData] = useState<ExamResults | null>(null);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");

  useEffect(() => {
    let alive = true;
    teacherApi
      .examResults(template.id)
      .then((d) => alive && setData(d))
      .catch(() => alive && setErr("No se pudieron cargar los resultados."))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, [template.id]);

  return (
    <div className="grp-backdrop" onClick={onClose}>
      <aside className="grp-drawer" onClick={(e) => e.stopPropagation()} role="dialog" aria-label="Resultados del examen">
        <div className="gd-head">
          <div className="gd-htop">
            <span className="gd-ic" style={{ background: "var(--accent)" }}>
              <Icon name="chart" size={22} />
            </span>
            <button className="gd-x" onClick={onClose} aria-label="Cerrar">
              ✕
            </button>
          </div>
          <h2>{template.title}</h2>
          <p className="gd-sub">Análisis de resultados</p>
        </div>

        {loading ? (
          <div className="gd-section">
            <p style={{ color: "var(--mute)", fontSize: 13 }}>Cargando…</p>
          </div>
        ) : err ? (
          <div className="gd-section">
            <p style={{ color: "#f87171", fontSize: 13 }}>{err}</p>
          </div>
        ) : !data || data.n_sessions === 0 ? (
          <div className="gd-section">
            <p style={{ color: "var(--mute)", fontSize: 13.5, lineHeight: 1.5 }}>
              Aún nadie ha presentado este examen. Cuando tus estudiantes lo respondan, aquí verás la pregunta
              más acertada, la más fallada y el tema a reforzar.
            </p>
          </div>
        ) : (
          <>
            <div className="gd-stats">
              <div className="gds">
                <span className="l">Presentaciones</span>
                <b>{data.n_sessions}</b>
              </div>
              <div className="gds">
                <span className="l">Estudiantes</span>
                <b>{data.n_students}</b>
              </div>
              <div className="gds">
                <span className="l">Nota promedio</span>
                <b style={{ color: accColor(data.avg_score) }}>{data.avg_score}%</b>
              </div>
            </div>

            <div className="gd-section">
              <h4>Resumen</h4>
              <div className="ex-res-hl">
                <div className="ex-hl good">
                  <span className="hl-l">Más acertada</span>
                  <span className="hl-v">{data.best_question ? `${data.best_question.accuracy}%` : "—"}</span>
                  {data.best_question && <span className="hl-s"><MathText text={data.best_question.content} /></span>}
                </div>
                <div className="ex-hl bad">
                  <span className="hl-l">Más fallada</span>
                  <span className="hl-v">{data.worst_question ? `${data.worst_question.accuracy}%` : "—"}</span>
                  {data.worst_question && <span className="hl-s"><MathText text={data.worst_question.content} /></span>}
                </div>
                <div className="ex-hl warn">
                  <span className="hl-l">Tema a reforzar</span>
                  <span className="hl-v" style={{ fontSize: 15 }}>
                    {data.reinforce_topic ? data.reinforce_topic.topic : "—"}
                  </span>
                  {data.reinforce_topic && <span className="hl-s">{data.reinforce_topic.accuracy}% de acierto</span>}
                </div>
              </div>
            </div>

            <div className="gd-section">
              <h4>Por pregunta</h4>
              {data.questions.map((q) => (
                <div className="ex-qstat" key={q.item_id}>
                  <div className="q-main">
                    <div className="q-txt"><MathText text={q.content} /></div>
                    <div className="q-meta">
                      {q.topic ?? "—"} · {q.correct}/{q.total} correctas
                    </div>
                  </div>
                  <div className="q-acc">
                    <b style={{ color: accColor(q.accuracy) }}>{q.accuracy}%</b>
                    <div className="q-bar">
                      <i style={{ width: q.accuracy + "%", background: accColor(q.accuracy) }} />
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {(data.students ?? []).length > 0 && (
              <div className="gd-section">
                <h4>Por estudiante</h4>
                <p className="ex-res-note">
                  {(data.max_attempts ?? 1) === 1
                    ? "Primer intento de cada estudiante tuyo."
                    : "El intento con la mejor nota de cada estudiante tuyo."}
                  {(data.open_weight ?? 0) > 0 &&
                    ` La nota pesa las abiertas en ${data.open_weight} % y la opción múltiple en ${100 - (data.open_weight ?? 0)} %.`}
                  {data.practice && " Simulacro: no cuenta para la clasificación."}
                </p>
                {(data.students ?? []).map((st) => (
                  <div className="ex-stu" key={st.user_id}>
                    <div className="s-head">
                      <b>{st.name}</b>
                      {st.grade !== undefined && st.grade !== st.score_pct ? (
                        <span style={{ color: accColor(st.grade) }}>
                          Nota {st.grade}%{st.grade_pending ? " (pendiente)" : ""} · OM {st.score_pct}%
                        </span>
                      ) : (
                        <span style={{ color: accColor(st.score_pct) }}>
                          {st.score_pct}%{st.grade_pending ? " (pendiente)" : ""}
                        </span>
                      )}
                      {(st.attempts ?? 1) > 1 && (
                        <span className="ex-res-note">{st.attempts} intentos</span>
                      )}
                    </div>
                    <ol className="s-answers">
                      {st.answers.map((a, i) => (
                        <li key={a.item_id} className={a.is_correct ? "ok" : "bad"}>
                          <span aria-hidden="true">{a.is_correct ? "✓" : "✗"}</span>
                          <span className="sr-only">{a.is_correct ? "Correcta" : "Incorrecta"}</span>
                          <span className="n">P{i + 1}</span>
                          <span className="o">{a.selected_option ? <MathText text={a.selected_option} /> : "Sin responder"}</span>
                        </li>
                      ))}
                    </ol>
                  </div>
                ))}
              </div>
            )}

            {data.topics.length > 0 && (
              <div className="gd-section">
                <h4>Por tópico</h4>
                {data.topics.map((tp) => (
                  <div className="mastery-row" key={tp.topic}>
                    <div className="ml">{tp.topic}</div>
                    <div className="mbar">
                      <i style={{ width: tp.accuracy + "%", background: accColor(tp.accuracy) }} />
                    </div>
                    <div className="mv">{tp.accuracy}%</div>
                  </div>
                ))}
              </div>
            )}
          </>
        )}
      </aside>
    </div>
  );
}

export function TeacherExams() {
  const [tab, setTab] = useState<Tab>("list");
  const [courses, setCourses] = useState<Course[]>([]);
  const [filterCourse, setFilterCourse] = useState<string>("");
  const [templates, setTemplates] = useState<ExamTemplate[]>([]);
  // The course whose templates arrived last: the list is loading until it is the chosen one.
  const [templatesFor, setTemplatesFor] = useState<string | null>(null);
  const [error, setError] = useState("");

  const [editing, setEditing] = useState<ExamTemplate | null>(null);
  const [formCourseId, setFormCourseId] = useState("");
  const [formTitle, setFormTitle] = useState("");
  const [formTime, setFormTime] = useState(20);
  // Spec 006 IN: attempts (0 = unlimited), practice test and the open questions' weight (%).
  const [formAttempts, setFormAttempts] = useState(1);
  const [formPractice, setFormPractice] = useState(false);
  const [formWeight, setFormWeight] = useState(0);
  // Spec 006 SO: items each attempt draws from the template (0 = every item).
  const [formDraw, setFormDraw] = useState(0);
  // Spec 006 CL: quota per institution and grade, tie rule, previous phase.
  const [formQuota, setFormQuota] = useState(0);
  const [formTieRule, setFormTieRule] = useState<TieRule>("all");
  const [formPrevious, setFormPrevious] = useState<number | null>(null);
  const [formItemIds, setFormItemIds] = useState<string[]>([]);
  // Spec 006 FR-060: open questions, each with the reference solution the AI grades against.
  const [formOpen, setFormOpen] = useState<OpenQuestionInput[]>([]);
  const [catalogFetched, setCatalog] = useState<ItemCatalogEntry[]>([]);
  // As with the templates: the catalog is loading until the form's course is the one that arrived.
  const [catalogFor, setCatalogFor] = useState<string | null>(null);
  const [filterTopic, setFilterTopic] = useState("");
  // Spec 008 FR-172: the catalogue shows Oulad's bank or the teacher's own questions.
  const [ownBank, setOwnBank] = useState(false);
  const [saving, setSaving] = useState(false);

  const [assigningTo, setAssigningTo] = useState<ExamTemplate | null>(null);
  const [groups, setGroups] = useState<Group[]>([]);
  const [assignments, setAssignments] = useState<ExamAssignment[]>([]);
  const [assignGroupIds, setAssignGroupIds] = useState<number[]>([]);
  const [assignStartsAt, setAssignStartsAt] = useState("");
  const [assignEndsAt, setAssignEndsAt] = useState("");
  const [assignSaving, setAssignSaving] = useState(false);
  const [assignError, setAssignError] = useState("");
  // Spec 006 FR-138: what the last saved assignment did, said after saving.
  const [assignDone, setAssignDone] = useState("");
  const [resultsFor, setResultsFor] = useState<ExamTemplate | null>(null);
  // Spec 006 FR-065: the template whose open answers the teacher is reviewing.
  const [reviewFor, setReviewFor] = useState<ExamTemplate | null>(null);
  const [classifyFor, setClassifyFor] = useState<ExamTemplate | null>(null);
  // Spec 006 TB: the final's tests the board shows.
  const [boardOpen, setBoardOpen] = useState(false);
  const [boardIds, setBoardIds] = useState<number[]>([]);
  // Spec 006 OR: the template whose co-organisers its author is choosing.
  const [organizersFor, setOrganizersFor] = useState<ExamTemplate | null>(null);
  // Spec 006 PA: the final's sheets on paper, an extraordinary plan.
  const [paperFor, setPaperFor] = useState<ExamTemplate | null>(null);
  const myId = useAuthStore((s) => s.user?.user_id);

  useEffect(() => {
    // Spec 006 FR-138: the list opens on a course of the teacher's own groups, if she has one.
    Promise.all([teacherApi.allCourses(), teacherApi.groups().catch(() => [] as Group[])])
      .then(([cs, grps]) => {
        setCourses(cs);
        const own = (Array.isArray(grps) ? grps : [])
          .map((g) => g.course_id)
          .find((id) => id && cs.some((c) => c.id === id));
        if (cs.length && !filterCourse) setFilterCourse(own ?? cs[0].id);
      })
      .catch(() => setError("No se pudieron cargar los cursos."));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const loading = !!filterCourse && templatesFor !== filterCourse;
  useEffect(() => {
    if (!filterCourse) return;
    let alive = true;
    teacherApi
      .examTemplates(filterCourse)
      .then((list) => {
        if (!alive) return;
        setTemplates(list);
        setError("");
      })
      .catch(() => alive && setError("No se pudieron cargar los exámenes."))
      .finally(() => alive && setTemplatesFor(filterCourse));
    return () => {
      alive = false;
    };
  }, [filterCourse]);

  const catalog = useMemo(
    () => (formCourseId ? catalogFetched : []),
    [formCourseId, catalogFetched]
  );
  const catalogLoading = !!formCourseId && catalogFor !== formCourseId;
  useEffect(() => {
    if (!formCourseId) return;
    let alive = true;
    teacherApi
      .itemsCatalog(formCourseId)
      .then((list) => alive && setCatalog(list))
      .catch(() => alive && setError("No se pudo cargar el catálogo de preguntas."))
      .finally(() => alive && setCatalogFor(formCourseId));
    return () => {
      alive = false;
    };
  }, [formCourseId]);

  const bank = useMemo(() => catalog.filter((it) => !!it.own === ownBank), [catalog, ownBank]);
  const topics = useMemo(() => {
    const s = new Set<string>();
    bank.forEach((it) => s.add(it.topic));
    return Array.from(s).sort();
  }, [bank]);

  const filteredCatalog = useMemo(
    () => (filterTopic ? bank.filter((it) => it.topic === filterTopic) : bank),
    [bank, filterTopic]
  );
  const ownChosen = useMemo(() => {
    const own = new Set(catalog.filter((it) => it.own).map((it) => it.id));
    return formItemIds.filter((id) => own.has(id)).length;
  }, [catalog, formItemIds]);

  const toggleItem = (id: string) =>
    setFormItemIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));

  // Spec 006 FR-137: the form's values as one string, to tell an unsaved change from the values the
  // form opened with («baseline», null when no form is open).
  const formSnapshot = (v: {
    course: string;
    title: string;
    time: number;
    attempts: number;
    practice: boolean;
    weight: number;
    draw: number;
    quota: number;
    tie: TieRule;
    previous: number | null;
    items: string[];
    open: OpenQuestionInput[];
  }) => JSON.stringify(v);
  const [baseline, setBaseline] = useState<string | null>(null);
  const dirty =
    baseline !== null &&
    formSnapshot({
      course: formCourseId,
      title: formTitle,
      time: formTime,
      attempts: formAttempts,
      practice: formPractice,
      weight: formWeight,
      draw: formDraw,
      quota: formQuota,
      tie: formTieRule,
      previous: formPrevious,
      items: formItemIds,
      open: formOpen,
    }) !== baseline;

  // Spec 006 FR-137: an unsaved change is dropped only once the teacher says so.
  const confirmDiscard = () =>
    !dirty || confirm("Tienes cambios sin guardar en el examen. ¿Descartarlos?");

  const startCreate = () => {
    if (!confirmDiscard()) return;
    const course = filterCourse || courses[0]?.id || "";
    setEditing(null);
    setFormCourseId(course);
    setFormTitle("");
    setFormTime(20);
    setFormAttempts(1);
    setFormPractice(false);
    setFormWeight(0);
    setFormDraw(0);
    setFormQuota(0);
    setFormTieRule("all");
    setFormPrevious(null);
    setFormItemIds([]);
    setFormOpen([]);
    setFilterTopic("");
    setOwnBank(false);
    setBaseline(
      formSnapshot({
        course,
        title: "",
        time: 20,
        attempts: 1,
        practice: false,
        weight: 0,
        draw: 0,
        quota: 0,
        tie: "all",
        previous: null,
        items: [],
        open: [],
      }),
    );
    setTab("form");
  };

  const startEdit = (tpl: ExamTemplate) => {
    if (!confirmDiscard()) return;
    const open = (tpl.open_questions ?? []).map((q) => ({
      kind: q.kind,
      statement: q.statement,
      accepted_answers: q.accepted_answers,
      reference_solution: q.reference_solution,
    }));
    setEditing(tpl);
    setFormCourseId(tpl.course_id);
    setFormTitle(tpl.title);
    setFormTime(tpl.time_limit_min);
    setFormAttempts(tpl.max_attempts ?? 1);
    setFormPractice(tpl.practice ?? false);
    setFormWeight(tpl.open_weight ?? 0);
    setFormDraw(tpl.draw_count ?? 0);
    setFormQuota(tpl.quota ?? 0);
    setFormTieRule(tpl.tie_rule ?? "all");
    setFormPrevious(tpl.previous_template_id ?? null);
    setFormItemIds(tpl.item_ids);
    setFormOpen(open);
    setFilterTopic("");
    setOwnBank(false);
    setBaseline(
      formSnapshot({
        course: tpl.course_id,
        title: tpl.title,
        time: tpl.time_limit_min,
        attempts: tpl.max_attempts ?? 1,
        practice: tpl.practice ?? false,
        weight: tpl.open_weight ?? 0,
        draw: tpl.draw_count ?? 0,
        quota: tpl.quota ?? 0,
        tie: tpl.tie_rule ?? "all",
        previous: tpl.previous_template_id ?? null,
        items: tpl.item_ids,
        open,
      }),
    );
    setTab("form");
  };

  // Spec 006 FR-137: the form's tab goes back to the exam being created or edited, as it was; only
  // with no form open does it start a new one.
  const openFormTab = () => {
    if (tab === "form") return;
    if (baseline !== null) setTab("form");
    else startCreate();
  };

  // Spec 006 FR-137: «Cancelar» closes the form, asking first when it has unsaved changes.
  const cancelForm = () => {
    if (!confirmDiscard()) return;
    setBaseline(null);
    setEditing(null);
    setTab("list");
  };

  const archive = async (tpl: ExamTemplate) => {
    if (!confirm(`¿Archivar "${tpl.title}"?`)) return;
    try {
      await teacherApi.archiveExamTemplate(tpl.id);
      setTemplates((prev) => prev.filter((x) => x.id !== tpl.id));
    } catch {
      setError("No se pudo archivar el examen.");
    }
  };

  // Spec 006 OR (FR-112): a co-organiser leaves a test.
  const leave = async (tpl: ExamTemplate) => {
    if (myId === undefined || !confirm(`¿Dejar de coorganizar "${tpl.title}"?`)) return;
    try {
      await teacherApi.removeOrganizer(tpl.id, myId);
      setTemplates((prev) => prev.filter((x) => x.id !== tpl.id));
    } catch {
      setError("No se pudo dejar la prueba.");
    }
  };

  const duplicate = async (tpl: ExamTemplate) => {
    try {
      const copy = await teacherApi.duplicateExamTemplate(tpl.id);
      setTemplates((prev) => [copy, ...prev]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo duplicar el examen.");
    }
  };

  const openAssign = async (tpl: ExamTemplate) => {
    setAssigningTo(tpl);
    setAssignError("");
    setAssignDone("");
    setAssignGroupIds([]);
    setAssignStartsAt("");
    setAssignEndsAt("");
    try {
      const [grps, assigns] = await Promise.all([teacherApi.groups(), teacherApi.listAssignments(tpl.id)]);
      setGroups(grps);
      setAssignments(assigns);
    } catch {
      setAssignError("No se pudieron cargar las asignaciones.");
    }
  };

  const closeAssign = () => {
    setAssigningTo(null);
    setAssignments([]);
    setAssignGroupIds([]);
    setAssignStartsAt("");
    setAssignEndsAt("");
    setAssignError("");
    setAssignDone("");
  };

  const submitAssignments = async () => {
    if (!assigningTo || assignGroupIds.length === 0) {
      setAssignError("Selecciona al menos un grupo.");
      return;
    }
    const chosen = groups.filter((g) => assignGroupIds.includes(g.group_id)).map((g) => g.name);
    // Spec 006 FR-138: with no start, the test opens at once; the teacher confirms that first.
    if (
      !assignStartsAt &&
      !confirm(
        `Sin fecha de inicio, el examen queda abierto ya para ${chosen.join(", ")}. ¿Asignarlo así?`,
      )
    )
      return;
    setAssignSaving(true);
    setAssignError("");
    setAssignDone("");
    try {
      const updated = await teacherApi.createAssignments(assigningTo.id, {
        group_ids: assignGroupIds,
        starts_at: assignStartsAt ? new Date(assignStartsAt).toISOString() : null,
        ends_at: assignEndsAt ? new Date(assignEndsAt).toISOString() : null,
      });
      setAssignments(updated);
      // An assigned template is no longer a draft (spec 006 FR-030).
      setTemplates((prev) => prev.map((t) => (t.id === assigningTo.id ? { ...t, assigned: true } : t)));
      setAssignGroupIds([]);
      setAssignStartsAt("");
      setAssignEndsAt("");
      setAssignDone(`Listo: asignado a ${chosen.join(", ")}.`);
    } catch (e) {
      setAssignError(e instanceof Error ? e.message : "No se pudo guardar la asignación.");
    } finally {
      setAssignSaving(false);
    }
  };

  const removeAssignment = async (assignmentId: number) => {
    if (!assigningTo) return;
    if (!confirm("¿Quitar esta asignación?")) return;
    try {
      await teacherApi.deleteAssignment(assigningTo.id, assignmentId);
      setAssignments((prev) => prev.filter((a) => a.id !== assignmentId));
    } catch {
      setAssignError("No se pudo quitar la asignación.");
    }
  };

  const fmtDT = (iso: string | null) =>
    !iso
      ? "—"
      : new Date(iso).toLocaleString(undefined, {
          year: "numeric",
          month: "short",
          day: "2-digit",
          hour: "2-digit",
          minute: "2-digit",
        });

  const submitForm = async () => {
    if (!formTitle.trim() || !formCourseId || formItemIds.length === 0) {
      setError("Completa título, curso y al menos una pregunta.");
      return;
    }
    if (formOpen.some((q) => !q.statement.trim())) {
      setError("Cada pregunta abierta necesita su enunciado.");
      return;
    }
    if (formDraw > formItemIds.length) {
      setError("No se pueden sortear más preguntas de las que tiene la plantilla.");
      return;
    }
    if (formOpen.some((q) => q.kind === "short" && q.accepted_answers.every((a) => !a.trim()))) {
      setError("Cada pregunta de respuesta corta necesita al menos una respuesta aceptada.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      if (editing) {
        await teacherApi.updateExamTemplate(editing.id, {
          title: formTitle,
          time_limit_min: formTime,
          item_ids: formItemIds,
          open_questions: cleanOpen(formOpen),
          max_attempts: formAttempts,
          practice: formPractice,
          open_weight: formWeight,
          draw_count: formDraw,
          quota: formQuota,
          tie_rule: formTieRule,
          previous_template_id: formPrevious,
        });
      } else {
        await teacherApi.createExamTemplate({
          course_id: formCourseId,
          title: formTitle,
          time_limit_min: formTime,
          item_ids: formItemIds,
          open_questions: cleanOpen(formOpen),
          max_attempts: formAttempts,
          practice: formPractice,
          open_weight: formWeight,
          draw_count: formDraw,
          quota: formQuota,
          tie_rule: formTieRule,
          previous_template_id: formPrevious,
        });
      }
      const updated = await teacherApi.examTemplates(filterCourse);
      setTemplates(updated);
      setBaseline(null);
      setEditing(null);
      setTab("list");
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo guardar el examen.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <div className="tc-head">
        <div className="ttl">
          <h1>Exámenes</h1>
          <p>Arma plantillas de examen con preguntas calibradas y asígnalas a tus grupos con ventana de tiempo.</p>
        </div>
        <div className="head-side">
          <button className="btn-soft" aria-expanded={boardOpen} onClick={() => setBoardOpen((v) => !v)}>
            Tablero de la final
          </button>
        </div>
      </div>

      {boardOpen && (
        <section className="fb-picker" aria-label="Tablero de la final">
          <p>
            Elige las pruebas de la final (una por grado) y abre el tablero en otra pestaña para proyectarlo.
            Muestra a cada finalista solo con un código; los nombres aparecen en la premiación.
          </p>
          <div className="fb-picks">
            {templates
              .filter((t) => !t.practice)
              .map((t) => (
                <label key={t.id} className="ex-check">
                  <input
                    type="checkbox"
                    checked={boardIds.includes(t.id)}
                    onChange={(e) =>
                      setBoardIds((ids) =>
                        e.target.checked ? [...ids, t.id] : ids.filter((id) => id !== t.id),
                      )
                    }
                  />{" "}
                  {t.title}
                </label>
              ))}
          </div>
          <a
            className={"btn-pri" + (boardIds.length ? "" : " disabled")}
            aria-disabled={!boardIds.length}
            href={boardIds.length ? `/teacher/board?templates=${boardIds.join(",")}` : undefined}
            target="_blank"
            rel="noopener"
          >
            Abrir tablero
          </a>
        </section>
      )}

      <div className="view-tabs">
        <button className={tab === "list" ? "on" : ""} onClick={() => setTab("list")}>
          Mis exámenes
        </button>
        <button className={tab === "form" ? "on" : ""} onClick={openFormTab}>
          {editing ? "Editar examen" : "Crear examen"}
        </button>
      </div>

      {error && <div className="auth-msg error" style={{ marginBottom: 16 }}>{error}</div>}

      {/* ── LISTA ─────────────────────────────────────────────────────────── */}
      {tab === "list" && (
        <>
          <div className="ex-toolbar">
            <label className="gm-field">
              <span>Curso</span>
              <select value={filterCourse} onChange={(e) => setFilterCourse(e.target.value)}>
                {courses.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
            <button className="btn-pri" onClick={startCreate}>
              Crear examen
            </button>
          </div>

          {loading ? (
            <div className="tc-soon">
              <div className="box">
                <div className="em-ic">⏳</div>
                <h2>Cargando…</h2>
              </div>
            </div>
          ) : templates.length === 0 ? (
            <div className="panel">
              <div className="empty">
                <div className="em-ic"><Icon name="exams" size={30} /></div>
                <p>No hay exámenes en este curso. Crea el primero.</p>
              </div>
            </div>
          ) : (
            <div className="ex-grid">
              {templates.map((tpl) => (
                <div className="ex-card" key={tpl.id}>
                  <h3>
                    {tpl.title}
                    {!tpl.assigned && (
                      <span className="ex-badge draft" title="Sin asignar: ningún estudiante lo ve">
                        Borrador
                      </span>
                    )}
                    {tpl.locked && (
                      <span className="ex-badge locked" title="Sus preguntas ya no cambian">
                        Ya presentado
                      </span>
                    )}
                    {tpl.role === "organizer" && (
                      <span className="ex-badge" title="Calificas y ves sus resultados; no la editas">
                        Coorganizas · de {tpl.author_name ?? "otra docente"}
                      </span>
                    )}
                  </h3>
                  <div className="ex-meta">
                    <span>
                      {(tpl.draw_count ?? 0) > 0
                        ? `Sortea ${tpl.draw_count} de ${tpl.item_ids.length} preguntas`
                        : `${tpl.item_ids.length} ${tpl.item_ids.length === 1 ? "pregunta" : "preguntas"}`}
                    </span>
                    <i />
                    <span>{tpl.time_limit_min} min</span>
                    <i />
                    <span>
                      {tpl.practice
                        ? "Simulacro"
                        : (tpl.max_attempts ?? 1) === 0
                          ? "Intentos ilimitados"
                          : `${tpl.max_attempts ?? 1} ${(tpl.max_attempts ?? 1) === 1 ? "intento" : "intentos"}`}
                    </span>
                    <i />
                    <span>{String(tpl.created_at).slice(0, 10)}</span>
                  </div>
                  <div className="ex-actions">
                    <button className="ex-act results" onClick={() => setResultsFor(tpl)}>
                      Resultados
                    </button>
                    {!tpl.practice && (
                      <button className="ex-act results" onClick={() => setClassifyFor(tpl)}>
                        Clasificación
                      </button>
                    )}
                    {(tpl.open_questions?.length ?? 0) > 0 && (
                      <button className="ex-act results" onClick={() => setReviewFor(tpl)}>
                        Revisar abiertas
                      </button>
                    )}
                    {!tpl.practice && (
                      <button className="ex-act results" onClick={() => setPaperFor(tpl)}>
                        Hojas en papel
                      </button>
                    )}
                    {tpl.role === "organizer" ? (
                      <button className="ex-act archive" onClick={() => leave(tpl)}>
                        Dejar de coorganizar
                      </button>
                    ) : (
                      <>
                        <button className="ex-act assign" onClick={() => openAssign(tpl)}>
                          Asignar
                        </button>
                        <button className="ex-act edit" onClick={() => startEdit(tpl)}>
                          Editar
                        </button>
                        <button className="ex-act edit" onClick={() => setOrganizersFor(tpl)}>
                          Coorganizadores
                        </button>
                        {tpl.locked && (
                          <button className="ex-act edit" onClick={() => duplicate(tpl)}>
                            Duplicar
                          </button>
                        )}
                        <button className="ex-act archive" onClick={() => archive(tpl)}>
                          Archivar
                        </button>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {/* ── FORMULARIO ────────────────────────────────────────────────────── */}
      {tab === "form" && (
        <div className="ex-form">
          <div className="ex-config">
            <label className="gm-field">
              <span>Curso</span>
              <select value={formCourseId} onChange={(e) => setFormCourseId(e.target.value)} disabled={!!editing}>
                {courses.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
              {editing && <span className="ex-hint">El curso no se puede cambiar al editar.</span>}
            </label>

            <label className="gm-field">
              <span>Título del examen</span>
              <input value={formTitle} onChange={(e) => setFormTitle(e.target.value)} placeholder="Ej. Parcial de Álgebra" />
            </label>

            <label className="gm-field">
              <span>
                Tiempo límite: <b style={{ color: "var(--accent-soft)" }}>{formTime} min</b>
              </span>
              <input
                type="range"
                min={5}
                max={120}
                step={5}
                value={formTime}
                onChange={(e) => setFormTime(Number(e.target.value))}
                style={{ width: "100%", accentColor: "var(--accent)" }}
              />
            </label>

            <fieldset className="ex-rules" aria-label="Intentos y calificación">
              <legend>Intentos y calificación</legend>
              <label className="gm-field">
                <span>Intentos por estudiante</span>
                <select
                  value={formAttempts}
                  onChange={(e) => setFormAttempts(Number(e.target.value))}
                >
                  {[1, 2, 3, 4, 5].map((n) => (
                    <option key={n} value={n}>
                      {n} {n === 1 ? "intento" : "intentos (cuenta la mejor nota)"}
                    </option>
                  ))}
                  <option value={0}>Ilimitados (cuenta la mejor nota)</option>
                </select>
              </label>
              <label className="ex-check">
                <input
                  type="checkbox"
                  checked={formPractice}
                  onChange={(e) => {
                    setFormPractice(e.target.checked);
                    if (e.target.checked) setFormAttempts(0);
                  }}
                />{" "}
                Simulacro: no cuenta para la clasificación ni para las actas
              </label>
              <label className="gm-field">
                <span>
                  Peso de las preguntas abiertas en la nota:{" "}
                  <b style={{ color: "var(--accent-soft)" }}>{formWeight} %</b>
                </span>
                <input
                  type="range"
                  min={0}
                  max={100}
                  step={5}
                  value={formWeight}
                  onChange={(e) => setFormWeight(Number(e.target.value))}
                  style={{ width: "100%", accentColor: "var(--accent)" }}
                />
              </label>
              <label className="gm-field">
                <span>Preguntas de opción múltiple por intento (0 = todas las seleccionadas)</span>
                <input
                  type="number"
                  min={0}
                  max={formItemIds.length || 60}
                  value={formDraw}
                  onChange={(e) => setFormDraw(Math.max(0, Number(e.target.value) || 0))}
                />
              </label>
              {formDraw > 0 && (
                <p className="ex-open-hint">
                  Cada intento sortea {formDraw} de las {formItemIds.length} preguntas
                  seleccionadas, con dificultad comparable, y una pregunta abierta de cada tipo.
                  {formItemIds.length < formDraw * 3 &&
                    ` Para que dos intentos no se parezcan, selecciona al menos ${formDraw * 3}.`}
                </p>
              )}
              <p className="ex-open-hint">
                La opción múltiple pesa el resto. Dentro de las abiertas, cada pregunta pesa igual.
                Una vez que alguien empieza el examen, esto ya no cambia.
              </p>
            </fieldset>

            {!formPractice && (
              <fieldset className="ex-rules" aria-label="Clasificación">
                <legend>Clasificación</legend>
                <label className="gm-field">
                  <span>Clasifican por institución y grado (0 = solo el orden)</span>
                  <input
                    type="number"
                    min={0}
                    max={50}
                    value={formQuota}
                    onChange={(e) => setFormQuota(Math.max(0, Number(e.target.value) || 0))}
                  />
                </label>
                <label className="gm-field">
                  <span>Empate en el último cupo</span>
                  <select
                    value={formTieRule}
                    onChange={(e) => setFormTieRule(e.target.value as TieRule)}
                  >
                    <option value="all">Clasifican todos los empatados (fase 1)</option>
                    <option value="break">
                      Desempates: abiertas, más difíciles, fase anterior (fase 2 y final)
                    </option>
                  </select>
                </label>
                <label className="gm-field">
                  <span>Fase anterior: solo sus clasificados presentan esta</span>
                  <select
                    value={formPrevious ?? ""}
                    onChange={(e) =>
                      setFormPrevious(e.target.value === "" ? null : Number(e.target.value))
                    }
                  >
                    <option value="">Ninguna</option>
                    {templates
                      .filter((t) => t.id !== editing?.id && !t.practice && t.role !== "organizer")
                      .map((t) => (
                        <option key={t.id} value={t.id}>
                          {t.title}
                        </option>
                      ))}
                  </select>
                </label>
                <p className="ex-open-hint">
                  Se clasifica con la nota que cuenta de cada estudiante, dentro de su institución y
                  grado. Esto se puede cambiar en cualquier momento.
                </p>
              </fieldset>
            )}

            <div className="ex-selected">
              Preguntas seleccionadas: <b>{formItemIds.length}</b>
              {ownChosen > 0 &&
                ` · ${formItemIds.length - ownChosen} de Oulad y ${ownChosen} ${ownChosen === 1 ? "tuya" : "tuyas"}`}
              {formItemIds.length === 0 && <span className="warn">Selecciona al menos una pregunta del catálogo.</span>}
            </div>

            <fieldset className="ex-open" aria-label="Preguntas abiertas">
              <legend>
                Preguntas abiertas <span className="ex-open-count">{formOpen.length}/6</span>
              </legend>
              <p className="ex-open-hint">
                <b>Respuesta corta:</b> una palabra o un número; la plataforma la califica sola y
                acepta formas equivalentes (2,5 = 2.5 = 5/2). <b>Con procedimiento:</b> el
                estudiante sube una foto de su hoja; la IA propone una calificación con la rúbrica
                y la decisión es tuya. El estudiante nunca ve las respuestas ni la solución.
              </p>
              {formOpen.map((q, n) => {
                const update = (patch: Partial<OpenQuestionInput>) =>
                  setFormOpen((prev) => prev.map((x, k) => (k === n ? { ...x, ...patch } : x)));
                return (
                  <div key={n} className="ex-open-q">
                    <label className="gm-field">
                      <span>Tipo de la pregunta abierta {n + 1}</span>
                      <select
                        value={q.kind}
                        onChange={(e) => update({ kind: e.target.value as OpenQuestionInput["kind"] })}
                      >
                        <option value="short">Respuesta corta (palabra o número)</option>
                        <option value="procedure">Con procedimiento (foto, revisión con IA)</option>
                      </select>
                    </label>
                    <label className="gm-field">
                      <span>Enunciado de la pregunta abierta {n + 1}</span>
                      <textarea
                        rows={3}
                        maxLength={4000}
                        value={q.statement}
                        onChange={(e) => update({ statement: e.target.value })}
                      />
                    </label>
                    {q.kind === "short" ? (
                      <label className="gm-field">
                        <span>Respuestas aceptadas {n + 1} (una por línea)</span>
                        <textarea
                          rows={2}
                          value={q.accepted_answers.join("\n")}
                          onChange={(e) =>
                            update({ accepted_answers: e.target.value.split("\n").slice(0, 10) })
                          }
                        />
                      </label>
                    ) : (
                      <label className="gm-field">
                        <span>Solución de referencia {n + 1} (solo para la IA y las docentes)</span>
                        <textarea
                          rows={3}
                          maxLength={4000}
                          value={q.reference_solution}
                          onChange={(e) => update({ reference_solution: e.target.value })}
                        />
                      </label>
                    )}
                    <button
                      type="button"
                      className="btn-soft"
                      onClick={() => setFormOpen((prev) => prev.filter((_, k) => k !== n))}
                    >
                      Quitar pregunta abierta {n + 1}
                    </button>
                  </div>
                );
              })}
              {formOpen.length < 6 && (
                <button
                  type="button"
                  className="btn-soft"
                  onClick={() =>
                    setFormOpen((prev) => [
                      ...prev,
                      { kind: "short", statement: "", accepted_answers: [""], reference_solution: "" },
                    ])
                  }
                >
                  + Agregar pregunta abierta
                </button>
              )}
            </fieldset>

            {/* Spec 006 FR-138: a refusal shows beside the button that met it, not only at the top. */}
            {error && (
              <p role="alert" style={{ color: "#f87171", fontSize: 13, margin: "8px 0 0" }}>
                {error}
              </p>
            )}
            <div className="gm-foot">
              <button className="btn-soft" onClick={cancelForm}>
                Cancelar
              </button>
              <button className="btn-pri" onClick={submitForm} disabled={saving}>
                {saving ? "Guardando…" : editing ? "Guardar cambios" : "Crear examen"}
              </button>
            </div>
          </div>

          <div className="ex-catalog">
            <div className="ex-cat-head">
              <h3>Catálogo de preguntas</h3>
              {topics.length > 0 && (
                <select className="sort-sel" value={filterTopic} onChange={(e) => setFilterTopic(e.target.value)}>
                  <option value="">Todos los tópicos</option>
                  {topics.map((tp) => (
                    <option key={tp} value={tp}>
                      {tp}
                    </option>
                  ))}
                </select>
              )}
            </div>
            <div className="mi-seg ex-bank-tabs" role="group" aria-label="De qué banco">
              {[false, true].map((own) => (
                <button
                  key={String(own)}
                  type="button"
                  className={own === ownBank ? "on" : ""}
                  aria-pressed={own === ownBank}
                  onClick={() => {
                    setOwnBank(own);
                    setFilterTopic("");
                  }}
                >
                  {own ? "Mis preguntas" : "Banco de Oulad"}
                </button>
              ))}
            </div>
            {catalogLoading ? (
              <p style={{ color: "var(--mute)", fontSize: 13 }}>Cargando…</p>
            ) : filteredCatalog.length === 0 ? (
              <p style={{ color: "var(--mute)", fontSize: 13 }}>
                {ownBank ? (
                  <>
                    Todavía no tienes preguntas completas de este curso.{" "}
                    <Link to="/teacher/my-items" target="_blank" rel="noopener">Abrir Mis preguntas</Link>
                  </>
                ) : (
                  "Sin preguntas para este curso."
                )}
              </p>
            ) : (
              <div className="ex-cat-list">
                {filteredCatalog.map((it) => {
                  const checked = formItemIds.includes(it.id);
                  const order = checked ? formItemIds.indexOf(it.id) + 1 : null;
                  return (
                    <div
                      key={it.id}
                      className={"ex-item" + (checked ? " on" : "")}
                      onClick={() => toggleItem(it.id)}
                    >
                      <div className="ex-item-top">
                        <span className="ex-item-meta">
                          {it.topic} · dif {Math.round(it.difficulty)}
                        </span>
                        {order && <span className="ex-item-order">#{order}</span>}
                      </div>
                      <div className={it.image_url ? "ex-item-own" : undefined}>
                        <p>
                          <MathText text={it.content} />
                        </p>
                        {it.image_url && (
                          <img className="mi-thumb" src={resolveImageUrl(it.image_url)} alt="" loading="lazy" />
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── MODAL DE ASIGNACIÓN ───────────────────────────────────────────── */}
      {assigningTo && (
        <div className="grp-backdrop center" onClick={closeAssign}>
          <div
            className="grp-modal"
            style={{ width: "min(560px, 100%)" }}
            onClick={(e) => e.stopPropagation()}
            role="dialog"
            aria-label="Asignar examen"
          >
            <div className="gm-head">
              <h3>Asignar examen</h3>
              <button className="gd-x" onClick={closeAssign} aria-label="Cerrar">
                ✕
              </button>
            </div>
            <p className="gm-sub">{assigningTo.title}</p>

            {assignError && <p className="gm-err">{assignError}</p>}

            <div style={{ marginBottom: 18 }}>
              <span className="xp-lbl">Asignaciones actuales</span>
              {assignments.length === 0 ? (
                <p style={{ color: "var(--mute)", fontSize: 12.5 }}>Aún no está asignado a ningún grupo.</p>
              ) : (
                <div className="ex-assign-list">
                  {assignments.map((a) => (
                    <div className="ex-assign-row" key={a.id}>
                      <div>
                        <div className="ar-b inline-flex items-center gap-1.5"><Icon name="groups" size={16} /> {a.group_name}</div>
                        <div className="ar-when">
                          {fmtDT(a.starts_at)} · hasta {fmtDT(a.ends_at)}
                        </div>
                      </div>
                      <button className="ar-x" onClick={() => removeAssignment(a.id)} aria-label="Quitar">
                        ✕
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <span className="xp-lbl">Nueva asignación</span>
            <label className="gm-field">
              <span>Grupos</span>
              {groups.length === 0 ? (
                <p style={{ color: "var(--mute)", fontSize: 12.5 }}>No tienes grupos disponibles.</p>
              ) : (
                <div className="ex-grp-list">
                  {groups.map((g) => (
                    <label key={g.group_id} className="ex-grp-opt">
                      <input
                        type="checkbox"
                        checked={assignGroupIds.includes(g.group_id)}
                        onChange={() =>
                          setAssignGroupIds((prev) =>
                            prev.includes(g.group_id)
                              ? prev.filter((id) => id !== g.group_id)
                              : [...prev, g.group_id]
                          )
                        }
                      />
                      <span>{g.name}</span>
                      <span className="cnt">{g.student_count} est.</span>
                    </label>
                  ))}
                </div>
              )}
            </label>

            <div className="ex-dt-grid">
              <label className="gm-field">
                <span>Inicio</span>
                <input type="datetime-local" value={assignStartsAt} onChange={(e) => setAssignStartsAt(e.target.value)} />
                <span className="ex-hint">Vacío = disponible ya.</span>
              </label>
              <label className="gm-field">
                <span>Fin</span>
                <input type="datetime-local" value={assignEndsAt} onChange={(e) => setAssignEndsAt(e.target.value)} />
                <span className="ex-hint">Vacío = sin cierre.</span>
              </label>
            </div>

            {assignDone && (
              <p role="status" style={{ color: "var(--ok, #22c55e)", fontSize: 13, margin: "8px 0 0" }}>
                {assignDone}
              </p>
            )}
            <div className="gm-foot">
              <button className="btn-soft" onClick={closeAssign}>
                Cerrar
              </button>
              <button className="btn-pri" onClick={submitAssignments} disabled={assignSaving || assignGroupIds.length === 0}>
                {assignSaving ? "Guardando…" : "Guardar asignación"}
              </button>
            </div>
          </div>
        </div>
      )}

      {reviewFor && <OpenAnswersDrawer template={reviewFor} onClose={() => setReviewFor(null)} />}
      {classifyFor && (
        <ClassificationDrawer template={classifyFor} onClose={() => setClassifyFor(null)} />
      )}
      {resultsFor && (
        <ExamResultsDrawer template={resultsFor} onClose={() => setResultsFor(null)} />
      )}
      {organizersFor && (
        <OrganizersDialog
          template={organizersFor}
          others={templates.filter((t) => t.id !== organizersFor.id && t.role !== "organizer")}
          onClose={() => setOrganizersFor(null)}
        />
      )}
      {paperFor && <PaperDrawer template={paperFor} onClose={() => setPaperFor(null)} />}
    </>
  );
}
