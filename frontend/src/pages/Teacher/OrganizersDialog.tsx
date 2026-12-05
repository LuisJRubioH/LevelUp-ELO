/**
 * pages/Teacher/OrganizersDialog.tsx
 * ==================================
 * Spec 006 OR (FR-112, FR-113): the author of a test chooses its co-organisers — approved
 * colleagues who grade its open answers and read its results, classification, record and board,
 * and never edit, assign or archive it. The same colleagues can be added to the author's other
 * tests at once (the tests of a phase, or the final's).
 */

import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  teacherApi,
  type Colleague,
  type ExamTemplate,
  type TemplateOrganizer,
} from "../../api/teacher";

interface Props {
  template: ExamTemplate;
  /** The author's other tests, to add the same colleagues to. */
  others: ExamTemplate[];
  onClose: () => void;
}

export function OrganizersDialog({ template, others, onClose }: Props) {
  const [organizers, setOrganizers] = useState<TemplateOrganizer[] | null>(null);
  const [colleagues, setColleagues] = useState<Colleague[]>([]);
  const [picked, setPicked] = useState<number[]>([]);
  const [alsoTo, setAlsoTo] = useState<number[]>([]);
  const [filter, setFilter] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = () =>
    teacherApi
      .templateOrganizers(template.id)
      .then(setOrganizers)
      .catch(() => setError("No se pudieron leer los coorganizadores."));

  useEffect(() => {
    load();
    teacherApi
      .colleagues()
      .then(setColleagues)
      .catch(() => setError("No se pudo leer la lista de docentes."));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [template.id]);

  const current = useMemo(() => new Set((organizers ?? []).map((o) => o.teacher_id)), [organizers]);
  const needle = filter.trim().toLowerCase();
  const choices = colleagues.filter(
    (c) => !current.has(c.teacher_id) && (!needle || c.name.toLowerCase().includes(needle)),
  );

  const toggle = (list: number[], id: number) =>
    list.includes(id) ? list.filter((x) => x !== id) : [...list, id];

  const add = async () => {
    setSaving(true);
    setError("");
    setNotice("");
    try {
      await teacherApi.addOrganizers([template.id, ...alsoTo], picked);
      setNotice(
        alsoTo.length
          ? `Agregados a esta prueba y a ${alsoTo.length} más.`
          : "Agregados a esta prueba.",
      );
      setPicked([]);
      setAlsoTo([]);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudieron agregar.");
    } finally {
      setSaving(false);
    }
  };

  const remove = async (teacherId: number) => {
    setError("");
    try {
      await teacherApi.removeOrganizer(template.id, teacherId);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo quitar.");
    }
  };

  return (
    <div className="grp-backdrop center" onClick={onClose}>
      <motion.div
        className="grp-modal"
        style={{ width: "min(560px, 100%)" }}
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label="Coorganizadores"
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="gm-head">
          <h3>Coorganizadores · {template.title}</h3>
          <button className="gd-x" onClick={onClose} aria-label="Cerrar">
            ✕
          </button>
        </div>
        <p className="ex-hint" style={{ marginBottom: 14 }}>
          Califican las preguntas abiertas y ven resultados, clasificación, acta y tablero. No
          editan, no asignan ni archivan la prueba.
        </p>

        {error && <p className="gm-err" role="alert">{error}</p>}
        {notice && <p className="ex-hint" role="status">{notice}</p>}

        <div style={{ marginBottom: 18 }}>
          <span className="xp-lbl">Coorganizan ahora</span>
          {organizers === null ? (
            <p style={{ color: "var(--mute)", fontSize: 12.5 }}>Cargando…</p>
          ) : organizers.length === 0 ? (
            <p style={{ color: "var(--mute)", fontSize: 12.5 }}>Solo tú.</p>
          ) : (
            <ul className="ex-assign-list" aria-label="Coorganizadores actuales">
              {organizers.map((o) => (
                <li className="ex-assign-row" key={o.teacher_id}>
                  <div className="ar-b">{o.name}</div>
                  <button
                    className="ar-x"
                    onClick={() => remove(o.teacher_id)}
                    aria-label={`Quitar a ${o.name}`}
                  >
                    ✕
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <span className="xp-lbl">Agregar docentes</span>
        <input
          type="search"
          aria-label="Buscar docente"
          placeholder="Buscar por nombre"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          style={{ width: "100%", marginBottom: 8 }}
        />
        <div className="ex-grp-list" aria-label="Docentes">
          {choices.length === 0 ? (
            <p style={{ color: "var(--mute)", fontSize: 12.5 }}>No hay más docentes aprobados.</p>
          ) : (
            choices.map((c) => (
              <label key={c.teacher_id} className="ex-grp-opt">
                <input
                  type="checkbox"
                  checked={picked.includes(c.teacher_id)}
                  onChange={() => setPicked((p) => toggle(p, c.teacher_id))}
                />
                <span>{c.name}</span>
              </label>
            ))
          )}
        </div>

        {others.length > 0 && (
          <>
            <span className="xp-lbl" style={{ marginTop: 14, display: "block" }}>
              Agregarlos también a
            </span>
            <div className="ex-grp-list" aria-label="Otras pruebas">
              {others.map((t) => (
                <label key={t.id} className="ex-grp-opt">
                  <input
                    type="checkbox"
                    checked={alsoTo.includes(t.id)}
                    onChange={() => setAlsoTo((a) => toggle(a, t.id))}
                  />
                  <span>{t.title}</span>
                </label>
              ))}
            </div>
          </>
        )}

        <div className="gm-foot">
          <button className="btn-soft" onClick={onClose}>
            Cerrar
          </button>
          <button className="btn-pri" onClick={add} disabled={saving || picked.length === 0}>
            {saving
              ? "Guardando…"
              : picked.length > 1
                ? `Agregar ${picked.length} docentes`
                : "Agregar"}
          </button>
        </div>
      </motion.div>
    </div>
  );
}
