/**
 * components/Math/latex.ts — Lo que MathContent y el editor de preguntas comparten del LaTeX:
 * cómo se parte un texto en prosa y fórmulas, las funciones en español y qué impide dibujar una
 * fórmula (spec 008 FR-175).
 */
import katex from "katex";

/** Parte un texto mixto en prosa y fórmulas: `$…$`, `$$…$$`, `\(…\)` y `\[…\]`. */
export const MATH_TOKENS =
  /(\$\$(?:\\\$|[\s\S])*?\$\$|\\\[[\s\S]+?\\\]|(?<!\\)\$(?:\\\$|[^$\n])+?(?<!\\)\$|\\\([\s\S]+?\\\))/g;

/** Las funciones con su nombre en español, que LaTeX no trae: `\sen x` se lee «sen x» (spec 008 FR-175). */
export const SPANISH_MACROS: Record<string, string> = {
  "\\sen": "\\operatorname{sen}",
  "\\tg": "\\operatorname{tg}",
  "\\arcsen": "\\operatorname{arcsen}",
  "\\arctg": "\\operatorname{arctg}",
};

/** Corrige escapes duplicados frecuentes al atravesar JSON, sin alterar saltos LaTeX. */
export function normalizeLatex(source: string): string {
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

export interface FormulaProblem {
  message: string;
  /** El texto ya corregido, cuando basta cerrar lo que quedó abierto. */
  fixed?: string;
}

/** Cuántas llaves quedan sin cerrar (negativo: sobra una que cierra). */
function openBraces(math: string): number {
  let depth = 0;
  for (const brace of math.match(/(?<!\\)[{}]/g) ?? []) {
    depth += brace === "{" ? 1 : -1;
    if (depth < 0) return depth;
  }
  return depth;
}

/** Lo primero que impide dibujar las fórmulas de un texto, dicho para quien lo escribe; null si
 *  todas se dibujan. Usa la misma partición y el mismo KaTeX que la vista del estudiante. */
export function formulaProblem(text: string): FormulaProblem | null {
  const tokens = text.split(MATH_TOKENS);
  for (const [index, token] of tokens.entries()) {
    // `split` con un grupo deja la prosa en las posiciones pares y las fórmulas en las impares.
    if (index % 2 === 0) {
      const loose = token.match(/(?<!\\)\$/g)?.length ?? 0;
      if (loose === 0) continue;
      const problem: FormulaProblem = { message: "Falta cerrar una fórmula con $" };
      if (loose === 1) {
        const closed = token.replace(/(?<!\\)\$[^\n]*/, (rest) => `${rest.trimEnd()}$`);
        problem.fixed = [...tokens.slice(0, index), closed, ...tokens.slice(index + 1)].join("");
      }
      return problem;
    }
    const width = token.startsWith("$$") || token.startsWith("\\") ? 2 : 1;
    const math = token.slice(width, -width);
    const open = openBraces(math);
    if (open > 0) {
      const closed = token.slice(0, -width) + "}".repeat(open) + token.slice(-width);
      return {
        message: open === 1 ? "Falta cerrar una llave" : `Falta cerrar ${open} llaves`,
        fixed: [...tokens.slice(0, index), closed, ...tokens.slice(index + 1)].join(""),
      };
    }
    if (open < 0) return { message: "Sobra una llave }" };
    try {
      katex.renderToString(normalizeLatex(token), {
        throwOnError: true,
        strict: false,
        trust: false,
        macros: { ...SPANISH_MACROS },
      });
    } catch (error) {
      const unknown = /Undefined control sequence: (\\[A-Za-z]+)/.exec(String(error));
      return {
        message: unknown
          ? `No conocemos el comando ${unknown[1]}`
          : "Esta fórmula no se puede dibujar todavía",
      };
    }
  }
  return null;
}
