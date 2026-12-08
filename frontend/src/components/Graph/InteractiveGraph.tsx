/**
 * Spec 003 G1 — the interactive graph of a lesson (FR-070 … FR-080; N14 … N17).
 *
 * One SVG plane, drawn without a library (owner, 2026-12-08). Seven variants:
 * - `point`: the student drags one to four points (or moves them with the arrow keys);
 * - `curve`: sliders move a family's parameters; a live count tells how many of the visible data
 *   points the curve passes through (FR-078, N17) — computed here, sending nothing;
 * - `tangent`: a handle turns a line through a fixed point of a fixed curve; nothing says whether
 *   it is right before «Comprobar» (FR-079);
 * - `explore`: sliders and a curve, no question, nothing sent (FR-080);
 * - `conic` (G2, FR-082): a centre or vertex that moves freely and size handles that move along
 *   their own axis and travel with it;
 * - `model` (G2, FR-083): sliders, and a live mean distance to the data that sends nothing;
 * - `derivative` (G2, FR-084): f drawn muted, one handle per abscissa that moves up and down.
 *
 * This component never grades: it reports the handles' values and the parent sends them.
 * Tick labels are SVG text (N16); every statement stays in MathText.
 */
import { useEffect, useId, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { motion, useReducedMotion } from "framer-motion";
import {
  conicPoints,
  evaluate,
  num,
  piDivisor,
  type ConicName,
  type FamilyName,
  type GraphNumber,
  type Orientation,
} from "./families";
import { snap } from "./answer";
import { H, PAD, W, piLabel, readValue } from "./plane";
import "./graph.css";

export type GraphParam = {
  name: string;
  label: string;
  range: [GraphNumber, GraphNumber];
  step: GraphNumber;
  start: GraphNumber;
};

export type GraphSpec = {
  variant: "point" | "curve" | "tangent" | "explore" | "conic" | "model" | "derivative";
  prompt?: string;
  view: { x: [GraphNumber, GraphNumber]; y: [GraphNumber, GraphNumber]; step: [GraphNumber, GraphNumber] };
  handles?: { id: string; label: string }[];
  any_order?: boolean;
  family?: FamilyName;
  params?: GraphParam[];
  data?: [GraphNumber, GraphNumber][];
  display_tolerance?: number;
  fixed?: number[];
  at?: GraphNumber;
  slope_step?: GraphNumber;
  slope_range?: [GraphNumber, GraphNumber];
  conic?: ConicName;
  orientation?: Orientation;
  p_step?: GraphNumber;
  xs?: GraphNumber[];
};

/** A handle that is not a free point of the `point` variant (G2). */
type Grip = {
  x: number;
  y: number;
  /** Which way the arrows and the finger move it. */
  axis: "both" | "x" | "y";
  label: string;
  testid: string;
  small?: boolean;
};

export function InteractiveGraph({
  spec,
  values,
  onChange,
  disabled = false,
  label,
}: {
  spec: GraphSpec;
  values: number[];
  onChange: (values: number[], moved: number) => void;
  disabled?: boolean;
  label: string;
}) {
  const svgRef = useRef<SVGSVGElement>(null);
  const dragging = useRef<number | null>(null);
  const reduceMotion = useReducedMotion();
  const titleId = useId();
  // Screen pixels per viewBox unit: the touch area stays 44 px however small the plane is drawn.
  const [unit, setUnit] = useState(1);
  useEffect(() => {
    const svg = svgRef.current;
    if (!svg || typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(([entry]) => setUnit(entry.contentRect.width / W || 1));
    observer.observe(svg);
    return () => observer.disconnect();
  }, []);
  const hitR = Math.max(26, 23 / unit);
  // The values as last emitted: a drag fires moves faster than the parent re-renders, and a move
  // computed from the render's `values` would undo the one before it.
  const latest = useRef(values);
  useEffect(() => {
    latest.current = values;
  }, [values]);
  const emit = (next: number[], index: number) => {
    latest.current = next;
    onChange(next, index);
  };

  const [xLo, xHi] = spec.view.x.map(num);
  const [yLo, yHi] = spec.view.y.map(num);
  const [sx, sy] = spec.view.step.map(num);
  const px = (x: number) => PAD + ((x - xLo) / (xHi - xLo)) * (W - 2 * PAD);
  const py = (y: number) => H - PAD - ((y - yLo) / (yHi - yLo)) * (H - 2 * PAD);
  const toData = (clientX: number, clientY: number) => {
    const svg = svgRef.current;
    const ctm = svg?.getScreenCTM();
    if (!svg || !ctm) return null;
    const point = new DOMPoint(clientX, clientY).matrixTransform(ctm.inverse());
    return {
      x: xLo + ((point.x - PAD) / (W - 2 * PAD)) * (xHi - xLo),
      y: yLo + ((H - PAD - point.y) / (H - 2 * PAD)) * (yHi - yLo),
    };
  };

  // ── What is drawn ─────────────────────────────────────────────────────────
  const curveParams =
    spec.variant === "tangent" || spec.variant === "derivative"
      ? (spec.fixed ?? [])
      : spec.variant === "point" || spec.variant === "conic"
        ? null
        : values;
  const curvePath = (() => {
    if (!spec.family || !curveParams) return "";
    const steps = 240;
    let d = "";
    let pen = false;
    for (let i = 0; i <= steps; i += 1) {
      const x = xLo + ((xHi - xLo) * i) / steps;
      const y = evaluate(spec.family, curveParams, x);
      const visible = y !== null && y >= yLo - (yHi - yLo) && y <= yHi + (yHi - yLo);
      if (!visible) {
        pen = false;
        continue;
      }
      d += `${pen ? "L" : "M"}${px(x).toFixed(2)},${py(y).toFixed(2)}`;
      pen = true;
    }
    return d;
  })();

  const data = (spec.data ?? []).map(([x, y]) => ({ x: num(x), y: num(y) }));
  // Only «Ajusta la curva» marks the points it passes through; a model is near them, not on them.
  const hits = data.map((p) => {
    if (!spec.family || spec.variant !== "curve") return false;
    const y = evaluate(spec.family, values, p.x);
    return y !== null && Math.abs(y - p.y) <= (spec.display_tolerance ?? 0);
  });

  // «Ajusta el modelo» (FR-083): the root-mean-square vertical distance, here only for the meter.
  const meanDistance = (() => {
    if (spec.variant !== "model" || !spec.family || data.length === 0) return null;
    let sum = 0;
    for (const p of data) {
      const y = evaluate(spec.family, values, p.x);
      if (y === null) return null;
      sum += (y - p.y) ** 2;
    }
    return Math.sqrt(sum / data.length);
  })();

  // «Atrapa la cónica» (FR-082): values = h, k, then the sizes (r · a, b · p).
  const span = Math.max(xHi - xLo, yHi - yLo) * 2;
  const pStep = num(spec.p_step ?? (spec.orientation === "vertical" ? sy : sx));
  const conicPaths =
    spec.variant === "conic" && spec.conic
      ? conicPoints(spec.conic, spec.orientation, values, span).map((branch) => {
          let d = "";
          let pen = false;
          for (const [x, y] of branch) {
            const near = x >= xLo - span && x <= xHi + span && y >= yLo - span && y <= yHi + span;
            if (!near || !Number.isFinite(x) || !Number.isFinite(y)) {
              pen = false;
              continue;
            }
            d += `${pen ? "L" : "M"}${px(x).toFixed(2)},${py(y).toFixed(2)}`;
            pen = true;
          }
          return d;
        })
      : [];
  const grips: Grip[] = (() => {
    if (spec.variant === "conic" && spec.conic) {
      const [h, k] = values;
      const centre: Grip = {
        x: h,
        y: k,
        axis: "both",
        label: `${spec.conic === "parabola" ? "Vértice" : "Centro"}: x = ${readValue(h, spec.view.step[0])}, y = ${readValue(k, spec.view.step[1])}. Muévelo con las flechas.`,
        testid: "graph-handle-centre",
      };
      if (spec.conic === "parabola") {
        const p = values[2];
        const vertical = spec.orientation === "vertical";
        return [
          centre,
          {
            x: vertical ? h : h + p,
            y: vertical ? k + p : k,
            axis: vertical ? "y" : "x",
            label: `Foco: a ${readValue(p, pStep)} del vértice. Muévelo con las flechas.`,
            testid: "graph-handle-p",
            small: true,
          },
        ];
      }
      const a = values[2];
      const first: Grip = {
        x: h + a,
        y: k,
        axis: "x",
        label: `${spec.conic === "circle" ? "Radio" : "Semieje horizontal"}: ${readValue(a, spec.view.step[0])}. Muévelo con las flechas.`,
        testid: spec.conic === "circle" ? "graph-handle-r" : "graph-handle-a",
        small: true,
      };
      if (spec.conic === "circle") return [centre, first];
      const b = values[3];
      return [
        centre,
        first,
        {
          x: h,
          y: k + b,
          axis: "y",
          label: `Semieje vertical: ${readValue(b, spec.view.step[1])}. Muévelo con las flechas.`,
          testid: "graph-handle-b",
          small: true,
        },
      ];
    }
    if (spec.variant === "derivative") {
      return (spec.xs ?? []).map((xv, i) => ({
        x: num(xv),
        y: values[i],
        axis: "y" as const,
        label: `Altura en x = ${readValue(num(xv), spec.view.step[0])}: ${readValue(values[i], spec.view.step[1])}. Muévela con las flechas.`,
        testid: `graph-handle-d${i}`,
      }));
    }
    return [];
  })();

  const x0 = spec.at !== undefined ? num(spec.at) : 0;
  const y0 = spec.variant === "tangent" && spec.family ? (evaluate(spec.family, spec.fixed ?? [], x0) ?? 0) : 0;
  // The tangent handle sits a fixed screen distance from the point, along the line.
  const slope = spec.variant === "tangent" ? values[0] : 0;
  const tangentHandle = (() => {
    const dxPx = 1;
    const dyPx = (slope * (H - 2 * PAD)) / (yHi - yLo) / ((W - 2 * PAD) / (xHi - xLo));
    const norm = Math.hypot(dxPx, dyPx);
    const reach = 70;
    return { hx: px(x0) + (reach * dxPx) / norm, hy: py(y0) - (reach * dyPx) / norm };
  })();

  // ── Moving ────────────────────────────────────────────────────────────────
  const setPoint = (index: number, x: number, y: number) => {
    const current = latest.current;
    const next = [...current];
    next[2 * index] = snap(x, sx, xLo, xHi);
    next[2 * index + 1] = snap(y, sy, yLo, yHi);
    if (next[2 * index] !== current[2 * index] || next[2 * index + 1] !== current[2 * index + 1]) {
      emit(next, index);
    }
  };
  const setSlope = (m: number) => {
    const step = num(spec.slope_step ?? 0.5);
    const [lo, hi] = (spec.slope_range ?? [-10, 10]).map(num);
    const next = snap(m, step, lo, hi);
    if (next !== latest.current[0]) emit([next], 0);
  };

  /** Moves grip `index` toward (x, y), along its own axis (G2). */
  const setGrip = (index: number, x: number, y: number) => {
    const current = latest.current;
    const next = [...current];
    if (spec.variant === "derivative") {
      next[index] = snap(y, sy, yLo, yHi);
    } else if (spec.variant === "conic") {
      const [h, k] = current;
      if (index === 0) {
        next[0] = snap(x, sx, xLo, xHi);
        next[1] = snap(y, sy, yLo, yHi);
      } else if (spec.conic === "parabola") {
        const reach = Math.max(xHi - xLo, yHi - yLo);
        const p = snap(spec.orientation === "vertical" ? y - k : x - h, pStep, -reach, reach);
        if (Math.abs(p) < 1e-9) return; // p = 0 is no parabola: the focus stays where it was
        next[2] = p;
      } else if (index === 1) {
        next[2] = snap(x - h, sx, sx, xHi - xLo);
      } else {
        next[3] = snap(y - k, sy, sy, yHi - yLo);
      }
    }
    if (next.some((v, i) => v !== current[i])) emit(next, index);
  };

  const startDrag = (event: PointerEvent<SVGGElement>) => {
    if (disabled) return;
    try {
      // Keeps a drag that leaves the plane; a pointer the browser no longer tracks has none.
      event.currentTarget.setPointerCapture(event.pointerId);
    } catch {
      /* the drag still works while the pointer stays on the plane */
    }
    dragging.current = Number(event.currentTarget.dataset.index);
  };
  const onPointerMove = (event: PointerEvent<SVGSVGElement>) => {
    if (dragging.current === null || disabled) return;
    const at = toData(event.clientX, event.clientY);
    if (!at) return;
    if (spec.variant === "tangent") {
      if (Math.abs(at.x - x0) > 1e-6) setSlope((at.y - y0) / (at.x - x0));
    } else if (grips.length > 0) {
      setGrip(dragging.current, at.x, at.y);
    } else {
      setPoint(dragging.current, at.x, at.y);
    }
  };
  const endDrag = () => {
    dragging.current = null;
  };

  const onPointKey = (index: number) => (event: KeyboardEvent<SVGGElement>) => {
    if (disabled) return;
    const times = event.shiftKey ? 5 : 1;
    const moves: Record<string, [number, number]> = {
      ArrowRight: [sx, 0],
      ArrowLeft: [-sx, 0],
      ArrowUp: [0, sy],
      ArrowDown: [0, -sy],
    };
    const move = moves[event.key];
    if (!move) return;
    event.preventDefault();
    const current = latest.current;
    setPoint(index, current[2 * index] + move[0] * times, current[2 * index + 1] + move[1] * times);
  };
  const onGripKey = (index: number) => (event: KeyboardEvent<SVGGElement>) => {
    if (disabled) return;
    const grip = grips[index];
    const times = event.shiftKey ? 5 : 1;
    // A parabola's focus steps by p_step; everything else by the grid.
    const stepX = spec.variant === "conic" && spec.conic === "parabola" && index === 1 ? pStep : sx;
    const stepY = spec.variant === "conic" && spec.conic === "parabola" && index === 1 ? pStep : sy;
    const moves: Record<string, [number, number]> = {
      ArrowRight: [stepX, 0],
      ArrowLeft: [-stepX, 0],
      ArrowUp: [0, stepY],
      ArrowDown: [0, -stepY],
    };
    let move = moves[event.key];
    if (!move) return;
    event.preventDefault();
    // A handle that moves along one axis takes every arrow: up and right grow it.
    if (grip.axis === "x" && move[0] === 0) move = [move[1] * (stepX / stepY), 0];
    if (grip.axis === "y" && move[1] === 0) move = [0, move[0] * (stepY / stepX)];
    let x = grip.x + move[0] * times;
    let y = grip.y + move[1] * times;
    // A parabola's focus may cross the vertex: skip p = 0.
    if (spec.variant === "conic" && spec.conic === "parabola" && index === 1) {
      const vertical = spec.orientation === "vertical";
      const p = (vertical ? y - values[1] : x - values[0]);
      if (Math.abs(p) < 1e-9) {
        const jump = Math.sign(vertical ? move[1] : move[0]) * pStep;
        if (vertical) y += jump;
        else x += jump;
      }
    }
    setGrip(index, x, y);
  };
  const onSlopeKey = (event: KeyboardEvent<SVGGElement>) => {
    if (disabled) return;
    const step = num(spec.slope_step ?? 0.5) * (event.shiftKey ? 5 : 1);
    const delta = { ArrowUp: step, ArrowRight: step, ArrowDown: -step, ArrowLeft: -step }[event.key];
    if (delta === undefined) return;
    event.preventDefault();
    setSlope(latest.current[0] + delta);
  };

  // ── Axes and grid ─────────────────────────────────────────────────────────
  const ticks = (lo: number, hi: number, step: number) => {
    const out: number[] = [];
    for (let k = Math.ceil(lo / step - 1e-9); k * step <= hi + 1e-9; k += 1) out.push(k);
    return out;
  };
  const xTicks = ticks(xLo, xHi, sx);
  const yTicks = ticks(yLo, yHi, sy);
  // A label on the plane's edge is cut by the border: only the inner ticks are labelled.
  const inside = (v: number, lo: number, hi: number) => v > lo + 1e-9 && v < hi - 1e-9;
  const xEvery = Math.ceil(xTicks.length / 8);
  const yEvery = Math.ceil(yTicks.length / 8);
  const axisY = yLo <= 0 && 0 <= yHi ? py(0) : py(yLo);
  const axisX = xLo <= 0 && 0 <= xHi ? px(0) : px(xLo);
  const xPi = piDivisor(spec.view.step[0]);
  const xLabel = (k: number) => (xPi !== null ? piLabel(k, xPi) : readValue(k * sx, sx));

  const pointHandles = spec.variant === "point" ? (spec.handles ?? []) : [];
  const hitCount = hits.filter(Boolean).length;

  return (
    <div className={`graph ${disabled ? "is-locked" : ""} ${spec.variant === "derivative" ? "is-derivative" : ""}`}>
      <svg
        ref={svgRef}
        className="graph-plane"
        viewBox={`0 0 ${W} ${H}`}
        role="group"
        aria-labelledby={titleId}
        onPointerMove={onPointerMove}
        onPointerUp={endDrag}
        onPointerCancel={endDrag}
        data-testid="graph-plane"
      >
        <title id={titleId}>{label}</title>
        <g className="graph-grid" aria-hidden="true">
          {xTicks.map((k) => (
            <line key={`gx${k}`} x1={px(k * sx)} x2={px(k * sx)} y1={py(yLo)} y2={py(yHi)} />
          ))}
          {yTicks.map((k) => (
            <line key={`gy${k}`} y1={py(k * sy)} y2={py(k * sy)} x1={px(xLo)} x2={px(xHi)} />
          ))}
        </g>
        <g className="graph-axes" aria-hidden="true">
          <line x1={px(xLo)} x2={px(xHi)} y1={axisY} y2={axisY} />
          <line y1={py(yLo)} y2={py(yHi)} x1={axisX} x2={axisX} />
          {xTicks
            .filter((k) => k !== 0 && k % xEvery === 0 && inside(k * sx, xLo, xHi))
            .map((k) => (
              <text key={`tx${k}`} x={px(k * sx)} y={axisY + 14} textAnchor="middle">
                {xLabel(k)}
              </text>
            ))}
          {yTicks
            .filter((k) => k !== 0 && k % yEvery === 0 && inside(k * sy, yLo, yHi))
            .map((k) => (
              <text key={`ty${k}`} x={axisX - 5} y={py(k * sy) + 4} textAnchor="end">
                {readValue(k * sy, sy)}
              </text>
            ))}
        </g>

        {curvePath && <path className="graph-curve" d={curvePath} aria-hidden="true" />}

        {data.map((p, i) => (
          <circle
            key={`d${i}`}
            className={`graph-datum ${hits[i] ? "is-hit" : ""}`}
            cx={px(p.x)}
            cy={py(p.y)}
            r={5}
            aria-hidden="true"
          />
        ))}

        {spec.variant === "tangent" && (
          <>
            <line
              className="graph-tangent"
              x1={px(xLo)}
              x2={px(xHi)}
              y1={py(y0 + slope * (xLo - x0))}
              y2={py(y0 + slope * (xHi - x0))}
              aria-hidden="true"
            />
            <circle className="graph-anchor" cx={px(x0)} cy={py(y0)} r={5} aria-hidden="true" />
            <g
              className="graph-handle"
              tabIndex={disabled ? -1 : 0}
              role="slider"
              aria-label="Inclinación de la recta"
              aria-valuemin={num((spec.slope_range ?? [-10, 10])[0])}
              aria-valuemax={num((spec.slope_range ?? [-10, 10])[1])}
              aria-valuenow={slope}
              aria-valuetext={`pendiente ${readValue(slope, spec.slope_step ?? 0.5)}`}
              aria-disabled={disabled}
              onPointerDown={startDrag}
              data-index={0}
              onKeyDown={onSlopeKey}
              data-testid="graph-handle-slope"
            >
              <circle className="graph-hit" cx={tangentHandle.hx} cy={tangentHandle.hy} r={hitR} />
              <circle className="graph-knob" cx={tangentHandle.hx} cy={tangentHandle.hy} r={8} />
            </g>
          </>
        )}

        {spec.variant === "conic" && spec.conic === "hyperbola" && (
          <g className="graph-guide" aria-hidden="true">
            <rect
              x={px(values[0] - values[2])}
              y={py(values[1] + values[3])}
              width={px(values[0] + values[2]) - px(values[0] - values[2])}
              height={py(values[1] - values[3]) - py(values[1] + values[3])}
            />
            {[1, -1].map((s) => (
              <line
                key={`as${s}`}
                x1={px(values[0] - span)}
                y1={py(values[1] - (s * values[3] * span) / values[2])}
                x2={px(values[0] + span)}
                y2={py(values[1] + (s * values[3] * span) / values[2])}
              />
            ))}
          </g>
        )}
        {conicPaths.map((d, i) => (
          <path key={`c${i}`} className="graph-curve" d={d} aria-hidden="true" data-testid="graph-conic" />
        ))}

        {spec.variant === "derivative" && (
          <polyline
            className="graph-sketch"
            points={grips.map((g) => `${px(g.x).toFixed(2)},${py(g.y).toFixed(2)}`).join(" ")}
            aria-hidden="true"
          />
        )}

        {grips.map((grip, i) => (
          <g
            key={grip.testid}
            className={`graph-handle ${grip.small ? "is-size" : ""}`}
            tabIndex={disabled ? -1 : 0}
            role="button"
            aria-roledescription="punto movible"
            aria-label={grip.label}
            aria-disabled={disabled}
            onPointerDown={startDrag}
            data-index={i}
            onKeyDown={onGripKey(i)}
            data-testid={grip.testid}
          >
            <circle className="graph-hit" cx={px(grip.x)} cy={py(grip.y)} r={grip.small ? hitR * 0.8 : hitR} />
            <circle className="graph-knob" cx={px(grip.x)} cy={py(grip.y)} r={grip.small ? 6 : 8} />
          </g>
        ))}

        {pointHandles.map((handle, i) => {
          const x = values[2 * i];
          const y = values[2 * i + 1];
          return (
            <motion.g
              key={handle.id}
              className="graph-handle"
              tabIndex={disabled ? -1 : 0}
              role="button"
              aria-roledescription="punto movible"
              aria-label={`${handle.label}: x = ${readValue(x, spec.view.step[0])}, y = ${readValue(y, spec.view.step[1])}. Muévelo con las flechas.`}
              aria-disabled={disabled}
              onPointerDown={startDrag}
              data-index={i}
              onKeyDown={onPointKey(i)}
              initial={reduceMotion ? false : { scale: 0.4, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              style={{ transformOrigin: `${px(x)}px ${py(y)}px` }}
              data-testid={`graph-handle-${handle.id}`}
            >
              <circle className="graph-hit" cx={px(x)} cy={py(y)} r={hitR} />
              <circle className="graph-knob" cx={px(x)} cy={py(y)} r={8} />
              <text className="graph-handle-label" x={px(x) + 11} y={py(y) - 11}>
                {handle.id}
              </text>
            </motion.g>
          );
        })}
      </svg>

      {(spec.variant === "curve" || spec.variant === "explore" || spec.variant === "model") && (
        <div className="graph-sliders">
          {(spec.params ?? []).map((p, i) => (
            <label key={p.name} className="graph-slider">
              <span>
                {p.label} <b>{readValue(values[i], p.step)}</b>
              </span>
              <input
                type="range"
                min={num(p.range[0])}
                max={num(p.range[1])}
                step={num(p.step)}
                value={values[i]}
                disabled={disabled}
                aria-valuetext={`${p.label}: ${readValue(values[i], p.step)}`}
                onChange={(event) => {
                  const next = [...latest.current];
                  next[i] = snap(Number(event.target.value), num(p.step), num(p.range[0]), num(p.range[1]));
                  emit(next, i);
                }}
                data-testid={`graph-param-${p.name}`}
              />
            </label>
          ))}
        </div>
      )}

      {spec.variant === "curve" && data.length > 0 && (
        <p className="graph-meter" role="status" data-testid="graph-meter">
          La curva pasa por{" "}
          <motion.b
            key={hitCount}
            initial={reduceMotion ? false : { scale: 1.4 }}
            animate={{ scale: 1 }}
          >
            {hitCount}
          </motion.b>{" "}
          de {data.length} puntos
        </p>
      )}
      {meanDistance !== null && (
        <p className="graph-meter" role="status" data-testid="graph-distance">
          Distancia media a los puntos:{" "}
          <motion.b
            key={readValue(meanDistance, 0.01)}
            initial={reduceMotion ? false : { scale: 1.2 }}
            animate={{ scale: 1 }}
          >
            {readValue(Math.round(meanDistance * 100) / 100, 0.01)}
          </motion.b>
        </p>
      )}
      {spec.variant === "conic" && (
        <p className="graph-readout" aria-hidden="true">
          {spec.conic === "parabola" ? "vértice" : "centro"} = ({readValue(values[0], spec.view.step[0])};{" "}
          {readValue(values[1], spec.view.step[1])})
          {spec.conic === "circle" && `   r = ${readValue(values[2], spec.view.step[0])}`}
          {spec.conic === "parabola" && `   p = ${readValue(values[2], pStep)}`}
          {(spec.conic === "ellipse" || spec.conic === "hyperbola") &&
            `   a = ${readValue(values[2], spec.view.step[0])}   b = ${readValue(values[3], spec.view.step[1])}`}
        </p>
      )}
      {spec.variant === "point" && (
        <p className="graph-readout" aria-hidden="true">
          {pointHandles
            .map((h, i) => `${h.id} = (${readValue(values[2 * i], spec.view.step[0])}; ${readValue(values[2 * i + 1], spec.view.step[1])})`)
            .join("   ")}
        </p>
      )}
      {spec.variant === "tangent" && (
        <p className="graph-readout" aria-hidden="true">
          pendiente = {readValue(slope, spec.slope_step ?? 0.5)}
        </p>
      )}
    </div>
  );
}
