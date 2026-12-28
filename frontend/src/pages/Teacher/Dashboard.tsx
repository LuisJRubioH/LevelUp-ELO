/**
 * pages/Teacher/Dashboard.tsx — Panel Docente (rediseño)
 * ======================================================
 * Portado de docs/redesign/source/teacher-dashboard.jsx, alimentado con
 * datos REALES de teacherApi.dashboard() + teacherApi.metrics().
 * Vistas: Estudiantes (tabla) · Ranking (podio + lista) · Métricas
 * (dominio por tópico, distribución de ELO, actividad, atención).
 * Estilos en TeacherConsole.css (.lue-tc).
 *
 * Pendiente (re-integrar del dashboard previo): drawer de detalle de
 * estudiante + análisis pedagógico con IA.
 */

import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { SubtopicReport } from "../../components/Study/SubtopicReport";
import { LeagueReport } from "../../components/Study/LeagueReport";
import { useMutation, useQuery } from "@tanstack/react-query";
import { RankPill } from "../../components/ELO/RankBadge";
import {
  teacherApi,
  type AttentionReason,
  type ConsoleBasis,
  type ConsoleFigures,
  type ConsoleWindow,
  type StudentSummary,
} from "../../api/teacher";
import { useSettingsStore } from "../../stores/settingsStore";
import { Icon, type IconName } from "../../components/ui/Icon";

/* ── helpers de presentación ─────────────────────────────────────────────── */
/** Spec 001: ratings and labels come from the API (display_rating, rank_label) as given. */
const fmtRating = (v: number | null | undefined) => (v == null ? "Diagnóstico pendiente" : String(v));
const byRatingDesc = (a: StudentSummary, b: StudentSummary) =>
  (b.display_rating ?? -1) - (a.display_rating ?? -1);
/** Spec 006 FR-041: figures, ranks and «attention» come from the server's summary. */
const NO_FIGURES: ConsoleFigures = {
  n: 0,
  mean: null,
  accuracy: null,
  attempts: 0,
  attention: [],
  ranking: [],
  histogram: [],
  basis: { kind: "linked_courses" },
};
/** Spec 006 FR-041c: the screen names what a set is ranked on. */
const basisLabel = (b: ConsoleBasis) =>
  b.kind === "course" ? `Por ELO de ${b.course_name}` : "Por la media de sus materias contigo";
const basisShort = (b: ConsoleBasis) =>
  b.kind === "course" ? `ELO · ${b.course_name}` : "ELO · sus materias contigo";
const WINDOWS: { days: ConsoleWindow; label: string }[] = [
  { days: "7", label: "7d" },
  { days: "30", label: "30d" },
  { days: "all", label: "Todo" },
];
const AVAS = [
  "linear-gradient(140deg,#8b5cf6,#6366f1)",
  "linear-gradient(140deg,#2dd4bf,#0ea5e9)",
  "linear-gradient(140deg,#f59e0b,#ef4444)",
  "linear-gradient(140deg,#ec4899,#8b5cf6)",
  "linear-gradient(140deg,#10b981,#22d3ee)",
  "linear-gradient(140deg,#f43f5e,#f59e0b)",
];
const AVAS_SOLID = ["#8b5cf6", "#2dd4bf", "#f59e0b", "#ec4899", "#10b981", "#f43f5e"];
const initials = (n: string) =>
  n.split(/[\s_.]+/).slice(0, 2).map((w) => w[0] ?? "").join("").toUpperCase() ||
  n.slice(0, 2).toUpperCase();
const avaFor = (n: string) => AVAS[(n.charCodeAt(0) + n.length) % AVAS.length];
const accColor = (a: number) => (a >= 80 ? "#34d399" : a >= 65 ? "#fbbf24" : "#f87171");
/** accuracy puede venir como fracción (0–1) o porcentaje (0–100). */
const toPct = (a: number) => Math.round(a <= 1 ? a * 100 : a);
const fmtLast = (s: string | null) => (s ? String(s).slice(0, 10) : "—");

/** Spec 006 FR-135: the last answer in the teacher's own time — «hace N min» within the hour,
 * «hoy 10:42» today, else the day; the date alone when the server sent no time. */
function fmtLastAnswer(at: string | null | undefined, day: string | null, now = new Date()) {
  if (!at) return fmtLast(day);
  const when = new Date(at);
  if (Number.isNaN(when.getTime())) return fmtLast(day);
  const minutes = Math.floor((now.getTime() - when.getTime()) / 60_000);
  if (minutes < 1) return "hace un momento";
  if (minutes < 60) return `hace ${minutes} min`;
  const hhmm = when.toLocaleTimeString("es-CO", { hour: "2-digit", minute: "2-digit", hour12: false });
  if (when.toDateString() === now.toDateString()) return `hoy ${hhmm}`;
  return fmtLast(day);
}

