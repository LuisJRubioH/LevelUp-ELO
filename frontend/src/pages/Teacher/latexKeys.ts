/**
 * pages/Teacher/latexKeys.ts — Los botones de fórmula del editor (spec 008 FR-175): qué escribe
 * cada uno donde está el cursor. Fuera de una fórmula abre y cierra los $; dentro, no.
 */
import { MATH_TOKENS } from "../../components/Math/latex";

export interface LatexKey {
  name: string;
  /** Cómo se dibuja el botón, en LaTeX. */
  face: string;
  before: string;
  after: string;
  /** Lo que lo precede cuando empieza una fórmula nueva (la base de una potencia). */
  base?: string;
}

export const LATEX_KEYS: LatexKey[] = [
  { name: "Fracción", face: "\\frac{a}{b}", before: "\\frac{", after: "}{}" },
  { name: "Raíz", face: "\\sqrt{x}", before: "\\sqrt{", after: "}" },
  { name: "Potencia", face: "x^2", before: "^{", after: "}", base: "x" },
  { name: "Subíndice", face: "x_1", before: "_{", after: "}", base: "x" },
  { name: "Pi", face: "\\pi", before: "\\pi ", after: "" },
  { name: "Theta", face: "\\theta", before: "\\theta ", after: "" },
  { name: "Seno", face: "\\operatorname{sen}", before: "\\sen ", after: "" },
  { name: "Menor o igual", face: "\\leq", before: "\\leq ", after: "" },
  { name: "Grados", face: "{}^{\\circ}", before: "^{\\circ}", after: "" },
];

/** ¿La posición cae dentro de una fórmula, cerrada o todavía sin cerrar? */
function insideFormula(text: string, at: number): boolean {
  let from = 0;
  for (const [i, part] of text.split(MATH_TOKENS).entries()) {
    const to = from + part.length;
    if (i % 2 && at > from && at < to) return true;
    if (i % 2 === 0 && at >= from && at <= to) {
      const line = text.slice(from, at).split("\n").pop() ?? "";
      if ((line.match(/(?<!\\)\$/g)?.length ?? 0) % 2) return true;
    }
    from = to;
  }
  return false;
}

/** El texto con la tecla puesta sobre la selección, y dónde queda el cursor. */
export function pressKey(
  text: string,
  start: number,
  end: number,
  key: LatexKey,
): { text: string; cursor: number } {
  const chosen = text.slice(start, end);
  const inside = insideFormula(text, start);
  if (!inside && key.name === "Grados") {
    return { text: `${text.slice(0, end)}°${text.slice(end)}`, cursor: end + 1 };
  }
  const base = inside ? "" : (key.base ?? "");
  // Con algo elegido, la potencia y el subíndice se cuelgan de lo elegido.
  const hang = chosen && key.base ? chosen : base;
  const fill = chosen && key.base ? "" : chosen;
  // `\pi` pegado a una letra sería otro comando: el espacio solo hace falta dentro de la fórmula.
  const before = inside ? key.before : key.before.trimEnd();
  const opening = (inside ? "" : "$") + hang + before + fill;
  const closing = key.after + (inside ? "" : "$");
  const rest = text.slice(end);
  // El cursor queda en el primer hueco: con la fracción ya llena arriba, en el de abajo.
  const jump = fill && key.after.startsWith("}{") ? 2 : fill && key.after ? key.after.length : 0;
  const done = !key.after && !inside ? closing.length : jump;
  return {
    text: text.slice(0, start) + opening + closing + rest,
    cursor: start + opening.length + done,
  };
}
