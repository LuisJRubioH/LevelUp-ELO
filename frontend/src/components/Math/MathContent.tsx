import { Fragment, useMemo } from "react";
import katex from "katex";
import "katex/dist/katex.min.css";
import "./MathContent.css";

type MathFormulaProps = {
  math: string;
  display?: boolean;
  ariaLabel?: string;
  className?: string;
};

/** Corrige escapes duplicados frecuentes al atravesar JSON, sin alterar saltos LaTeX. */
function normalizeLatex(source: string): string {
  let value = source.trim();
  if (value.startsWith("$$") && value.endsWith("$$")) value = value.slice(2, -2);
  else if (value.startsWith("$") && value.endsWith("$")) value = value.slice(1, -1);
  else if (
    (value.startsWith("\\(") && value.endsWith("\\)")) ||
    (value.startsWith("\\[") && value.endsWith("\\]"))
  ) {
    value = value.slice(2, -2);
  }

  // «30°» escrito con el signo ° del teclado: KaTeX lo deja como un símbolo suelto y en
  // pantalla queda separado del número («30 °»). Como exponente queda pegado, igual que
  // `30^\circ`. Dentro de un \text{…} no se toca: ahí un exponente no es válido.
  if (!/\\text\{[^}]*°/.test(value)) value = value.replace(/°/g, "{}^{\\circ}");

  return value
    .replace(/\\\\(?=[A-Za-z])/g, "\\")
    .replace(/\\(mathbb|mathbf|mathrm)([A-Z0-9])\b/g, "\\$1{$2}")
    .replace(/\\text\{✸\}|✸/g, "\\star")
    .replace(/○/g, "\\bigcirc");
}

/**
 * Un slot de fórmula al que le llega PROSA con `$...$` intercalado (pasa cuando
 * el autor del nodo escribe "$12mx^{2}-12m$ tratado como…" en `cases.division`
 * o en `methods.steps`) caía al fallback y el estudiante veía los delimitadores
 * en crudo. Se delega en MathText, que sí sabe mezclar texto y matemática.
 */
export function MathFormula(props: MathFormulaProps) {
  if (/(?<!\\)\$/.test(normalizeLatex(props.math))) {
    return <MathText text={props.math} className={props.className} />;
  }
  return <Katex {...props} />;
}

function Katex({ math, display = false, ariaLabel, className = "" }: MathFormulaProps) {
  const normalized = normalizeLatex(math);
  const rendered = useMemo(() => {
    try {
      return {
        html: katex.renderToString(normalized, {
          displayMode: display,
          throwOnError: true,
          strict: "warn",
          trust: false,
          output: "htmlAndMathml",
        }),
        failed: false,
      };
    } catch {
      return { html: "", failed: true };
    }
  }, [display, normalized]);

  // Un `aria-label` sobre un <span> pelado lo ignoran casi todos los lectores de
  // pantalla: solo nombran elementos con rol que admita nombre de autor. Con
  // role="img" la etiqueta SUSTITUYE al contenido, que es justo lo que se busca
  // — leer «tres cuartos» en vez de deletrear el MathML de \dfrac{3}{4}.
  // Sin `ariaLabel` no se pone rol: gana el MathML que emite KaTeX.
  const named = ariaLabel ? { role: "img" as const, "aria-label": ariaLabel } : {};

  if (rendered.failed) {
    return (
      <span
        className={`math-fallback ${display ? "math-display" : ""} ${className}`.trim()}
        role="img"
        aria-label={ariaLabel ?? normalized}
        data-math-error="true"
      >
        {normalized}
      </span>
    );
  }

  return (
    <span
      className={`math-rendered ${display ? "math-display" : ""} ${className}`.trim()}
      {...named}
      dangerouslySetInnerHTML={{ __html: rendered.html }}
    />
  );
}

// `**…**` en la prosa (nunca dentro de la matemática): el énfasis de un enunciado como
// «¿cuál **no** representa…?» o la regla de una lección. Sin él, el estudiante veía los
// asteriscos en crudo. Solo negrita: un `*` suelto puede ser un producto.
const BOLD = /(\*\*[^*\n]+?\*\*)/g;

function withBold(text: string) {
  if (!text.includes("**")) return text;
  return text
    .split(BOLD)
    .map((part, i) =>
      part.length > 4 && part.startsWith("**") && part.endsWith("**") ? (
        <strong key={i}>{part.slice(2, -2)}</strong>
      ) : (
        <Fragment key={i}>{part}</Fragment>
      ),
    );
}

type MathTextProps = {
  text: string;
  className?: string;
};