/** Spec 006 FR-134: the reason the server gave for «attention», in words. */
function attentionLabel(reason: AttentionReason | undefined) {
  if (!reason) return "⚠︎ Necesita atención";
  if (reason.reason === "stuck") return reason.step ? `⚠︎ Trabado en «${reason.step}»` : "⚠︎ Trabado";
  if (reason.reason === "inactive") return "⚠︎ Sin actividad";
  return "⚠︎ Acierto bajo";
}

/* ── stat card ───────────────────────────────────────────────────────────── */
function StatCard({
  ic,
  color,
  val,
  lbl,
  sub,
}: {
  ic: IconName;
  color: string;
  val: string | number;
  lbl: string;
  sub?: string;
}) {
  return (
    <div className="stat-card" style={{ "--c": color } as React.CSSProperties}>
      <div className="sc-top">
        <span className="sc-ic"><Icon name={ic} size={18} /></span>
      </div>
      <div className="sc-val">{val}</div>
      <div className="sc-lbl">{lbl}</div>
      {sub ? <div className="sc-sub">{sub}</div> : null}
    </div>
  );
}

/* ── vista estudiantes ───────────────────────────────────────────────────── */
function StudentsView({
  students,
  attention,
  reasons,
  onSelect,
}: {
  students: StudentSummary[];
  attention: Set<number>;
  reasons: Record<string, AttentionReason>;
  onSelect: (s: StudentSummary) => void;
}) {
  const [q, setQ] = useState("");
  // Spec 006 FR-136: the list opens with the students flagged for «attention» first (then by
  // rating), so in class the teacher sees at once whom to help.
  const [sort, setSort] = useState<"attn" | "elo" | "acc" | "name">("attn");
  const rows = useMemo(() => {
    let r = students.filter((s) => s.name.toLowerCase().includes(q.toLowerCase()));
    r = [...r].sort((a, b) =>
      sort === "attn"
        ? Number(attention.has(b.user_id)) - Number(attention.has(a.user_id)) || byRatingDesc(a, b)
        : sort === "elo"
        ? byRatingDesc(a, b)
        : sort === "acc"
        ? toPct(b.accuracy) - toPct(a.accuracy)
        : a.name.localeCompare(b.name)
    );
    return r;
  }, [students, q, sort, attention]);

  return (
    <div className="panel">
      <div className="panel-head">
        <h3>
          Estudiantes{" "}
          <span style={{ color: "var(--mute)", fontWeight: 500, fontSize: 14 }}>· {rows.length}</span>
        </h3>
        <div className="ph-side">
          <select className="sort-sel" aria-label="Ordenar estudiantes" value={sort} onChange={(e) => setSort(e.target.value as typeof sort)}>
            <option value="attn">Ordenar: Necesita atención</option>
            <option value="elo">Ordenar: ELO</option>
            <option value="acc">Ordenar: Acierto</option>
            <option value="name">Ordenar: Nombre</option>
          </select>
          <div className="search">
            <span className="ic"><Icon name="search" size={14} /></span>
            <input placeholder="Buscar estudiante…" value={q} onChange={(e) => setQ(e.target.value)} />
          </div>
        </div>
      </div>

      {rows.length === 0 ? (
        <div className="empty">
          <div className="em-ic"><Icon name="file" size={30} /></div>
          <p>Sin estudiantes para los filtros aplicados.</p>
        </div>
      ) : (
        <div className="stu-table">
          <div className="stu-row head">
            <div>Estudiante</div>
            <div>Grupo</div>
            <div>ELO · Rango</div>
            <div>Acierto</div>
            <div>Actividad</div>
            <div></div>
          </div>
          {rows.map((s) => {
            const rk = s.rank_label;
            const acc = toPct(s.accuracy);
            const attn = attention.has(s.user_id);
            return (
              // Spec 006 FR-139: the whole row opens the student's profile; «›» stays for the keyboard.
              <div className="stu-row" key={s.user_id} onClick={() => onSelect(s)} style={{ cursor: "pointer" }}>
                <div className="stu-id">
                  <div className="av" style={{ background: avaFor(s.name) }}>{initials(s.name)}</div>
                  <div className="nm">
                    <b>{s.name}</b>
                    <span>{s.education_level ?? ""}</span>
                  </div>
                </div>
                <div className="stu-group">
                  <span className="gd" style={{ background: "var(--accent)" }} />
                  {s.group_name ?? "Sin grupo"}
                </div>
                <div className="stu-elo">
                  {/* Sin rating: el estado una sola vez, en letra de etiqueta (QA 2026-12-09 #12). */}
                  <span className={s.display_rating == null ? "e pending" : "e"}>{fmtRating(s.display_rating)}</span>
                  {s.display_rating != null && <RankPill label={rk} />}
                </div>
                <div className="acc-cell">
                  <div className="av">
                    <span style={{ color: "var(--mute)" }}>{s.total_attempts} int.</span>
                    <b>{acc}%</b>
                  </div>
                  <div className="bar">
                    <i style={{ width: acc + "%", background: accColor(acc) }} />
                  </div>
                </div>
                <div className="stu-last">
                  {fmtLastAnswer(s.last_answer_at, s.last_activity)}
                  {attn ? <span className="flag">{attentionLabel(reasons[String(s.user_id)])}</span> : null}
                </div>
                <button
                  className="stu-go"
                  title="Ver perfil"
                  aria-label={`Ver perfil de ${s.name}`}
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelect(s);
                  }}
                >
                  ›
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

/* ── vista ranking ───────────────────────────────────────────────────────── */
type Ranked = StudentSummary & { rank: number | null };

function RankingView({ ranked, basis }: { ranked: Ranked[]; basis: ConsoleBasis }) {
  const sorted = ranked; // the server's order: competition ranks, pending last
  // The podium holds places 1–3 (ties share one); a pending student never stands on it.
  const top3 = sorted.slice(0, 3).filter((s) => s.rank != null && s.rank <= 3);
  const order = [top3[1], top3[0], top3[2]].filter(Boolean) as Ranked[];
  const medals = ["#ffd700", "#c0c7d1", "#cd7f32"];

  return (
    <div className="panel">
      <div className="panel-head">
        <h3>Ranking</h3>
        <span style={{ fontSize: 12, color: "var(--mute)" }}>{basisLabel(basis)}</span>
      </div>
      {sorted.length === 0 ? (
        <div className="empty">
          <div className="em-ic"><Icon name="trophy" size={30} /></div>
          <p>Aún no hay estudiantes con actividad.</p>
        </div>
      ) : (
        <>
          <div className="podium">
            {order.map((s) => {
              const rk = s.rank_label;
              return (
                <div className={"pod " + (s.rank === 1 ? "p1" : "")} key={s.user_id}>
                  <div className="medal" data-place={s.rank ?? 1} style={{ color: medals[(s.rank ?? 1) - 1] }}>
                    <Icon name="medal" size={24} label={`Puesto ${s.rank ?? 1}`} />
                  </div>
                  <div
                    className="av"
                    style={{
                      width: 44,
                      height: 44,
                      borderRadius: 12,
                      margin: "10px auto 0",
                      display: "grid",
                      placeItems: "center",
                      color: "#fff",
                      fontFamily: "var(--font-display)",
                      fontWeight: 700,
                      background: avaFor(s.name),
                    }}
                  >
                    {initials(s.name)}
                  </div>
                  <div className="pname">{s.name}</div>
                  <div className={s.display_rating == null ? "pelo pending" : "pelo"}>{fmtRating(s.display_rating)}</div>
                  {s.display_rating != null && <RankPill label={rk} />}
                </div>
              );
            })}
          </div>
          <div className="rank-list">
            {sorted.slice(top3.length).map((s) => (
              <div className="rank-line" key={s.user_id}>
                <div className="pos">{s.rank ?? "—"}</div>
                <div className="who">
                  <div className="av" style={{ background: avaFor(s.name) }}>{initials(s.name)}</div>
                  <div>
                    <b>{s.name}</b>{" "}
                    <span style={{ color: "var(--mute)", fontSize: 12 }}>· {s.group_name ?? "Sin grupo"}</span>
                  </div>
                </div>
                <div className={s.display_rating == null ? "rl-elo pending" : "rl-elo"}>{fmtRating(s.display_rating)}</div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

/* ── vista métricas ──────────────────────────────────────────────────────── */
function MetricsView({
  students,
  figures,
  days,
}: {
  students: StudentSummary[];
  figures: ConsoleFigures;
  days: ConsoleWindow;
}) {
  const metricsQ = useQuery({
    queryKey: ["teacher-metrics", days],
    queryFn: () => teacherApi.metrics(days),
  });
  const m = metricsQ.data;

  const buckets = figures.histogram.map((b) => ({ label: b.label, n: b.count }));
  const maxN = Math.max(...buckets.map((b) => b.n), 1);

  const topics = (m?.topic_stats ?? [])
    .slice()
    // Spec 006 FR-139: the weakest topics first, where the teacher acts.
    .sort((a, b) => toPct(a.accuracy) - toPct(b.accuracy))
    .slice(0, 8);

  const flagged = new Set(figures.attention);
  const attn = students.filter((s) => flagged.has(s.user_id));

  // sparkline actividad diaria
  const daily = m?.daily_attempts ?? [];
  const maxAct = Math.max(...daily.map((d) => d.count), 1);
  const w = 320;
  const h = 110;
  const pad = 6;
  const pts = daily.map((d, i) => [
    pad + (daily.length > 1 ? (i * (w - 2 * pad)) / (daily.length - 1) : 0),
    h - pad - (d.count / maxAct) * (h - 2 * pad),
  ]);
  const line = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
  const area = pts.length ? line + ` L${w - pad} ${h - pad} L${pad} ${h - pad} Z` : "";
  const totalAct = daily.reduce((s, d) => s + d.count, 0);

  return (
    <div className="metrics-grid">
      {metricsQ.isError && (
        // Without this the cards below read «Sin datos…» as if nothing had been practised.
        <p className="gm-err" role="alert" style={{ gridColumn: "1 / -1", margin: 0 }}>
          No pudimos cargar las métricas de actividad y tópicos. Inténtalo de nuevo más tarde.
        </p>
      )}
      <div className="metric-card">
        <h4>Dominio por tópico</h4>
        <div className="mc-sub">Acierto promedio en cada tema, los más flojos primero</div>
        {topics.length === 0 ? (
          <p style={{ color: "var(--mute)", fontSize: 14 }}>Sin datos de tópicos todavía.</p>
        ) : (
          topics.map((t) => {
            const v = toPct(t.accuracy);
            return (
              <div className="mastery-row" key={t.topic}>
                <div className="ml">
                  <span className="gd" style={{ background: "var(--accent-2)" }} />
                  {t.topic}
                </div>
                <div className="mbar">
                  <i style={{ width: v + "%", background: "var(--accent-2)" }} />
                </div>
                <div className="mv">{v}%</div>
              </div>
            );
          })
        )}
      </div>

      <div className="metric-card">
        <h4>Distribución de ELO</h4>
        <div className="mc-sub">Cuántos estudiantes hay en cada rango</div>
        <div className="histo">
          {buckets.map((b) => (
            <div className="col" key={b.label}>
              <div className="cn">{b.n}</div>
              <div className="bar" style={{ height: `${(b.n / maxN) * 100}%` }} />
              <div className="cl">{b.label}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="metric-card">
        <h4>Actividad reciente</h4>
        <div className="mc-sub">Intentos de práctica por día · {totalAct} en total</div>
        {pts.length === 0 ? (
          <p style={{ color: "var(--mute)", fontSize: 14 }}>Sin actividad registrada.</p>
        ) : (
          <svg className="spark" viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="none">
            <defs>
              <linearGradient id="tc-sg" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="var(--accent)" stopOpacity="0.4" />
                <stop offset="100%" stopColor="var(--accent)" stopOpacity="0" />
              </linearGradient>
            </defs>
            <path d={area} fill="url(#tc-sg)" />
            <path
              d={line}
              fill="none"
              stroke="var(--accent)"
              strokeWidth="2.5"
              strokeLinejoin="round"
              strokeLinecap="round"
            />
            {pts.map((p, i) => (
              <circle key={i} cx={p[0]} cy={p[1]} r="3" fill="var(--accent-2)" />
            ))}
          </svg>
        )}
      </div>

      <div className="metric-card">
        <h4>
          Necesitan atención <span style={{ color: "var(--gold)" }}>· {attn.length}</span>
        </h4>
        <div className="mc-sub">Bajo acierto o ELO bajo</div>
        {attn.length === 0 ? (
          <p style={{ color: "var(--mute)", fontSize: 14 }}>Ningún estudiante en riesgo.</p>
        ) : (
          attn.map((s) => (
            <div className="attn-row" key={s.user_id}>
              <div className="av" style={{ background: avaFor(s.name) }}>{initials(s.name)}</div>
              <div className="ab">
                <b>{s.name}</b>
                <span>
                  ELO {fmtRating(s.display_rating)} · {toPct(s.accuracy)}% acierto
                </span>
              </div>
              <div className="ax">{toPct(s.accuracy)}%</div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

/* ── drawer de perfil de estudiante ──────────────────────────────────────── */
const STATE_LABEL: Record<string, string> = {
  completed: "Completado",
  current: "En curso",
  in_progress: "En curso",
  available: "Abierto",
};

/** Spec 008 FR-042: the student's results per subtopic, across courses, weakest first. */
function StudentSubtopicSection({ studentId }: { studentId: number }) {
  const { t } = useTranslation();
  const q = useQuery({
    queryKey: ["teacher-student-subtopics", studentId],
    queryFn: () => teacherApi.studentSubtopics(studentId),
    retry: false,
  });
  if (q.isError || !q.data?.subtopics?.length) return null;
  return (
    <div className="sd-section">
      <h4>{t("subtopics.title")}</h4>
      <SubtopicReport rows={q.data.subtopics} />
    </div>
  );
}

const ROUTE_STATE: Record<string, string> = {
  completed: "Completado",
  current: "En este paso",
  available: "Abierto",
  blocked: "Bloqueado",
};

/** Spec 008 FR-131: the student's steps of the 10.° and 11.° route, as their map shows them —
 * steps done, the step they are on and each step's answers. Hidden for a course without a route. */
function StudentRouteSection({ studentId, courseId }: { studentId: number; courseId: string }) {
  const q = useQuery({
    queryKey: ["teacher-student-route", studentId, courseId],
    queryFn: () => teacherApi.studentRoute(studentId, courseId),
    retry: false,
  });
  // A course without a 10.° and 11.° route is 404; anything not shaped as a route shows nothing.
  if (q.isError || (q.data && !Array.isArray(q.data.steps))) return null;
  if (q.isLoading || !q.data) {
    return (
      <div className="sd-section">
        <h4>Pasos del mapa</h4>
        <p className="sd-ai-hint">Cargando…</p>
      </div>
    );
  }
  const { done, total, steps } = q.data;
  const current = steps.find((s) => s.state === "current");
  return (
    <div className="sd-section">
      <h4>
        Pasos del mapa · {done} de {total}
      </h4>
      <p className="sd-ai-hint">
        {current ? `Va en: ${current.title}.` : "Completó todos los pasos."} La columna de la
        derecha son las respuestas correctas de cada paso.
      </p>
      <ul className="sd-path">
        {steps.map((s, i) => (
          <li key={s.step_id}>
            {(i === 0 || steps[i - 1].unit !== s.unit) && (
              <p className="sd-route-unit">{s.unit_title}</p>
            )}
            <div className={`sd-path-row sd-route-row st-row-${s.state}`}>
              <span className="t">
                {s.kind === "lesson" ? <Icon name="book" size={14} className="mr-1 inline align-[-2px]" /> : null}
                {s.title}
              </span>
              <span className={`st st-${s.state}`}>{ROUTE_STATE[s.state] ?? s.state}</span>
              <span className="n">{s.kind === "lesson" ? "" : `${s.correct}/${s.answers}`}</span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Spec 003 L4 (FR-042): the student's path, data first (D3) — one row per node with activity,
 * the answer history unfolded on demand. Right or wrong and the tag; never the value (N11). */
function StudentPathSection({ studentId, courseId }: { studentId: number; courseId: string }) {
  const [open, setOpen] = useState<string | null>(null);
  const pathQ = useQuery({
    queryKey: ["teacher-student-path", studentId, courseId],
    queryFn: () => teacherApi.studentPath(studentId, courseId),
    retry: false,
  });
  if (pathQ.isError) return null; // the course has no learning path
  const nodes = (pathQ.data?.nodes ?? []).filter((n) => n.state || n.answers.length > 0);
  return (
    <div className="sd-section">
      <h4>Ruta de aprendizaje</h4>
      {pathQ.isLoading ? (
        <p className="sd-ai-hint">Cargando…</p>
      ) : nodes.length === 0 ? (
        <p className="sd-ai-hint">Todavía no ha empezado la ruta.</p>
      ) : (
        <ul className="sd-path">
          {nodes.map((n) => {
            const right = n.answers.filter((a) => a.is_expected === true).length;
            const expanded = open === n.node_id;
            return (
              <li key={n.node_id} className={expanded ? "is-open" : undefined}>
                <button
                  type="button"
                  className="sd-path-row"
                  aria-expanded={expanded}
                  disabled={n.answers.length === 0}
                  onClick={() => setOpen(expanded ? null : n.node_id)}
                >
                  <span className="t">{n.title}</span>
                  <span className={`st st-${n.state ?? "none"}`}>{STATE_LABEL[n.state ?? ""] ?? "Sin empezar"}</span>
                  <span className="n">
                    {right}/{n.answers.length}
                  </span>
                  {n.outcome && (
                    <span className={`oc oc-${n.outcome.outcome}`}>
                      {n.outcome.outcome === "gain" ? "Avance" : "Sin avance"} · {n.outcome.diagnostic_correct}→
                      {n.outcome.post_correct}/{n.outcome.items}
                    </span>
                  )}
                </button>
                {expanded && (
                  <ol className="sd-path-answers">
                    {n.answers.map((a, i) => (
                      <li key={i} className={a.is_expected ? "ok" : "bad"}>
                        <span aria-hidden="true">{a.is_expected ? "✓" : "✗"}</span>
                        <span className="sr-only">{a.is_expected ? "Correcta" : "Incorrecta"}</span>
                        <span className="l">{a.label}</span>
                        <time>{a.answered_at.slice(0, 16)}</time>
                        {a.misconception_tag && <code>{a.misconception_tag}</code>}
                      </li>
                    ))}
                  </ol>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

const OUTCOME_LABEL: Record<string, string> = {
  superado: "Superado",
  no_superado: "No superado",
  abandonado: "Abandonado",
};

const DIFFICULTY_LABEL: Record<string, string> = {
  enunciado: "Enunciado",
  concepto: "Concepto",
  procedimiento: "Procedimiento",
  calculo: "Cálculo",
  opciones: "Opciones",
  sin_clasificar: "Sin clasificar",
};

/** Spec 005 FR-033: where the student got with KatIA — one row per closed conversation in the
 * selected course, data first (D3). Outcome, turns and kind of difficulty; never what was said. */
function StudentKatiaSection({ studentId, courseId }: { studentId: number; courseId: string }) {
  const katiaQ = useQuery({
    queryKey: ["teacher-student-katia", studentId],
    queryFn: () => teacherApi.studentKatiaHistory(studentId),
    retry: false,
  });
  if (katiaQ.isError) return null;
  const rows = (katiaQ.data?.conversations ?? []).filter((c) => c.course_id === courseId);
  return (
    <div className="sd-section">
      <h4>Conversaciones con KatIA</h4>
      {katiaQ.isLoading ? (
        <p className="sd-ai-hint">Cargando…</p>
      ) : rows.length === 0 ? (
        <p className="sd-ai-hint">No ha cerrado conversaciones con KatIA en este curso.</p>
      ) : (
        <table className="sd-katia">
          <thead>
            <tr>
              <th scope="col">Tema</th>
              <th scope="col">Resultado</th>
              <th scope="col">Turnos</th>
              <th scope="col">Dificultad</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((c) => (
              <tr key={c.id}>
                <td title={c.item_id}>{c.topic ?? c.item_id}</td>
                <td className={`oc oc-${c.outcome}`}>{OUTCOME_LABEL[c.outcome] ?? c.outcome}</td>
                <td className="n">{c.turns}</td>
                <td>{DIFFICULTY_LABEL[c.difficulty ?? "sin_clasificar"] ?? c.difficulty}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

/** Spec 007 FR-070: the student's League answers in the courses they share with this teacher —
 * per topic and the items they miss most; study evidence, not the matches or opponents. */
function StudentLeagueSection({ studentId }: { studentId: number }) {
  const { t } = useTranslation();
  const q = useQuery({
    queryKey: ["teacher-student-league", studentId],
    queryFn: () => teacherApi.studentLeague(studentId),
    retry: false,
  });
  if (q.isError || !q.data?.answers) return null;
  return (
    <div className="sd-section">
      <h4>{t("league.stats.title")}</h4>
      <p className="lr-hint">{t("league.stats.teacherHint")}</p>
      <LeagueReport stats={q.data} audience="teacher" />
    </div>
  );
}

function StudentDrawer({
  flagged,
  student,
  basis,
  courseId,
  onClose,
}: {
  flagged: boolean;
  student: StudentSummary;
  basis: ConsoleBasis; // what the shown rating is (FR-041c)
  courseId: string | null;
  onClose: () => void;
}) {
  const { apiKey } = useSettingsStore();
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const rk = student.rank_label;
  const acc = toPct(student.accuracy);

  const runAnalysis = async () => {
    setErr("");
    setLoading(true);
    try {
      const res = await teacherApi.studentAiAnalysis(student.user_id, apiKey || undefined);
      setAnalysis(res.analysis);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "No se pudo generar el análisis.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <div className="stu-backdrop" onClick={onClose} />
      <aside className="stu-drawer" role="dialog" aria-label={`Perfil de ${student.name}`}>
        <div className="sd-head">
          <div className="sd-htop">
            <div className="sd-who">
              <div className="av" style={{ background: avaFor(student.name) }}>{initials(student.name)}</div>
              <div className="nm">
                <b>{student.name}</b>
                <span>{student.group_name ?? "Sin grupo"}</span>
              </div>
            </div>
            <button className="sd-x" onClick={onClose} aria-label="Cerrar">
              ✕
            </button>
          </div>
        </div>

        <div className="sd-stats">
          <div className="sds">
            <span className="l">{basisShort(basis)}</span>
            <b>{fmtRating(student.display_rating)}</b>
            <RankPill label={rk} style={{ alignSelf: "flex-start" }} />
          </div>
          <div className="sds">
            <span className="l">Acierto</span>
            <b style={{ color: accColor(acc) }}>{acc}%</b>
          </div>
          <div className="sds">
            <span className="l">Intentos</span>
            <b>{student.total_attempts}</b>
          </div>
        </div>

        {courseId && <StudentPathSection studentId={student.user_id} courseId={courseId} />}
        {courseId && <StudentRouteSection studentId={student.user_id} courseId={courseId} />}
        <StudentSubtopicSection studentId={student.user_id} />
        {courseId && <StudentKatiaSection studentId={student.user_id} courseId={courseId} />}
        <StudentLeagueSection studentId={student.user_id} />

        <div className="sd-section">
          <h4>
            Análisis pedagógico con IA
            <button className="sd-ai-btn" onClick={runAnalysis} disabled={loading}>
              {loading ? "Analizando…" : analysis ? "Regenerar" : "Generar"}
            </button>
          </h4>
          {err && <p style={{ color: "#f87171", fontSize: 14, marginBottom: 10 }}>{err}</p>}
          {analysis ? (
            <div className="sd-ai-out">{analysis}</div>
          ) : (
            <p className="sd-ai-hint">
              Genera un resumen del desempeño de {student.name} y recomendaciones pedagógicas a partir de su
              actividad reciente. Usa la API de IA configurada en la barra lateral.
            </p>
          )}
        </div>

        <div className="sd-section">
          <h4>Actividad</h4>
          <p className="sd-ai-hint">
            Última actividad: {fmtLast(student.last_activity)}.{" "}
            {flagged
              ? "⚠︎ Este estudiante puede necesitar atención."
              : "Progreso dentro de lo esperado."}
          </p>
        </div>

        <StudentPasswordSection studentId={student.user_id} name={student.name} />
      </aside>
    </>
  );
}

/** Spec 004 FR-097: the teacher gives one of their students a temporary password, shown once
 * here; the student changes it when they sign in, and every open session of theirs ends. */
function StudentPasswordSection({ studentId, name }: { studentId: number; name: string }) {
  const [temporary, setTemporary] = useState("");
  const [error, setError] = useState("");
  const reset = useMutation({
    mutationFn: () => teacherApi.resetStudentPassword(studentId),
    onSuccess: (r) => {
      setError("");
      setTemporary(r.temporary_password);
    },
    onError: (err: Error) => setError(err.message || "No se pudo restablecer la contraseña."),
  });
  const ask = () => {
    if (window.confirm(`¿Restablecer la contraseña de ${name}? Se cerrarán sus sesiones abiertas.`)) {
      reset.mutate();
    }
  };
  return (
    <div className="sd-section">
      <h4>
        Contraseña
        <button className="sd-ai-btn" onClick={ask} disabled={reset.isPending}>
          {reset.isPending ? "Restableciendo…" : "Restablecer"}
        </button>
      </h4>
      {error && <p style={{ color: "#f87171", fontSize: 14, marginBottom: 10 }}>{error}</p>}
      {temporary ? (
        <p className="sd-ai-hint" role="status">
          Contraseña temporal: <b className="sd-temp-pass">{temporary}</b>. Dásela a {name}: la cambiará al
          entrar. No se vuelve a mostrar.
        </p>
      ) : (
        <p className="sd-ai-hint">Si {name} olvidó su contraseña, genera una temporal para que entre.</p>
      )}
    </div>
  );
}

/* ── root ────────────────────────────────────────────────────────────────── */
export function TeacherDashboard() {
  const [groupId, setGroupId] = useState<number | "all">("all");
  const [tab, setTab] = useState<"estudiantes" | "ranking" | "metricas">("estudiantes");
  const [days, setDays] = useState<ConsoleWindow>("30");
  const [selected, setSelected] = useState<StudentSummary | null>(null);

  const { data, isLoading, isError } = useQuery({
    queryKey: ["teacher-dashboard", days],
    queryFn: () => teacherApi.dashboard(days),
    staleTime: 60_000,
    refetchInterval: 60_000, // spec 006 FR-135: during a class the panel follows the group
    placeholderData: (previous) => previous, // keep the screen while another window loads
  });

  const students = useMemo(() => data?.students ?? [], [data]);
  const groups = data?.groups ?? [];
  const summary = data?.summary;
  // The whole set, or one group's figures; a student in two of the teacher's groups is in both.
  const figures =
    (groupId === "all" ? summary : summary?.groups?.[String(groupId)]) ?? NO_FIGURES;
  // Spec 006 FR-133: the chosen set's own list — a group judges a step of its own course.
  const attention = useMemo(() => new Set(figures.attention), [figures]);

  const { filtered, ranked } = useMemo(() => {
    const byId = new Map(students.map((s) => [s.user_id, s] as const));
    // FR-041c: every rating shown is the one the chosen set was ranked on, as the server sent it.
    const ranked = figures.ranking.flatMap((r) => {
      const s = byId.get(r.user_id);
      return s
        ? [{ ...s, rank: r.rank, display_rating: r.display_rating, rank_label: r.rank_label }]
        : [];
    });
    const inSet = new Map(ranked.map((s) => [s.user_id, s] as const));
    return {
      ranked,
      filtered:
        groupId === "all"
          ? students.map((s) => inSet.get(s.user_id) ?? s)
          : students.flatMap((s) => inSet.get(s.user_id) ?? []),
    };
  }, [students, figures, groupId]);

  if (isLoading) {
    return (
      <div className="tc-soon">
        <div className="box">
          <div className="em-ic">⏳</div>
          <h2>Cargando panel…</h2>
          <p>Trayendo datos del motor ELO.</p>
        </div>
      </div>
    );
  }
  if (isError) {
    return (
      <div className="tc-soon">
        <div className="box">
          <div className="em-ic"><Icon name="alert" size={30} /></div>
          <h2>No pudimos cargar el panel</h2>
          <p>Revisa tu conexión e inténtalo de nuevo.</p>
        </div>
      </div>
    );
  }

  return (
    <>
      <div className="tc-head">
        <div className="ttl">
          <h1>Panel Docente</h1>
          <p>Tu vista general de grupos, progreso y dominio. Datos en tiempo real del motor ELO.</p>
        </div>
        <div className="head-side">
          <div className="tc-range">
            {WINDOWS.map((w) => (
              <button
                key={w.days}
                className={days === w.days ? "on" : ""}
                aria-pressed={days === w.days}
                onClick={() => setDays(w.days)}
              >
                {w.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="stat-grid">
        <StatCard ic="groups" color="#6c63ff" val={groups.length} lbl="Grupos activos" />
        {/* Spec 006 FR-139: with a group chosen, the figures are that group's. */}
        <StatCard ic="student" color="#a78bfa" val={groupId === "all" ? students.length : figures.n} lbl="Estudiantes" />
        <StatCard ic="crown" color="#ffd700" val={figures.mean ?? "—"} lbl="ELO promedio" />
        <StatCard
          ic="practice"
          color="#34d399"
          val={figures.accuracy == null ? "—" : figures.accuracy + "%"}
          lbl="Acierto promedio"
        />
      </div>

      <div className="topic-row">
        <button
          className={"topic-chip" + (groupId === "all" ? " on" : "")}
          style={{ "--c": "#6c63ff" } as React.CSSProperties}
          onClick={() => setGroupId("all")}
        >
          <span className="dot" style={{ background: "var(--accent)" }} />
          <b>Todos</b>
          <span>· {students.length}</span>
        </button>
        {groups.map((g, i) => (
          <button
            key={g.group_id}
            className={"topic-chip" + (groupId === g.group_id ? " on" : "")}
            style={{ "--c": AVAS_SOLID[i % AVAS_SOLID.length] } as React.CSSProperties}
            onClick={() => setGroupId(g.group_id)}
          >
            <span className="dot" />
            <b>{g.name}</b>
            <span>· {g.student_count} est.</span>
          </button>
        ))}
      </div>

      <div className="view-tabs">
        <button className={tab === "estudiantes" ? "on" : ""} onClick={() => setTab("estudiantes")}>
          Estudiantes
        </button>
        <button className={tab === "ranking" ? "on" : ""} onClick={() => setTab("ranking")}>
          Ranking
        </button>
        <button className={tab === "metricas" ? "on" : ""} onClick={() => setTab("metricas")}>
          Métricas
        </button>
      </div>

      {tab === "estudiantes" ? (
        <StudentsView
          students={filtered}
          attention={attention}
          reasons={figures.attention_reasons ?? {}}
          onSelect={setSelected}
        />
      ) : tab === "ranking" ? (
        <RankingView ranked={ranked} basis={figures.basis} />
      ) : (
        <MetricsView students={filtered} figures={figures} days={days} />
      )}

      {selected && (
        <StudentDrawer
          flagged={attention.has(selected.user_id)}
          student={selected}
          basis={figures.basis}
          courseId={groups.find((g) => g.group_id === selected.group_id)?.course_id ?? null}
          onClose={() => setSelected(null)}
        />
      )}
    </>
  );
}
