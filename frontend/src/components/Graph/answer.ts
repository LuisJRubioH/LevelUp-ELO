/**
 * Spec 003 G1 (FR-070): the answer string, the browser half — the handles' numbers, a point as
 * decimal separator, at most four decimals, separated by `;`. `graph.format_answer` and
 * `graph.parse_answer` are the server half; the server refuses anything else (FR-071).
 */

export function formatValue(value: number): string {
  const text = (Math.round(value * 10_000) / 10_000).toFixed(4).replace(/\.?0+$/, "");
  return text === "-0" || text === "" ? "0" : text;
}

export const formatAnswer = (values: number[]) => values.map(formatValue).join(";");

const ANSWER_RE = /^-?\d{1,4}(?:\.\d{1,4})?(?:;-?\d{1,4}(?:\.\d{1,4})?){0,11}$/;

/** A stored answer back into numbers (FR-075), or null when it holds another count. */
export function parseAnswer(text: string | undefined, count: number): number[] | null {
  if (!text || !ANSWER_RE.test(text)) return null;
  const values = text.split(";").map(Number);
  return values.length === count ? values : null;
}

/** Snap to the nearest multiple of `step`, clamped to [lo, hi]. */
export function snap(value: number, step: number, lo: number, hi: number): number {
  const snapped = Math.round(value / step) * step;
  const inside = Math.min(hi, Math.max(lo, snapped));
  // A clamp may land off the grid; step back inside.
  if (Math.abs(inside / step - Math.round(inside / step)) > 1e-9) {
    return inside === hi ? Math.floor(hi / step) * step : Math.ceil(lo / step) * step;
  }
  return inside;
}