// Una tabla de datos escrita en Markdown dentro de un enunciado («| x | 1 | 2 |», luego
// «|---|---|---|»). Sin esto la tarjeta mostraba las barras y los guiones en un solo renglón y el
// estudiante no podía leer los datos. Va con spans (display: table) porque el enunciado vive
// dentro de un <p>, donde un <table> no es válido.
const TABLE_SEPARATOR = /^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$/;

function isTableBlock(block: string): boolean {
  const lines = block.trim().split("\n");
  return (
    lines.length >= 2 &&
    lines.every((line) => line.trim().startsWith("|")) &&
    TABLE_SEPARATOR.test(lines[1].trim())
  );
}

/** Las celdas de una fila; una barra dentro de `$…$` (un valor absoluto) no separa celdas. */
function tableCells(line: string): string[] {
  let row = line.trim();
  if (row.startsWith("|")) row = row.slice(1);
  if (row.endsWith("|") && !row.endsWith("\\|")) row = row.slice(0, -1);
  const cells: string[] = [];
  let current = "";
  let inMath = false;
  for (let i = 0; i < row.length; i += 1) {
    const char = row[i];
    if (char === "$" && row[i - 1] !== "\\") inMath = !inMath;
    if (char === "|" && !inMath) {
      cells.push(current.trim());
      current = "";
    } else {
      current += char;
    }
  }
  cells.push(current.trim());
  return cells;
}

function MathTable({ block }: { block: string }) {
  const [header, , ...body] = block.trim().split("\n");
  return (
    <span className="math-table-wrap">
      <span className="math-table" role="table">
        <span className="math-table-row math-table-head" role="row">
          {tableCells(header).map((cell, index) => (
            <span key={index} className="math-table-cell" role="columnheader">
              <MathText text={cell} />
            </span>
          ))}
        </span>
        {body.map((line, row) => (
          <span key={row} className="math-table-row" role="row">
            {tableCells(line).map((cell, index) => (
              <span key={index} className="math-table-cell" role="cell">
                <MathText text={cell} />
              </span>
            ))}
          </span>
        ))}
      </span>
    </span>
  );
}

/** Renderiza texto mixto con $, $$, \(...\) y \[...\] desde una sola implementación. */
export function MathText({ text, className = "" }: MathTextProps) {
  // Un texto con una tabla se parte en párrafos (renglón en blanco): cada tabla se dibuja como
  // tabla y cada párrafo como texto mixto. Un texto sin tabla sigue exactamente igual.
  const blocks = text.split(/\n\s*\n/);
  if (blocks.some(isTableBlock)) {
    return (
      <span className={className}>
        {blocks.map((block, index) =>
          isTableBlock(block) ? (
            <MathTable key={index} block={block} />
          ) : (
            <span key={index} className="math-paragraph">
              <MathText text={block.trim()} />
            </span>
          ),
        )}
      </span>
    );
  }
  // Un \$ dentro de la expresión es moneda, no el delimitador de cierre.
  const tokens = text.split(
    /(\$\$(?:\\\$|[\s\S])*?\$\$|\\\[[\s\S]+?\\\]|(?<!\\)\$(?:\\\$|[^$\n])+?(?<!\\)\$|\\\([\s\S]+?\\\))/g,
  );
  return (
    <span className={className}>
      {tokens.map((token, index) => {
        let math: string | null = null;
        let display = false;
        if (token.startsWith("$$") && token.endsWith("$$")) {
          math = token.slice(2, -2);
          display = true;
        } else if (token.startsWith("\\[") && token.endsWith("\\]")) {
          math = token.slice(2, -2);
          display = true;
        } else if (token.startsWith("$") && token.endsWith("$")) {
          math = token.slice(1, -1);
        } else if (token.startsWith("\\(") && token.endsWith("\\)")) {
          math = token.slice(2, -2);
        }
        // Una cadena de igualdades va un paso por renglón con los = alineados
        // (`\begin{aligned}`): en línea quedaba encajada en el párrafo y en el celular
        // se salía del ancho. Va como bloque propio, igual que `$$…$$`.
        if (math !== null && /\\begin\{aligned\}/.test(math)) display = true;

        return math === null ? (
          // Fuera de la matemática, «\$» es el signo de pesos escrito con escape.
          <Fragment key={index}>{withBold(token.replace(/\\\$/g, "$"))}</Fragment>
        ) : (
          // Katex y no MathFormula: el token ya viene sin delimitadores y
          // delegar de vuelta sería recursión infinita.
          <Katex key={index} math={math} display={display} />
        );
      })}
    </span>
  );
}
