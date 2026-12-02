/**
 * Spec 006 AB3 (FR-065, FR-066): the template's teacher reviews its open answers by code, never by
 * name. A short answer shows what was typed and its automatic grade; a procedure shows its photo
 * and the AI's proposal. Every grade the teacher sets needs a reason and stays on record — who,
 * when, before, after — which the student also sees (when and why).
 */
import { useCallback, useEffect, useState } from "react";
import { MathText } from "../../components/Math/MathContent";
import {
  teacherApi,
  type ExamTemplate,
  type OpenAnswerReview,
  type OpenGrade,
} from "../../api/teacher";

const CRITERIA: { key: string; label: string }[] = [
  { key: "comprension", label: "Comprensión" },
  { key: "estrategia", label: "Estrategia" },
  { key: "ejecucion", label: "Ejecución" },
  { key: "justificacion", label: "Justificación" },
];

function gradeLabel(grade: OpenGrade | null): string {
  if (!grade) return "pendiente";
  if ("correct" in grade) return grade.correct ? "correcta" : "incorrecta";
  const total = CRITERIA.reduce((sum, c) => sum + ((grade as Record<string, number>)[c.key] ?? 0), 0);
  return `${total}/12`;
}

function Photo({ answerId }: { answerId: number }) {
  const [url, setUrl] = useState<string | null>(null);
  const [err, setErr] = useState(false);
  useEffect(() => {
    let alive = true;
    let made: string | null = null;
    teacherApi
      .openAnswerPhoto(answerId)
      .then((u) => {
        made = u;
        if (alive) setUrl(u);
      })
      .catch(() => alive && setErr(true));
    return () => {
      alive = false;
      if (made) URL.revokeObjectURL(made);
    };
  }, [answerId]);
  if (err) return <p className="oa-note">No se pudo cargar la foto.</p>;
  if (!url) return <p className="oa-note">Cargando la foto…</p>;
  return (
    <a href={url} target="_blank" rel="noreferrer" className="oa-photo">
      <img src={url} alt="Foto del procedimiento" />
    </a>
  );
}

