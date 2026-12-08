/**
 * Spec 003 G1 — the interactive graph of a lesson (FR-070 … FR-080; N14 … N17).
 *
 * One SVG plane, drawn without a library (owner, 2026-12-08). Four variants:
 * - `point`: the student drags one to four points (or moves them with the arrow keys);
 * - `curve`: sliders move a family's parameters; a live count tells how many of the visible data
 *   points the curve passes through (FR-078, N17) — computed here, sending nothing;
 * - `tangent`: a handle turns a line through a fixed point of a fixed curve; nothing says whether
 *   it is right before «Comprobar» (FR-079);
 * - `explore`: sliders and a curve, no question, nothing sent (FR-080).
 *
 * This component never grades: it reports the handles' values and the parent sends them.
 * Tick labels are SVG text (N16); every statement stays in MathText.
 */
import { useEffect, useId, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { evaluate, num, piDivisor, type FamilyName, type GraphNumber } from "./families";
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
  variant: "point" | "curve" | "tangent" | "explore";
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
    spec.variant === "tangent" ? (spec.fixed ?? []) : spec.variant === "point" ? null : values;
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
  const hits = data.map((p) => {
    if (!spec.family) return false;
    const y = evaluate(spec.family, values, p.x);
    return y !== null && Math.abs(y - p.y) <= (spec.display_tolerance ?? 0);
  });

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
    const next = [...values];
    next[2 * index] = snap(x, sx, xLo, xHi);
    next[2 * index + 1] = snap(y, sy, yLo, yHi);
    if (next[2 * index] !== values[2 * index] || next[2 * index + 1] !== values[2 * index + 1]) {
      onChange(next, index);
    }
  };
  const setSlope = (m: number) => {
    const step = num(spec.slope_step ?? 0.5);
    const [lo, hi] = (spec.slope_range ?? [-10, 10]).map(num);
    const next = snap(m, step, lo, hi);
    if (next !== values[0]) onChange([next], 0);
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
    setPoint(index, values[2 * index] + move[0] * times, values[2 * index + 1] + move[1] * times);
  };
  const onSlopeKey = (event: KeyboardEvent<SVGGElement>) => {
    if (disabled) return;
    const step = num(spec.slope_step ?? 0.5) * (event.shiftKey ? 5 : 1);
    const delta = { ArrowUp: step, ArrowRight: step, ArrowDown: -step, ArrowLeft: -step }[event.key];
    if (delta === undefined) return;
    event.preventDefault();
    setSlope(values[0] + delta);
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
    <div className={`graph ${disabled ? "is-locked" : ""}`}>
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

      {(spec.variant === "curve" || spec.variant === "explore") && (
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
                  const next = [...values];
                  next[i] = snap(Number(event.target.value), num(p.step), num(p.range[0]), num(p.range[1]));
                  onChange(next, i);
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
