/**
 * pages/Teacher/PaperDrawer.tsx
 * =============================
 * Spec 006 PA (FR-117 … FR-122): the final's sheets on paper — an extraordinary plan, kept ready
 * in case the room cannot take the test in Oulad. The organiser picks the finalists, prepares one
 * sheet each (a new attempt, or the one running on a phone continued on paper) and prints them;
 * after the test each sheet is captured here — the letter marked per question, the short answers,
 * each procedure's photo or its blank mark — and a typing mistake is corrected with a reason.
 */

import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  teacherApi,
  type ExamTemplate,
  type PaperFinalist,
  type PaperOverview,
  type PaperSheetDetail,
  type PaperState,
} from "../../api/teacher";
import { MathText } from "../../components/Math/MathContent";

const LETTERS = "ABCDEFGH";

const STATE_LABEL: Record<PaperState, string> = {
  available: "Sin hoja",
  online: "Presentando en el celular",
  sheet: "Hoja por digitar",
  done: "Presentada",
};

function printUrl(templateId: number, sessions: string[]): string {
  return `/teacher/paper-print?template=${templateId}&sessions=${sessions.join(",")}`;
}

function SheetForm({
  sessionId,
  onDone,
  onBack,
}: {
  sessionId: string;
  onDone: (message: string) => void;
  onBack: () => void;
}) {
  const [sheet, setSheet] = useState<PaperSheetDetail | null>(null);
  const [marks, setMarks] = useState<Record<string, string | null>>({});
  const [texts, setTexts] = useState<Record<string, string>>({});
  const [blank, setBlank] = useState<number[]>([]);
  const [reason, setReason] = useState("");
  const [reviewing, setReviewing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [err, setErr] = useState("");

  const load = () =>
    teacherApi
      .paperSheet(sessionId)
      .then((s) => {
        setSheet(s);
        setMarks(Object.fromEntries(s.items.map((i) => [i.item_id, s.prefill.items[i.item_id] ?? null])));
        setTexts(Object.fromEntries(s.short_questions.map((q) => [String(q.id), s.prefill.open[String(q.id)] ?? ""])));
      })
      .catch((e) => setErr(e instanceof Error ? e.message : "No se pudo leer la hoja."));

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  if (!sheet) {
    return err ? <p className="oa-err" role="alert">{err}</p> : <p className="ex-hint">Cargando…</p>;
  }

  const correcting = sheet.captured;
  const letterOf = (itemId: string) => {
    const item = sheet.items.find((i) => i.item_id === itemId);
    const k = item && marks[itemId] ? item.options.indexOf(marks[itemId] as string) : -1;
    return k >= 0 ? LETTERS[k] : "—";
  };
  const missing = sheet.procedures.filter((p) => !p.has_photo && !blank.includes(p.id));

  const upload = async (questionId: number, file: File | undefined) => {
    if (!file) return;
    setErr("");
    try {
      await teacherApi.paperPhoto(sessionId, questionId, file);
      setBlank((b) => b.filter((x) => x !== questionId));
      await load();
    } catch (e) {
      setErr(e instanceof Error ? e.message : "No se pudo subir la foto.");
    }
  };

  const save = async () => {
    setSaving(true);
    setErr("");
    const answers = sheet.items.map((i) => ({ item_id: i.item_id, selected_option: marks[i.item_id] ?? null }));
    const open_answers = sheet.short_questions.map((q) => ({ question_id: q.id, text: texts[String(q.id)] ?? "" }));
    try {
      const grade = correcting
        ? await teacherApi.correctSheet(sessionId, { answers, open_answers, reason })
        : await teacherApi.captureSheet(sessionId, { answers, open_answers, blank_procedures: blank });
      onDone(
        `${sheet.name}: ${grade.correct_count} de ${grade.total_questions} de opción múltiple` +
          (correcting ? " (corregida)." : " (digitada)."),
      );
    } catch (e) {
      setErr(e instanceof Error ? e.message : "No se pudo guardar la hoja.");
      setReviewing(false);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div aria-label={correcting ? "Corregir hoja" : "Digitar hoja"}>
      <div className="pa-sheet-head">
        <button className="btn-soft" onClick={onBack}>
          ← Volver
        </button>
        <div>
          <strong>{sheet.name}</strong> · <span className="pa-code">{sheet.code}</span>
          <div className="ex-hint">{sheet.institution}</div>
        </div>
      </div>
      {sheet.prefill_source === "phone" && (
        <p className="ex-hint">Vienen marcadas las opciones que alcanzó a guardar en el celular: compáralas con la hoja.</p>
      )}
      {err && <p className="oa-err" role="alert">{err}</p>}

      {reviewing ? (
        <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} aria-label="Revisión">
          <p className="ex-hint">Compara con la hoja antes de guardar.</p>
          <ol className="pa-review">
            {sheet.items.map((i) => (
              <li key={i.item_id}>
                <span>{i.number}</span>
                <b>{letterOf(i.item_id)}</b>
              </li>
            ))}
          </ol>
          {sheet.short_questions.map((q, k) => (
            <p key={q.id} className="oa-note">
              Respuesta corta {k + 1}: «{texts[String(q.id)] || "en blanco"}»
            </p>
          ))}
          {!correcting &&
            sheet.procedures.map((p) => (
              <p key={p.id} className="oa-note">
                {p.code}: {p.has_photo ? "foto subida" : "en blanco"}
              </p>
            ))}
          <div className="gm-foot">
            <button className="btn-soft" onClick={() => setReviewing(false)}>
              Seguir editando
            </button>
            <button className="btn-pri" onClick={save} disabled={saving}>
              {saving ? "Guardando…" : correcting ? "Guardar corrección" : "Guardar hoja"}
            </button>
          </div>
        </motion.div>
      ) : (
        <>
          <ol className="pa-items">
            {sheet.items.map((item) => (
              <li key={item.item_id} className="pa-item">
                <div className="pa-q">
                  <span className="pa-n">{item.number}</span>
                  <MathText text={item.content} className="pa-content" />
                </div>
                <div className="pa-opts" role="radiogroup" aria-label={`Pregunta ${item.number}`}>
                  {item.options.map((option, k) => (
                    <label key={option} className={marks[item.item_id] === option ? "pa-opt on" : "pa-opt"}>
                      <input
                        type="radio"
                        name={item.item_id}
                        checked={marks[item.item_id] === option}
                        onChange={() => setMarks((m) => ({ ...m, [item.item_id]: option }))}
                        aria-label={`${item.number} ${LETTERS[k]}`}
                      />
                      <b>{LETTERS[k]}</b>
                      <MathText text={option} />
                    </label>
                  ))}
                  <label className={marks[item.item_id] == null ? "pa-opt on" : "pa-opt"}>
                    <input
                      type="radio"
                      name={item.item_id}
                      checked={marks[item.item_id] == null}
                      onChange={() => setMarks((m) => ({ ...m, [item.item_id]: null }))}
                      aria-label={`${item.number} sin marcar`}
                    />
                    <b>—</b> Sin marcar
                  </label>
                </div>
              </li>
            ))}
          </ol>
          {sheet.short_questions.map((q, k) => (
            <label key={q.id} className="pa-short">
              <span className="xp-lbl">Respuesta corta {k + 1}</span>
              <MathText text={q.statement} />
              <input
                type="text"
                value={texts[String(q.id)] ?? ""}
                maxLength={500}
                onChange={(e) => setTexts((t) => ({ ...t, [String(q.id)]: e.target.value }))}
                aria-label={`Respuesta corta ${k + 1}`}
              />
            </label>
          ))}
          {!correcting &&
            sheet.procedures.map((p) => (
              <div key={p.id} className="pa-proc">
                <span className="oa-code">{p.code}</span>
                <MathText text={p.statement} />
                {p.has_photo ? (
                  <p className="oa-note">Foto subida. Puedes reemplazarla.</p>
                ) : null}
                <input
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  aria-label={`Foto de ${p.code}`}
                  onChange={(e) => upload(p.id, e.target.files?.[0])}
                />
                {!p.has_photo && (
                  <label className="oa-note">
                    <input
                      type="checkbox"
                      aria-label={`${p.code} en blanco`}
                      checked={blank.includes(p.id)}
                      onChange={() =>
                        setBlank((b) => (b.includes(p.id) ? b.filter((x) => x !== p.id) : [...b, p.id]))
                      }
                    />{" "}
                    En blanco
                  </label>
                )}
              </div>
            ))}
          {correcting && (
            <label className="pa-short">
              <span className="xp-lbl">Motivo de la corrección</span>
              <textarea
                value={reason}
                maxLength={500}
                onChange={(e) => setReason(e.target.value)}
                aria-label="Motivo de la corrección"
                placeholder="Por ejemplo: la pregunta 7 se digitó con otra letra."
              />
            </label>
          )}
          <div className="gm-foot">
            {missing.length > 0 && !correcting && (
              <span className="oa-err">Cada procedimiento lleva su foto o la marca «en blanco».</span>
            )}
            <button
              className="btn-pri"
              onClick={() => setReviewing(true)}
              disabled={(!correcting && missing.length > 0) || (correcting && reason.trim().length < 5)}
            >
              Revisar
            </button>
          </div>
        </>
      )}
    </div>
  );
}

export function PaperDrawer({ template, onClose }: { template: ExamTemplate; onClose: () => void }) {
  const [data, setData] = useState<PaperOverview | null>(null);
  const [picked, setPicked] = useState<number[]>([]);
  const [open, setOpen] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [notice, setNotice] = useState("");

  const load = () =>
    teacherApi
      .paperOverview(template.id)
      .then(setData)
      .catch((e) => setErr(e instanceof Error ? e.message : "No se pudieron leer los finalistas."));

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [template.id]);

  const choosable = useMemo(
    () => (data?.finalists ?? []).filter((f) => f.state !== "done"),
    [data],
  );

  const prepare = async () => {
    setBusy(true);
    setErr("");
    setNotice("");
    try {
      const made = await teacherApi.prepareSheets(template.id, picked);
      const refused = made.refused.map((r) => `${r.name ?? r.user_id}: ${r.reason}`);
      setNotice(
        `${made.sheets.length} ${made.sheets.length === 1 ? "hoja lista" : "hojas listas"}.` +
          (refused.length ? ` Sin hoja — ${refused.join("; ")}` : ""),
      );
      setPicked([]);
      await load();
      if (made.sheets.length) {
        window.open(printUrl(template.id, made.sheets.map((s) => s.session_id)), "_blank", "noopener");
      }
    } catch (e) {
      setErr(e instanceof Error ? e.message : "No se pudieron preparar las hojas.");
    } finally {
      setBusy(false);
    }
  };

  const waiting = (f: PaperFinalist) => f.sheets.filter((s) => !s.captured);
  const allWaiting = (data?.finalists ?? []).flatMap((f) => waiting(f).map((s) => s.session_id));

  return (
    <div className="grp-backdrop" onClick={onClose}>
      <aside
        className="grp-drawer oa-drawer"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label="Hojas en papel"
      >
        <div className="gd-head">
          <div className="gd-htop">
            <span className="gd-ic" style={{ background: "var(--accent-2)" }}>
              ✎
            </span>
            <button className="gd-x" onClick={onClose} aria-label="Cerrar">
              ✕
            </button>
          </div>
          <h2>{template.title}</h2>
          <p className="gd-sub">
            Plan extraordinario: si la sala no puede presentar en Oulad, cada finalista responde una
            hoja impresa con sus propias preguntas y aquí se digita. Mientras la hoja espera, no
            puede presentar en línea y la clasificación queda provisional.
          </p>
        </div>
        <div className="gd-section">
          {err && <p className="oa-err" role="alert">{err}</p>}
          {notice && <p className="ex-hint" role="status">{notice}</p>}
          {open ? (
            <SheetForm
              sessionId={open}
              onBack={() => setOpen(null)}
              onDone={(message) => {
                setOpen(null);
                setNotice(message);
                load();
              }}
            />
          ) : data === null ? (
            <p className="ex-hint">Cargando…</p>
          ) : data.finalists.length === 0 ? (
            <p className="ex-hint">Esta prueba todavía no tiene estudiantes asignados.</p>
          ) : (
            <>
              <div className="pa-toolbar">
                <button className="btn-pri" disabled={busy || picked.length === 0} onClick={prepare}>
                  {busy ? "Preparando…" : `Preparar e imprimir ${picked.length || ""} ${picked.length === 1 ? "hoja" : "hojas"}`}
                </button>
                <button
                  className="btn-soft"
                  disabled={choosable.length === 0}
                  onClick={() =>
                    setPicked(picked.length === choosable.length ? [] : choosable.map((f) => f.user_id))
                  }
                >
                  {picked.length === choosable.length && choosable.length ? "Quitar todos" : "Elegir todos"}
                </button>
                {allWaiting.length > 0 && (
                  <a className="btn-soft" href={printUrl(template.id, allWaiting)} target="_blank" rel="noopener">
                    Reimprimir las {allWaiting.length} por digitar
                  </a>
                )}
              </div>
              <table className="cl-table pa-table">
                <thead>
                  <tr>
                    <th />
                    <th>Código</th>
                    <th>Finalista</th>
                    <th>Estado</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {data.finalists.map((f) => {
                    const pending = waiting(f)[0];
                    const captured = f.sheets.filter((s) => s.captured);
                    return (
                      <tr key={f.user_id}>
                        <td>
                          {f.state !== "done" && (
                            <input
                              type="checkbox"
                              aria-label={`Elegir a ${f.name}`}
                              checked={picked.includes(f.user_id)}
                              onChange={() =>
                                setPicked((p) =>
                                  p.includes(f.user_id) ? p.filter((x) => x !== f.user_id) : [...p, f.user_id],
                                )
                              }
                            />
                          )}
                        </td>
                        <td className="pa-code">{f.code}</td>
                        <td>
                          {f.name}
                          <div className="ex-hint">{f.institution}</div>
                        </td>
                        <td>
                          {STATE_LABEL[f.state]}
                          {captured.map((s) => (
                            <div key={s.session_id} className="ex-hint">
                              {s.log.map((e) => (
                                <span key={`${e.kind}-${e.at}`} title={e.reason ?? undefined}>
                                  {e.kind === "capture" ? "Digitada" : "Corregida"} por {e.by} · {e.at.slice(0, 16)}
                                  <br />
                                </span>
                              ))}
                            </div>
                          ))}
                        </td>
                        <td>
                          {pending && (
                            <button className="ex-act results" onClick={() => setOpen(pending.session_id)}>
                              Digitar
                            </button>
                          )}
                          {captured.map((s) => (
                            <button key={s.session_id} className="ex-act edit" onClick={() => setOpen(s.session_id)}>
                              Corregir
                            </button>
                          ))}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </>
          )}
        </div>
      </aside>
    </div>
  );
}
