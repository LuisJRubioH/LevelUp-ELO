/**
 * pages/Teacher/Export.tsx — Exportar datos (rediseño)
 * ====================================================
 * Portado al diseño del console (selector de formato + descarga real).
 * Acciones reales: teacherApi.downloadCsv() / downloadXlsx().
 * (El preview/filtros/columnas/recents del prototipo eran mock; se omiten.)
 */

import { useEffect, useState } from "react";
import { teacherApi, type RecordFormat } from "../../api/teacher";
import { Icon } from "../../components/ui/Icon";

type Fmt = "csv" | "xlsx";

// Spec 007 FR-070 (O-S4): «Liga» counts the League's answers per student, topic and item.
// Spec 006 FR-067: «Abiertas» carries each open answer's grade and its record of manual grades.
const SHEETS = ["Intentos", "Matrículas", "Procedimientos", "KatIA", "Liga", "Abiertas"];

// Columns of the «Intentos» sheet / CSV (export_teacher_student_data).
const FIELDS: { k: string; d: string }[] = [
  { k: "elo_after", d: "ELO del estudiante después de cada intento." },
  { k: "time_taken", d: "Segundos que tardó en responder." },
  { k: "attempt_rd", d: "Incertidumbre del ELO (RD) registrada en el intento." },
  { k: "prob_failure", d: "Probabilidad estimada de fallo de la pregunta." },
  { k: "confidence_score", d: "Confianza declarada por el estudiante." },
];

/** Spec 006 IF (FR-106): one institution's report, to send to it at the close. */
function InstitutionReport() {
  const [institutions, setInstitutions] = useState<string[] | null>(null);
  const [chosen, setChosen] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    teacherApi
      .institutions()
      .then((r) => {
        setInstitutions(r.institutions);
        setChosen(r.institutions[0] ?? "");
      })
      .catch(() => setInstitutions([]));
  }, []);

  const download = (format: RecordFormat) => {
    setError("");
    teacherApi
      .downloadInstitutionReport(chosen, format)
      .catch((e) => setError(e instanceof Error ? e.message : "No se pudo descargar el informe."));
  };

  if (!institutions || institutions.length === 0) return null;
  return (
    <section className="xp-card" aria-label="Informe por institución">
      <h4>Informe por institución</h4>
      <div className="xp-sub">
        Las pruebas que diste a sus grupos, por pensamiento matemático y por pregunta junto al
        resultado de todo el municipio, y el uso de la plataforma de cada estudiante. No nombra
        otras instituciones ni muestra los enunciados.
      </div>
      <div className="xp-report">
        <label>
          <span>Institución</span>
          <select value={chosen} onChange={(e) => setChosen(e.target.value)}>
            {institutions.map((i) => (
              <option key={i} value={i}>
                {i}
              </option>
            ))}
          </select>
        </label>
        <button className="btn-pri" onClick={() => download("pdf")}>
          Informe PDF
        </button>
        <button className="btn-pri" onClick={() => download("xlsx")}>
          Informe Excel
        </button>
      </div>
      {error && <p className="xp-err">{error}</p>}
    </section>
  );
}

export function TeacherExport() {
  const [fmt, setFmt] = useState<Fmt>("csv");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [toast, setToast] = useState(false);

  const handleExport = async () => {
    setError("");
    setLoading(true);
    try {
      if (fmt === "csv") await teacherApi.downloadCsv();
      else await teacherApi.downloadXlsx();
      setToast(true);
      setTimeout(() => setToast(false), 3200);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "No se pudo descargar el archivo.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <div className="tc-head">
        <div className="ttl">
          <h1>Exportar datos</h1>
          <p>Descarga la actividad de tus estudiantes para tu registro o análisis externo.</p>
        </div>
      </div>

      <div className="xp-card">
        <span className="xp-lbl">Formato</span>
        <div className="xp-formats">
          <button className={"xp-fmt" + (fmt === "csv" ? " on" : "")} onClick={() => setFmt("csv")}>
            <span className="xpf-ic"><Icon name="file" size={22} /></span>
            <b>CSV</b>
            <span className="xpf-note">Tabla única de intentos. Ideal para hojas de cálculo.</span>
          </button>
          <button className={"xp-fmt" + (fmt === "xlsx" ? " on" : "")} onClick={() => setFmt("xlsx")}>
            <span className="xpf-ic"><Icon name="chart" size={22} /></span>
            <b>Excel (XLSX)</b>
            <span className="xpf-note">Libro completo con varias hojas de datos.</span>
          </button>
        </div>

        {fmt === "xlsx" && (
          <div className="xp-sheets">
            {SHEETS.map((s) => (
              <span key={s} className="xp-sheet">
                {s}
              </span>
            ))}
          </div>
        )}

        {error && <p className="xp-err">{error}</p>}

        <div className="xp-export-bar">
          <div className="xp-export-info">
            <b>{fmt === "csv" ? "levelup_intentos.csv" : "levelup_datos_completos.xlsx"}</b>
            <span>{fmt === "csv" ? "Un archivo CSV con todos los intentos." : "Un archivo Excel con 6 hojas de datos."}</span>
          </div>
          <button className="btn-pri xp-export-btn" onClick={handleExport} disabled={loading}>
            {loading ? "Generando…" : "Descargar"}
          </button>
        </div>
      </div>

      <InstitutionReport />

      <div className="xp-card">
        <h4>Qué incluye el detalle</h4>
        <div className="xp-sub">Algunas columnas clave de cada intento exportado.</div>
        <ul className="xp-fields">
          {FIELDS.map((f) => (
            <li key={f.k}>
              <b>{f.k}</b> — {f.d}
            </li>
          ))}
        </ul>
      </div>

      {toast && (
        <div className="xp-toast">
          <span className="xpt-ic">✓</span>
          <div>
            <b>Descarga iniciada</b>
            <span>Revisa tu carpeta de descargas.</span>
          </div>
        </div>
      )}
    </>
  );
}