function AnswerCard({ answer, onSaved }: { answer: OpenAnswerReview; onSaved: () => void }) {
  const isShort = answer.kind === "short";
  const start: Record<string, number> = (() => {
    const g = answer.grade && !("correct" in answer.grade) ? answer.grade : answer.ai_levels;
    return Object.fromEntries(
      CRITERIA.map((c) => [c.key, (g as Record<string, number> | null)?.[c.key] ?? 0]),
    );
  })();
  const [levels, setLevels] = useState<Record<string, number>>(start);
  const [correct, setCorrect] = useState<boolean>(
    answer.grade && "correct" in answer.grade ? answer.grade.correct : Boolean(answer.auto_correct),
  );
  const [reason, setReason] = useState("");
  const [saving, setSaving] = useState(false);
  const [err, setErr] = useState("");

  const save = async () => {
    if (reason.trim().length < 5) {
      setErr("Escribe el motivo (al menos 5 caracteres): queda a la vista del estudiante.");
      return;
    }
    setSaving(true);
    setErr("");
    try {
      const grade: OpenGrade = isShort
        ? { correct }
        : (levels as unknown as OpenGrade);
      await teacherApi.gradeOpenAnswer(answer.id, grade, reason.trim());
      setReason("");
      onSaved();
    } catch (e) {
      setErr(e instanceof Error ? e.message : "No se pudo guardar la calificación.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <article className="oa-card" aria-label={`Respuesta ${answer.code}`}>
      <header className="oa-head">
        <b className="oa-code">{answer.code}</b>
        <span className="oa-kind">{isShort ? "Respuesta corta" : "Procedimiento"}</span>
        <span className={"oa-state" + (answer.grade ? "" : " pending")}>
          {answer.grade
            ? `${gradeLabel(answer.grade)}${answer.manual ? " · a mano" : " · automática"}`
            : "pendiente"}
        </span>
      </header>
      <p className="oa-statement">
        <MathText text={answer.statement} />
      </p>

      {isShort ? (
        <div className="oa-body">
          <p>
            Respondió: <b>{answer.answer_text || "(en blanco)"}</b> · aceptadas:{" "}
            {answer.accepted_answers.join(" · ")}
          </p>
          <fieldset className="oa-choice">
            <legend>Calificación de {answer.code}</legend>
            <label>
              <input type="radio" checked={correct} onChange={() => setCorrect(true)} /> Correcta
            </label>
            <label>
              <input type="radio" checked={!correct} onChange={() => setCorrect(false)} /> Incorrecta
            </label>
          </fieldset>
        </div>
      ) : (
        <div className="oa-body">
          {(answer.same_photo_as?.length ?? 0) > 0 && (
            <p className="oa-dup" role="alert">
              Misma foto que {answer.same_photo_as?.join(", ")}: revisa si es una copia antes de
              calificar.
            </p>
          )}
          {answer.has_photo ? <Photo answerId={answer.id} /> : <p className="oa-note">Sin foto: vale 0.</p>}
          {answer.has_photo && (
            <p className="oa-note">
              La hoja debe llevar el código {answer.code}; si lleva otro, la foto no es de esta
              respuesta.
            </p>
          )}
          {answer.ai_levels ? (
            <p className="oa-note">
              Propuesta de la IA: {gradeLabel(answer.ai_levels as OpenGrade)}
              {answer.ai_feedback ? ` — ${answer.ai_feedback}` : ""}
            </p>
          ) : answer.has_photo ? (
            <p className="oa-note">
              {answer.ai_status === "no_key"
                ? "Sin propuesta de la IA (no hay clave configurada)."
                : answer.ai_status === "failed"
                  ? "La IA no pudo leer esta foto; califícala tú."
                  : "La IA aún no propone una calificación."}
            </p>
          ) : null}
          {answer.reference_solution && (
            <p className="oa-note">Solución de referencia: {answer.reference_solution}</p>
          )}
          <div className="oa-levels">
            {CRITERIA.map((c) => (
              <label key={c.key} className="gm-field">
                <span>
                  {c.label} de {answer.code}
                </span>
                <select
                  value={levels[c.key]}
                  onChange={(e) => setLevels((prev) => ({ ...prev, [c.key]: Number(e.target.value) }))}
                >
                  {[0, 1, 2, 3].map((n) => (
                    <option key={n} value={n}>
                      {n}
                    </option>
                  ))}
                </select>
              </label>
            ))}
          </div>
        </div>
      )}

      <label className="gm-field">
        <span>Motivo de la calificación de {answer.code} (lo verá el estudiante)</span>
        <textarea rows={2} maxLength={500} value={reason} onChange={(e) => setReason(e.target.value)} />
      </label>
      {err && (
        <p className="oa-err" role="alert">
          {err}
        </p>
      )}
      <button className="btn-pri" onClick={save} disabled={saving}>
        {saving ? "Guardando…" : `Guardar calificación de ${answer.code}`}
      </button>

      {answer.changes.length > 0 && (
        <ol className="oa-history" aria-label={`Cambios a mano de ${answer.code}`}>
          {answer.changes.map((ch, i) => (
            <li key={i}>
              {String(ch.changed_at).slice(0, 16)} · {gradeLabel(ch.grade_before)} →{" "}
              {gradeLabel(ch.grade_after)} · {ch.reason}
            </li>
          ))}
        </ol>
      )}
    </article>
  );
}

export function OpenAnswersDrawer({ template, onClose }: { template: ExamTemplate; onClose: () => void }) {
  const [answers, setAnswers] = useState<OpenAnswerReview[] | null>(null);
  const [err, setErr] = useState("");

  const load = useCallback(() => {
    teacherApi
      .openAnswers(template.id)
      .then(setAnswers)
      .catch(() => setErr("No se pudieron cargar las respuestas abiertas."));
  }, [template.id]);

  useEffect(() => {
    load();
  }, [load]);

  const pending = (answers ?? []).filter((a) => a.grade === null).length;

  return (
    <div className="grp-backdrop" onClick={onClose}>
      <aside
        className="grp-drawer oa-drawer"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label="Revisión de preguntas abiertas"
      >
        <div className="gd-head">
          <div className="gd-htop">
            <span className="gd-ic" style={{ background: "var(--accent)" }}>
              ✍️
            </span>
            <button className="gd-x" onClick={onClose} aria-label="Cerrar">
              ✕
            </button>
          </div>
          <h2>{template.title}</h2>
          <p className="gd-sub">
            Preguntas abiertas por código, sin nombres · {pending} pendiente{pending === 1 ? "" : "s"}
          </p>
        </div>
        <div className="gd-section">
          {err ? (
            <p className="oa-err" role="alert">
              {err}
            </p>
          ) : answers === null ? (
            <p style={{ color: "var(--mute)", fontSize: 13 }}>Cargando…</p>
          ) : answers.length === 0 ? (
            <p style={{ color: "var(--mute)", fontSize: 13 }}>Aún no hay respuestas abiertas.</p>
          ) : (
            answers.map((a) => <AnswerCard key={a.id} answer={a} onSaved={load} />)
          )}
        </div>
      </aside>
    </div>
  );
}
