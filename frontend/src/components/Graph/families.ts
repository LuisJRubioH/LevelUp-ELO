/**
 * Spec 003 G1 (FR-076): the curve families, the browser half. Mirrors `FAMILIES` in
 * `src/domain/learning/graph.py`; `tests/fixtures/graph_family_samples.json` holds the values
 * both must agree on to 1e-9 (SC-007, `e2e/spec003-g1-graph.spec.ts`).
 *
 * The browser draws with these; it never grades: the server does (FR-071).
 */

export type FamilyName =
  | "linear"
  | "quadratic"
  | "cubic"
  | "sine"
  | "cosine"
  | "exponential"
  | "logarithmic";

type Family = {
  params: string[];
  f: (x: number, p: number[]) => number;
  df: (x: number, p: number[]) => number;
  ok?: (x: number, p: number[]) => boolean;
};

const expOk = (p: number[]) => p[1] > 0 && p[1] !== 1;

export const FAMILIES: Record<FamilyName, Family> = {
  linear: { params: ["m", "b"], f: (x, p) => p[0] * x + p[1], df: (_x, p) => p[0] },
  quadratic: {
    params: ["a", "h", "k"],
    f: (x, p) => p[0] * (x - p[1]) ** 2 + p[2],
    df: (x, p) => 2 * p[0] * (x - p[1]),
  },
  cubic: {
    params: ["a", "b", "c", "d"],
    f: (x, p) => p[0] * x ** 3 + p[1] * x ** 2 + p[2] * x + p[3],
    df: (x, p) => 3 * p[0] * x ** 2 + 2 * p[1] * x + p[2],
  },
  sine: {
    params: ["A", "B", "C", "D"],
    f: (x, p) => p[0] * Math.sin(p[1] * (x - p[2])) + p[3],
    df: (x, p) => p[0] * p[1] * Math.cos(p[1] * (x - p[2])),
  },
  cosine: {
    params: ["A", "B", "C", "D"],
    f: (x, p) => p[0] * Math.cos(p[1] * (x - p[2])) + p[3],
    df: (x, p) => -p[0] * p[1] * Math.sin(p[1] * (x - p[2])),
  },
  exponential: {
    params: ["a", "b", "c"],
    f: (x, p) => p[0] * p[1] ** x + p[2],
    df: (x, p) => p[0] * p[1] ** x * Math.log(p[1]),
    ok: (_x, p) => expOk(p),
  },
  logarithmic: {
    params: ["a", "b", "c"],
    f: (x, p) => (p[0] * Math.log(x)) / Math.log(p[1]) + p[2],
    df: (x, p) => p[0] / (x * Math.log(p[1])),
    ok: (x, p) => x > 0 && expOk(p),
  },
};

function call(kind: "f" | "df", family: FamilyName, params: number[], x: number): number | null {
  const spec = FAMILIES[family];
  if (spec.ok && !spec.ok(x, params)) return null;
  const value = spec[kind](x, params);
  return Number.isFinite(value) ? value : null;
}

/** f(x) for the family, or null where it is not defined. */
export const evaluate = (family: FamilyName, params: number[], x: number) =>
  call("f", family, params, x);

/** f′(x) for the family, or null where it is not defined. */
export const derivative = (family: FamilyName, params: number[], x: number) =>
  call("df", family, params, x);

/** A JSON number, or a string `pi`, `-2pi`, `pi/6`, `3pi/4` (as `graph.number` reads it). */
export type GraphNumber = number | string;

const PI_RE = /^(-?)(\d+(?:\.\d+)?)?pi(?:\/(\d+))?$/;

export function num(value: GraphNumber): number {
  if (typeof value === "number") return value;
  const match = PI_RE.exec(value.replace(/\s/g, ""));
  if (!match) throw new Error(`not a number: ${value}`);
  const sign = match[1] ? -1 : 1;
  const factor = match[2] ? Number(match[2]) : 1;
  const divisor = match[3] ? Number(match[3]) : 1;
  return (sign * factor * Math.PI) / divisor;
}

/** The π fraction a step names (`pi/6` → 6, `pi` → 1), or null for a plain number. */
export function piDivisor(step: GraphNumber): number | null {
  if (typeof step === "number") return null;
  const match = PI_RE.exec(step.replace(/\s/g, ""));
  if (!match || (match[2] && match[2] !== "1")) return null;
  return match[3] ? Number(match[3]) : 1;
}

// ── Conics (spec 003 G2, FR-082): `a` is the horizontal semi-axis, `b` the vertical one ───

export type ConicName = "circle" | "ellipse" | "hyperbola" | "parabola";
export type Orientation = "vertical" | "horizontal";

/** The implicit equation's left side minus its right side, as `graph.conic_residual`. */
export function conicResidual(
  conic: ConicName,
  orientation: Orientation | null | undefined,
  p: number[],
  x: number,
  y: number,
): number {
  const dx = x - p[0];
  const dy = y - p[1];
  if (conic === "circle") return dx ** 2 + dy ** 2 - p[2] ** 2;
  if (conic === "ellipse") return dx ** 2 / p[2] ** 2 + dy ** 2 / p[3] ** 2 - 1;
  if (conic === "hyperbola") {
    const sign = orientation === "horizontal" ? 1 : -1;
    return sign * (dx ** 2 / p[2] ** 2 - dy ** 2 / p[3] ** 2) - 1;
  }
  return orientation === "vertical" ? dx ** 2 - 4 * p[2] * dy : dy ** 2 - 4 * p[2] * dx;
}

/** Points along the conic, one list per branch, reaching `span` beyond the centre. */
export function conicPoints(
  conic: ConicName,
  orientation: Orientation | null | undefined,
  p: number[],
  span: number,
): [number, number][][] {
  const [h, k] = p;
  const steps = 240;
  const range = (lo: number, hi: number) =>
    Array.from({ length: steps + 1 }, (_, i) => lo + ((hi - lo) * i) / steps);
  if (conic === "circle" || conic === "ellipse") {
    const a = p[2];
    const b = conic === "circle" ? p[2] : p[3];
    return [range(0, 2 * Math.PI).map((t) => [h + a * Math.cos(t), k + b * Math.sin(t)])];
  }
  if (conic === "hyperbola") {
    const [a, b] = [p[2], p[3]];
    const reach = Math.asinh(span / Math.min(a, b));
    return [1, -1].map((s) =>
      range(-reach, reach).map((t): [number, number] =>
        orientation === "horizontal"
          ? [h + s * a * Math.cosh(t), k + b * Math.sinh(t)]
          : [h + a * Math.sinh(t), k + s * b * Math.cosh(t)],
      ),
    );
  }
  const q = p[2];
  return [
    range(-span, span).map((t): [number, number] =>
      orientation === "vertical" ? [h + t, k + (t * t) / (4 * q)] : [h + (t * t) / (4 * q), k + t],
    ),
  ];
}
