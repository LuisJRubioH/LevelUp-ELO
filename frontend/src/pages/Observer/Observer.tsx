/**
 * pages/Observer/Observer.tsx
 * ===========================
 * Spec 006 OB (FR-085 … FR-088): the read-only view of an institution's teacher. Three readings
 * of the institution's own students — participation, the results of every test assigned to their
 * groups, and the grades changed by hand (when, from what, to what, why; never who). Nothing here
 * changes anything, and nothing is exported.
 */

import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { observerApi } from "../../api/observer";
import type { ObserverSummary, ObserverTest, Share } from "../../api/observer";
import { openGradeLabel } from "../../lib/openGrade";
import { STATUS_LABEL } from "../../lib/classification";

type Tab = "participation" | "tests" | "changes" | "report";

const TABS: { key: Tab; label: string }[] = [
  { key: "participation", label: "Participación" },
  { key: "tests", label: "Resultados de las pruebas" },
  { key: "changes", label: "Cambios manuales" },
  { key: "report", label: "Informe" },
];

const CELL = "px-3 py-2 text-sm";
const HEAD = "px-3 py-2 text-left text-[11px] uppercase tracking-wider text-slate-500 font-semibold";

function Figure({ value, label }: { value: string | number; label: string }) {
  return (
    <div className="border-l-2 border-violet-400 pl-3">
      <div className="text-2xl font-bold tabular-nums text-slate-100">{value}</div>
      <div className="text-xs text-slate-400">{label}</div>
    </div>
  );
}

