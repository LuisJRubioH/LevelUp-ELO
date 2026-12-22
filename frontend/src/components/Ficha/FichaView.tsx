/**
 * components/Ficha/FichaView.tsx — una ficha de contenido (spec 008 FC, FR-087)
 * =============================================================================
 * Explicación corta, ejemplo resuelto y error típico de un subtema del mapa de 10.° y 11.°.
 * La dibujan la pantalla propia de la ficha (desde el mapa) y la práctica, en línea, tras
 * una respuesta fallada (FR-088). Solo texto: no guarda nada.
 *
 * El servidor manda bloques (párrafo, fórmula, lista, tabla) con las marcas en línea del autor:
 * `**negrita**`, `*cursiva*` y `$…$`. La matemática va siempre por MathText / MathFormula (D5).
 */

import { Fragment, type ReactNode } from "react";
import { useTranslation } from "react-i18next";
import type { Ficha, FichaBlock } from "../../api/student";
import { MathFormula, MathText } from "../Math/MathContent";
import "./FichaView.css";

// `**…**` y `*…*` fuera de la matemática; un `$…$` nunca se parte. Un `\$` es el signo de
// pesos, no un delimitador: `$\$1000$` es una sola fórmula (Estadística E10.C3, E11.P3).
const MARKS = /((?<!\\)\$(?:\\\$|[^$])+?(?<!\\)\$|\*\*[^*]+\*\*|\*[^*\s][^*]*\*)/g;

// Puntuación que toca una fórmula: la que la cierra («$x$.», «$x$»)…) y la que la abre («$x$»,
// ($x$). Va dentro de la fórmula, como texto, para que KaTeX no la separe de ella: si no, en el
// celular el punto o la comilla quedan solos en su propio renglón.
const TRAIL = /^[.,;:)»]+/;
const LEAD = /[«(]+$/;
const asText = (punct: string) => (punct ? `\\text{${punct}}` : "");

/** Texto con negrita, cursiva y matemática en línea. */
export function InlineText({ text }: { text: string }) {
  const parts = text.split(MARKS).filter(Boolean);
  const isMath = (p: string | undefined) => p !== undefined && p.startsWith("$");
  parts.forEach((part, i) => {
    if (!isMath(part)) return;
    let lead = "";
    let trail = "";
    const next = parts[i + 1];
    if (next !== undefined && !isMath(next) && !next.startsWith("*")) {
      trail = next.match(TRAIL)?.[0] ?? "";
      parts[i + 1] = next.slice(trail.length);
    }
    const prev = parts[i - 1];
    if (prev !== undefined && !isMath(prev) && !prev.endsWith("*")) {
      lead = prev.match(LEAD)?.[0] ?? "";
      parts[i - 1] = prev.slice(0, prev.length - lead.length);
    }
    if (lead || trail) parts[i] = `$${asText(lead)}${part.slice(1, -1)}${asText(trail)}$`;
  });
  return (
    <>
      {parts.map((part, i): ReactNode => {
        if (!part) return null;
        if (isMath(part)) return <MathText key={i} text={part} />;
        if (part.startsWith("**") && part.endsWith("**"))
          return <strong key={i}><InlineText text={part.slice(2, -2)} /></strong>;
        if (part.startsWith("*") && part.endsWith("*") && part.length > 2)
          return <em key={i}><InlineText text={part.slice(1, -1)} /></em>;
        return <Fragment key={i}>{part}</Fragment>;
      })}
    </>
  );
}

export function Blocks({ blocks }: { blocks: FichaBlock[] }) {
  return (
    <>
      {blocks.map((b, i) => {
        if (b.kind === "table")
          return (
            <div key={i} className="fv-table-wrap">
              <table className="fv-table">
                <thead>
                  <tr>
                    {(b.header ?? []).map((h, k) => (
                      <th key={k} scope="col"><InlineText text={h} /></th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {(b.rows ?? []).map((row, r) => (
                    <tr key={r}>
                      {row.map((cell, k) => (
                        <td key={k}><InlineText text={cell} /></td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          );
        if (b.kind === "image" && b.src)
          return (
            // A diagram (file named «…-esquema-…») is drawn smooth and kept to a readable width;
            // the picture of the typical mistake («…-trampa-…») is a small square, as on a lesson's
            // trap card; KatIA's art keeps its pixels.
            <figure
              key={i}
              className={
                "fv-figure" +
                (b.src.includes("-esquema-") ? " fv-diagram" : b.src.includes("-trampa-") ? " fv-trap" : "")
              }
            >
              <img src={b.src} alt={b.alt ?? ""} loading="lazy" />
            </figure>
          );
        if (b.kind === "math") return <div key={i} className="fv-math"><MathFormula math={b.text ?? ""} display /></div>;
        if (b.kind === "ul" || b.kind === "ol") {
          const List = b.kind;
          return (
            <List key={i} className={`fv-list fv-${b.kind}`}>
              {(b.items ?? []).map((item, k) => (
                <li key={k}><InlineText text={item} /></li>
              ))}
            </List>
          );
        }
        return <p key={i}><InlineText text={b.text ?? ""} /></p>;
      })}
    </>
  );
}

export function FichaView({ ficha, compact = false }: { ficha: Ficha; compact?: boolean }) {
  const { t } = useTranslation();
  return (
    <article className={`lue-ficha${compact ? " compact" : ""}`} aria-labelledby={`ficha-${ficha.id}`}>
      <header className="fv-head">
        <span className="fv-kicker">{t("ficha.kicker")} · {ficha.topic}</span>
        <h2 id={`ficha-${ficha.id}`}>{ficha.title}</h2>
        <p className="fv-purpose"><InlineText text={ficha.purpose} /></p>
        <p className="fv-before">
          <b>{t("ficha.before")}.</b> <InlineText text={ficha.prerequisites} />
        </p>
      </header>

      <section className="fv-section fv-idea">
        <h3><span className="fv-step">1</span>{t("ficha.idea")}</h3>
        <Blocks blocks={ficha.idea} />
      </section>

      <section className="fv-section fv-example">
        <h3><span className="fv-step">2</span>{t("ficha.example")}</h3>
        <Blocks blocks={ficha.example} />
      </section>

      <section className="fv-section fv-error">
        <h3><span className="fv-step">3</span>{t("ficha.error")}: <InlineText text={ficha.error.title} /></h3>
        <p className="fv-quote"><span className="fv-x" aria-hidden="true">✗</span> <InlineText text={ficha.error.quote} /></p>
        <Blocks blocks={ficha.error.body} />
      </section>
    </article>
  );
}
