/**
 * pages/Teacher/PaperPrint.tsx
 * ============================
 * Spec 006 PA (FR-118): the sheets on paper, ready to print — one per finalist, with their name,
 * institution and board code, each question in the order drawn for them and its options lettered
 * A, B, … in that order, a box per short answer, and each procedure on a page of its own that
 * carries only its answer code (the photo of that page goes to the AI with no name). Opened in a
 * tab of its own, outside the console, so the browser prints only the sheets.
 */

import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { teacherApi, type PrintedSheets } from "../../api/teacher";
import { resolveImageUrl } from "../../api/client";
import { MathText } from "../../components/Math/MathContent";
import "./PaperPrint.css";

const LETTERS = "ABCDEFGH";

export function PaperPrint() {
  const [params] = useSearchParams();
  const templateId = Number(params.get("template"));
  const sessions = (params.get("sessions") ?? "").split(",").filter(Boolean);
  const [data, setData] = useState<PrintedSheets | null>(null);
  const [err, setErr] = useState("");

  const nothing = !templateId || sessions.length === 0;

  useEffect(() => {
    if (nothing) return;
    teacherApi
      .printSheets(templateId, sessions)
      .then(setData)
      .catch((e) => setErr(e instanceof Error ? e.message : "No se pudieron leer las hojas."));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [templateId, params]);

  if (nothing) return <p className="pp-msg" role="alert">No hay hojas para imprimir.</p>;
  if (err) return <p className="pp-msg" role="alert">{err}</p>;
  if (!data) return <p className="pp-msg">Preparando las hojas…</p>;

  return (
    <div className="pp-root">
      <div className="pp-toolbar">
        <span>
          {data.sheets.length} {data.sheets.length === 1 ? "hoja" : "hojas"} · {data.title}
        </span>
        <button onClick={() => window.print()}>Imprimir</button>
      </div>
      {data.sheets.map((sheet) => (
        <article key={sheet.session_id} className="pp-sheet" aria-label={`Hoja de ${sheet.name}`}>
          <header className="pp-head">
            <div>
              <h1>{data.title}</h1>
              <p>
                {sheet.name} · {sheet.institution}
              </p>
            </div>
            <div className="pp-code" aria-label="Código del finalista">
              <span>Código</span>
              <strong>{sheet.code}</strong>
            </div>
          </header>
          <p className="pp-rules">
            Tiempo: {data.time_limit_min} minutos. Encierra en un círculo la letra de una sola
            opción por pregunta. Las respuestas cortas van en su recuadro. Cada procedimiento va en
            su propia hoja, que lleva solo su código: no escribas tu nombre en ella.
          </p>
          <ol className="pp-items">
            {sheet.items.map((item) => (
              <li key={item.item_id} className="pp-item">
                <div className="pp-q">
                  <span className="pp-n">{item.number}.</span>
                  <MathText text={item.content} />
                </div>
                {item.image_url && <img src={resolveImageUrl(item.image_url)} alt="" className={`pp-img${item.image_size ? ` pp-${item.image_size}` : ""}`} />}
                <ul className="pp-opts">
                  {item.options.map((option, k) => (
                    <li key={option}>
                      <span className="pp-letter">{LETTERS[k]}</span>
                      <MathText text={option} />
                    </li>
                  ))}
                </ul>
              </li>
            ))}
          </ol>
          {sheet.short_questions.map((q, k) => (
            <section key={q.id} className="pp-short">
              <h2>Respuesta corta {k + 1}</h2>
              <MathText text={q.statement} />
              <div className="pp-box" aria-hidden="true" />
            </section>
          ))}
          {sheet.procedures.map((p) => (
            <section key={p.id} className="pp-proc" aria-label={`Procedimiento ${p.code}`}>
              <header className="pp-head">
                <h2>Procedimiento</h2>
                <div className="pp-code">
                  <span>Código de la respuesta</span>
                  <strong>{p.code}</strong>
                </div>
              </header>
              <p className="pp-rules">Escribe solo este código en la hoja. No escribas tu nombre.</p>
              <MathText text={p.statement} />
              <div className="pp-space" aria-hidden="true" />
            </section>
          ))}
        </article>
      ))}
    </div>
  );
}