function Participation({ data, groupName }: { data: ObserverSummary; groupName: (id: number) => string }) {
  const [group, setGroup] = useState<number | "all">("all");
  const rows = data.students.filter((s) => group === "all" || s.group_id === group);
  const active = rows.filter((s) => s.answers > 0).length;
  return (
    <section aria-label="Participación" className="space-y-4">
      <div className="flex flex-wrap items-end gap-6">
        <Figure value={rows.length} label="estudiantes" />
        <Figure value={active} label={`practicaron en ${data.participation_days} días`} />
        <label className="ml-auto text-xs text-slate-400">
          Grupo{" "}
          <select
            value={group}
            onChange={(e) => setGroup(e.target.value === "all" ? "all" : Number(e.target.value))}
            className="ml-1 bg-slate-900 border border-slate-600 rounded px-2 py-1 text-sm text-slate-200"
          >
            <option value="all">Todos</option>
            {data.groups.map((g) => (
              <option key={g.id} value={g.id}>
                {g.name}
              </option>
            ))}
          </select>
        </label>
      </div>
      <table className="w-full">
        <thead>
          <tr>
            <th className={HEAD}>Estudiante</th>
            <th className={HEAD}>Grupo</th>
            <th className={`${HEAD} text-right`}>Respuestas ({data.participation_days} días)</th>
            <th className={`${HEAD} text-right`}>Días con práctica</th>
            <th className={HEAD}>Última actividad</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800">
          {rows.map((s) => (
            <tr key={s.user_id}>
              <td className={`${CELL} text-slate-100`}>{s.name}</td>
              <td className={`${CELL} text-slate-400`}>{groupName(s.group_id)}</td>
              <td className={`${CELL} text-right tabular-nums text-slate-200`}>{s.answers}</td>
              <td className={`${CELL} text-right tabular-nums text-slate-300`}>{s.active_days ?? 0}</td>
              <td className={`${CELL} text-slate-400`}>{s.last_activity ?? "sin actividad"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

function gradeText(row: ObserverTest["students"][number]): string {
  if (row.grade === null) return "sin presentar";
  return row.grade_pending ? `${row.grade} (pendiente)` : String(row.grade);
}

/** Spec 006 CL (FR-097): each student's place in the classification, and whether it is final. */
function standing(test: ObserverTest): Map<number, string> {
  const out = new Map<number, string>();
  for (const block of test.classification ?? []) {
    for (const row of block.rows) {
      if (row.status === "ranked") continue;
      out.set(row.user_id, STATUS_LABEL[row.status] + (block.closed ? "" : " (provisional)"));
    }
  }
  return out;
}

function Tests({ data, groupName }: { data: ObserverSummary; groupName: (id: number) => string }) {
  const [open, setOpen] = useState<number | null>(data.tests[0]?.template_id ?? null);
  if (data.tests.length === 0) {
    return <p className="text-sm text-slate-400">Aún no hay pruebas asignadas a los grupos de tu institución.</p>;
  }
  return (
    <section aria-label="Resultados de las pruebas" className="space-y-3">
      {data.tests.map((test) => (
        <div key={test.template_id} className="border border-slate-700 rounded-lg">
          <button
            type="button"
            aria-expanded={open === test.template_id}
            onClick={() => setOpen(open === test.template_id ? null : test.template_id)}
            className="w-full flex flex-wrap items-baseline gap-x-4 gap-y-1 px-4 py-3 text-left"
          >
            <span className="font-semibold text-slate-100">{test.title}</span>
            {test.practice ? (
              <span className="text-[11px] px-2 py-0.5 rounded-full bg-amber-900/40 text-amber-300">
                simulacro: no cuenta
              </span>
            ) : null}
            <span className="text-xs text-slate-400">
              {test.group_ids.map(groupName).join(" · ")}
            </span>
            <span className="ml-auto text-sm tabular-nums text-slate-300">
              {test.submitted} de {test.taking} presentaron
            </span>
          </button>
          {open === test.template_id ? (
            <motion.div initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} className="px-4 pb-4">
              <table className="w-full">
                <thead>
                  <tr>
                    <th className={HEAD}>Estudiante</th>
                    <th className={HEAD}>Grupo</th>
                    <th className={`${HEAD} text-right`}>Intentos enviados</th>
                    <th className={`${HEAD} text-right`}>Nota que cuenta</th>
                    {test.quota > 0 && <th className={HEAD}>Clasificación</th>}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {test.students.map((row) => (
                    <tr key={row.user_id}>
                      <td className={`${CELL} text-slate-100`}>{row.name}</td>
                      <td className={`${CELL} text-slate-400`}>{groupName(row.group_id)}</td>
                      <td className={`${CELL} text-right tabular-nums text-slate-300`}>
                        {row.attempts}
                        {test.max_attempts > 0 ? ` / ${test.max_attempts}` : ""}
                      </td>
                      <td className={`${CELL} text-right tabular-nums text-slate-100`}>{gradeText(row)}</td>
                      {test.quota > 0 && (
                        <td className={`${CELL} text-slate-300`}>{standing(test).get(row.user_id) ?? "—"}</td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </motion.div>
          ) : null}
        </div>
      ))}
    </section>
  );
}

function Changes({ data }: { data: ObserverSummary }) {
  if (data.changes.length === 0) {
    return <p className="text-sm text-slate-400">Ninguna calificación de tus estudiantes se ha cambiado a mano.</p>;
  }
  return (
    <section aria-label="Cambios manuales">
      <p className="text-xs text-slate-500 mb-3">
        Cada calificación de una pregunta abierta puesta o cambiada a mano, con su motivo.
      </p>
      <ul className="space-y-2">
        {data.changes.map((c, i) => (
          <li key={`${c.template_id}-${c.changed_at}-${i}`} className="border-l-2 border-slate-600 pl-3 py-1">
            <div className="text-sm text-slate-100">
              {c.student} · {c.template_title} · pregunta abierta {c.question_position}
            </div>
            <div className="text-xs text-slate-400">
              {String(c.changed_at).slice(0, 16)} · {openGradeLabel(c.grade_before)} → {openGradeLabel(c.grade_after)}
            </div>
            <div className="text-xs text-slate-300 italic">«{c.reason}»</div>
          </li>
        ))}
      </ul>
    </section>
  );
}

function pct(share: Share): string {
  return share.pct === null ? "—" : `${share.pct} %`;
}

/** Spec 006 IF (FR-104, FR-106): each test by thinking and by question, beside the municipality. */
function Report() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["observer-report"],
    queryFn: observerApi.report,
  });
  if (isLoading) return <p className="text-slate-400 animate-pulse">Cargando el informe…</p>;
  if (isError || !data) {
    return (
      <p role="alert" className="text-red-400">
        No se pudo cargar el informe.
      </p>
    );
  }
  if (data.tests.length === 0) {
    return <p className="text-sm text-slate-400">Aún no hay pruebas para el informe.</p>;
  }
  return (
    <section aria-label="Informe" className="space-y-8">
      <p className="text-xs text-slate-500">
        Cada resultado de tu institución va junto al de todo el municipio, sin nombrar otras
        instituciones. Las preguntas van por su número en la prueba, sin su enunciado.
      </p>
      {data.tests.map((test) => (
        <article key={test.template_id} aria-label={test.title} className="space-y-3">
          <h3 className="font-semibold text-slate-100">{test.title}</h3>
          <div className="flex flex-wrap gap-6">
            <Figure value={`${test.presented} / ${test.assigned}`} label="presentaron" />
            <Figure value={test.mean_grade ?? "—"} label={`nota media (municipio ${test.municipal_mean_grade ?? "—"})`} />
            {test.qualified !== null && <Figure value={test.qualified} label="clasificados" />}
          </div>
          <table className="w-full">
            <thead>
              <tr>
                <th className={HEAD}>Pensamiento</th>
                <th className={`${HEAD} text-right`}>Tu institución</th>
                <th className={`${HEAD} text-right`}>Municipio</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {test.by_pensamiento.map((r) => (
                <tr key={r.pensamiento}>
                  <td className={`${CELL} text-slate-100`}>{r.pensamiento}</td>
                  <td className={`${CELL} text-right tabular-nums text-slate-100`}>{pct(r.institution)}</td>
                  <td className={`${CELL} text-right tabular-nums text-slate-400`}>{pct(r.municipal)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <table className="w-full">
            <thead>
              <tr>
                <th className={HEAD}>Pregunta</th>
                <th className={HEAD}>Tema</th>
                <th className={HEAD}>Nivel</th>
                <th className={`${HEAD} text-right`}>Tu institución</th>
                <th className={`${HEAD} text-right`}>Municipio</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {test.by_question.map((q) => (
                <tr key={q.label}>
                  <td className={`${CELL} text-slate-100`}>{q.label}</td>
                  <td className={`${CELL} text-slate-300`}>
                    {q.topic} <span className="text-slate-500">· {q.pensamiento}</span>
                  </td>
                  <td className={`${CELL} text-slate-400`}>{q.level ?? "—"}</td>
                  <td className={`${CELL} text-right tabular-nums text-slate-100`}>{pct(q.institution)}</td>
                  <td className={`${CELL} text-right tabular-nums text-slate-400`}>{pct(q.municipal)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </article>
      ))}
    </section>
  );
}

export function Observer() {
  const [tab, setTab] = useState<Tab>("participation");
  const { data, isLoading, isError } = useQuery({ queryKey: ["observer-summary"], queryFn: observerApi.summary });
  const groupName = useMemo(() => {
    const names = new Map((data?.groups ?? []).map((g) => [g.id, g.name]));
    return (id: number) => names.get(id) ?? "—";
  }, [data]);

  if (isLoading) return <p className="p-6 text-slate-400 animate-pulse">Cargando…</p>;
  if (isError || !data) {
    return (
      <p role="alert" className="p-6 text-red-400">
        No se pudo cargar la vista de tu institución.
      </p>
    );
  }
  return (
    <div className="max-w-5xl mx-auto py-6 px-4 space-y-6">
      <header className="space-y-1">
        <p className="text-[11px] uppercase tracking-[0.2em] text-slate-500">Vista de solo lectura</p>
        <h2 className="text-2xl font-bold text-slate-100">{data.institution}</h2>
        <p className="text-xs text-slate-400">
          Ves a los estudiantes cuyo grupo es de tu institución. Nada de lo que hay aquí se puede cambiar
          ni descargar.
        </p>
      </header>
      <nav className="flex gap-1 border-b border-slate-700" aria-label="Secciones">
        {TABS.map((t) => (
          <button
            key={t.key}
            type="button"
            aria-pressed={tab === t.key}
            onClick={() => setTab(t.key)}
            className={`px-3 py-2 text-sm -mb-px border-b-2 ${
              tab === t.key ? "border-violet-400 text-slate-100" : "border-transparent text-slate-400"
            }`}
          >
            {t.label}
            {t.key === "changes" && data.changes.length > 0 ? ` (${data.changes.length})` : ""}
          </button>
        ))}
      </nav>
      {tab === "participation" ? <Participation data={data} groupName={groupName} /> : null}
      {tab === "tests" ? <Tests data={data} groupName={groupName} /> : null}
      {tab === "changes" ? <Changes data={data} /> : null}
      {tab === "report" ? <Report /> : null}
    </div>
  );
}
