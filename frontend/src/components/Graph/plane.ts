/** Spec 003 G1: the plane's size and the pure helpers of the interactive graph. */
import { num, piDivisor, type GraphNumber } from "./families";
import { formatValue } from "./answer";
import type { GraphSpec } from "./InteractiveGraph";

export const W = 360;
export const H = 300;
export const PAD = 30;

/** How many values the answer holds, and where they start (FR-070). */
export function initialValues(spec: GraphSpec): number[] {
  if (spec.variant === "point") {
    const [xLo] = spec.view.x.map(num);
    const [yLo] = spec.view.y.map(num);
    const [sx, sy] = spec.view.step.map(num);
    // Distinct places near the lower-left corner, inside the view and on the grid.
    return (spec.handles ?? []).flatMap((_, i) => [
      Math.ceil(xLo / sx) * sx + (i + 1) * sx,
      Math.ceil(yLo / sy) * sy + sy,
    ]);
  }
  if (spec.variant === "tangent") return [0];
  if (spec.variant === "conic") {
    // As the points: the centre one step in from the lower-left corner, never where an answer
    // centred at the origin would be; one grid step of each size (G2, FR-082).
    const [xLo] = spec.view.x.map(num);
    const [yLo] = spec.view.y.map(num);
    const [sx, sy] = spec.view.step.map(num);
    const h = Math.ceil(xLo / sx) * sx + sx;
    const k = Math.ceil(yLo / sy) * sy + sy;
    if (spec.conic === "circle") return [h, k, sx];
    if (spec.conic === "parabola") {
      const pStep = num(spec.p_step ?? (spec.orientation === "vertical" ? sy : sx));
      const axisStep = spec.orientation === "vertical" ? sy : sx;
      return [h, k, Math.max(1, Math.round(axisStep / pStep)) * pStep];
    }
    return [h, k, sx, sy];
  }
  if (spec.variant === "derivative") return (spec.xs ?? []).map(() => 0);
  return (spec.params ?? []).map((p) => num(p.start));
}

export function piLabel(k: number, n: number): string {
  if (k === 0) return "0";
  const g = gcd(Math.abs(k), n);
  const a = k / g;
  const b = n / g;
  const top = a === 1 ? "π" : a === -1 ? "−π" : `${String(a).replace("-", "−")}π`;
  return b === 1 ? top : `${top}/${b}`;
}

function gcd(a: number, b: number): number {
  return b === 0 ? a : gcd(b, a % b);
}

/** The value as the student reads it: π fractions on a π grid, es-CO decimals otherwise. */
export function readValue(value: number, step: GraphNumber): string {
  const n = piDivisor(step);
  if (n !== null) {
    const k = Math.round((value * n) / Math.PI);
    if (Math.abs((k * Math.PI) / n - value) < 1e-3) return piLabel(k, n);
  }
  return formatValue(value).replace("-", "−").replace(".", ",");
}

