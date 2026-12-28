/**
 * Spec 006 CL (FR-092 … FR-097): a template's classification, one table per institution and
 * grade — the grade that counts, the tie-breaks' scores, the rank and who goes on. A block with a
 * procedure still to decide is provisional; an unresolved tie at the cut is the organisers' call.
 */
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  teacherApi,
  type Classification,
  type ExamTemplate,
  type RecordFormat,
} from "../../api/teacher";
import { STATUS_LABEL } from "../../lib/classification";
import { Icon } from "../../components/ui/Icon";


function score(value: number | null): string {
  return value === null ? "—" : String(value);
}

export function ClassificationDrawer({
  template,
  onClose,
}: {
  template: ExamTemplate;
  onClose: () => void;
}) {
  const [data, setData] = useState<Classification | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    teacherApi
      .classification(template.id)
      .then(setData)
      .catch((e) => setErr(e instanceof Error ? e.message : "No se pudo cargar la clasificación."));
  }, [template.id]);

  const download = (format: RecordFormat) =>
    teacherApi
      .downloadRecord(template.id, format)
      .catch((e) => setErr(e instanceof Error ? e.message : "No se pudo descargar el acta."));

  const rule =
    data?.tie_rule === "break"
      ? "Empates: abiertas, luego las preguntas más difíciles, luego la fase anterior."
      : "Empates en el último cupo: clasifican todos los empatados.";

  return (
    <div className="grp-backdrop" onClick={onClose}>
      <aside
        className="grp-drawer oa-drawer"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label="Clasificación"
      >
        <div className="gd-head">
          <div className="gd-htop">
            <span className="gd-ic" style={{ background: "var(--accent)" }}>
              <Icon name="medal" size={22} />
            </span>
            <button className="gd-x" onClick={onClose} aria-label="Cerrar">
              ✕
            </button>
          </div>
          <h2>{template.title}</h2>
          <p className="gd-sub">
            {data === null
              ? "Clasificación por institución y grado"
              : data.practice
                ? "Simulacro: no cuenta para la clasificación."
                : data.quota > 0
                  ? `Clasifican ${data.quota} por institución y grado. ${rule}`
                  : "Sin cupo: solo el orden por institución y grado."}
          </p>
        </div>
        {data && !data.practice && data.blocks.length > 0 && (
          <div className="gd-section cl-record" aria-label="Acta">
            <span>Acta de esta prueba{data.blocks.some((b) => !b.closed) ? " (saldrá como borrador)" : ""}:</span>
            <button className="ex-act results" onClick={() => download("pdf")}>
              Acta PDF
            </button>
            <button className="ex-act results" onClick={() => download("xlsx")}>
              Acta Excel
            </button>
          </div>
        )}
        <div className="gd-section">
          {err ? (
            <p className="oa-err" role="alert">
              {err}
            </p>
          ) : data === null ? (
            <p style={{ color: "var(--mute)", fontSize: 13 }}>Cargando…</p>
          ) : data.blocks.length === 0 ? (
            <p style={{ color: "var(--mute)", fontSize: 13 }}>
              {data.practice ? "Los simulacros no clasifican." : "Aún no hay estudiantes asignados."}
            </p>
          ) : (
            data.blocks.map((block, i) => (
              <motion.section
                key={`${block.institution}-${block.level}`}
                className="cl-block"
                aria-label={`${block.institution} · ${block.level ?? "?"}.°`}
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: Math.min(i, 8) * 0.03 }}
              >
                <header className="cl-head">
                  <h3>
                    {block.institution} · {block.level ?? "?"}.°
                  </h3>
                  <span className={block.closed ? "cl-state closed" : "cl-state open"}>
                    {block.closed
                      ? "Cerrada"
                      : block.rows.some((r) => r.paper_waiting)
                        ? "Provisional: hay hojas en papel por digitar"
                        : "Provisional: hay procedimientos por calificar"}
                  </span>
                </header>
                {block.unresolved && (
                  <p className="oa-err">Hay un empate en el último cupo que decide la mesa.</p>
                )}
                <table className="cl-table">
                  <thead>
                    <tr>
                      <th>#</th>
                      <th>Estudiante</th>
                      <th>Nota</th>
                      <th title="Primer desempate">Abiertas</th>
                      <th title="Segundo desempate">Más difíciles</th>
                      {data.previous_template_id && <th title="Tercer desempate">Fase anterior</th>}
                      <th>Estado</th>
                    </tr>
                  </thead>
                  <tbody>
                    {block.rows.map((row) => (
                      <tr key={row.user_id} className={`cl-${row.status}`}>
                        <td>{row.rank ?? "—"}</td>
                        <td>
                          {row.name}
                          {row.paper && <span className="cl-paper"> · papel</span>}
                          {row.paper_waiting && <span className="cl-paper"> · hoja por digitar</span>}
                        </td>
                        <td>
                          {score(row.grade)}
                          {row.pending ? " (pendiente)" : ""}
                        </td>
                        <td>{score(row.open_score)}</td>
                        <td>{score(row.top_score)}</td>
                        {data.previous_template_id && <td>{score(row.previous)}</td>}
                        <td>{STATUS_LABEL[row.status]}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </motion.section>
            ))
          )}
        </div>
      </aside>
    </div>
  );
}
