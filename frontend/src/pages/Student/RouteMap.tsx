/**
 * pages/Student/RouteMap.tsx — la ruta de 10.° y 11.° sobre el sendero (spec 008 RM, FR-096)
 * ==========================================================================================
 * El mismo sendero de piedras que el mapa de 8.° (CourseMap.css), pero sus nodos son los pasos
 * del mapa de contenido: un subtema o una lección de entrada, en el orden del mapa, con un
 * cartel por unidad (N1 … N4). Dentro de una unidad, cada paso se abre cuando se completa el
 * anterior (spec 008 FR-117; el servidor manda `blocked`); la ruta marca el siguiente paso
 * («¡Aquí!») y la hoja de cada paso nombra sus prerrequisitos como consejo. Un subtema abre su
 * hoja (objetivo, respuestas, «Practicar», «Leer la ficha»); una lección abre su pantalla. El
 * cartel de una unidad abre su escena (UnitScene.tsx, FR-119).
 *
 * Delivery UR (la docente del equipo, 2026-12-27, «Pasarlo al código», tras el boceto de la ruta):
 * el tramo recorrido va en violeta sólido y el resto punteado (FR-145); «Continuar mi ruta» queda
 * abajo y lleva al paso actual (FR-146); un índice de las unidades lleva a cada cartel (FR-147); en
 * una pantalla ancha la hoja de un paso se abre al lado del paso (FR-148).
 *
 * Delivery VB (boceto de entrada y ruta, «Pasarlo al código», 2026-12-28): un paso con candado ya
 * no repite bajo su nombre que se abre al completar el anterior; al tocarlo, una hoja dice qué paso
 * lo abre y lleva al paso en que va el estudiante (FR-163).
 */

import { useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { AnimatePresence, motion } from "framer-motion";
import type { RouteStep } from "../../api/student";
import { usePracticeStore } from "../../stores/practiceStore";
import { MapBands } from "./MapBands";
import { mapBands, routeUnitBackground } from "./mapBackgrounds";
import { UnitScene } from "./UnitScene";
import { COURSE_COVERS, UNIT_IMAGES } from "./unitImages";
import { UNIT_PORTALS } from "./unitPortals";

// geometría del lienzo: la misma que CourseMap (el PNG del camino se calza con GAP)
const MAP_W = 402;
const LANES: Record<string, number> = { C: 50, R: 71, L: 29 };
const LANE_SEQ = ["C", "R", "C", "L"];
const TOP = 86;
const GAP = 92;
const BOTTOM = 120;
// El paso se completa con estas respuestas (spec 008 FR-094) o con 4 aciertos en 5 seguidas
// (FR-128, texto por FR-133); el servidor decide el estado.
const DONE_ANSWERS = 5;
// FR-148: desde este ancho la hoja de un paso se abre al lado del paso, no encima del mapa.
const SIDE_SHEET_MIN = 1100;
const SIDE_W = 340;

type Anchor = { left: number; top: number };

/**
 * FR-148: dónde va la hoja, a la derecha del mapa y a la altura del paso, dentro de la ventana.
 * Sin sitio a la derecha (o en pantalla angosta) la hoja se abre como siempre, centrada.
 */
function sideAnchor(node: HTMLElement): Anchor | null {
  if (typeof window === "undefined" || window.innerWidth < SIDE_SHEET_MIN) return null;
  const canvas = node.closest(".lm-canvas")?.getBoundingClientRect();
  if (!canvas) return null;
  const left = canvas.right + 20;
  if (left + SIDE_W > window.innerWidth - 16) return null;
  const rect = node.getBoundingClientRect();
  const top = Math.min(
    Math.max(80, rect.top + rect.height / 2 - 150),
    Math.max(80, window.innerHeight - 16 - 440),
  );
  return { left, top };
}

/** Lleva a un elemento del mapa; sin animación si la persona pidió menos movimiento. */
function goTo(el: Element | null | undefined) {
  if (!el) return;
  const still =
    typeof window !== "undefined" &&
    window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  el.scrollIntoView?.({ block: "center", behavior: still ? "auto" : "smooth" });
}

type Slot =
  | { kind: "unit"; y: number; unit: string; title: string; n: number }
  | {
      kind: "step";
      y: number;
      x: number;
      lane: string;
      i: number;
      step: RouteStep;
    };

function short(t: string): string {
  return t.length > 42 ? t.slice(0, 40) + "…" : t;
}

const Check = () => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth={3}
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M5 12.5l4.5 4.5L19 7" />
  </svg>
);
const Book = () => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth={2}
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M4 5a2 2 0 0 1 2-2h6v16H6a2 2 0 0 0-2 2V5z" />
    <path d="M20 5a2 2 0 0 0-2-2h-6v16h6a2 2 0 0 1 2 2V5z" />
  </svg>
);
const Bolt = () => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth={2.2}
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M13 3 5 14h6l-1 7 8-11h-6l1-7z" />
  </svg>
);

const Lock = () => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth={2.2}
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <rect x="5" y="11" width="14" height="10" rx="2" />
    <path d="M8 11V8a4 4 0 0 1 8 0v3" />
  </svg>
);

export function RouteMap({
  steps,
  courseId,
  preview = false,
}: {
  steps: RouteStep[];
  courseId: string;
  preview?: boolean;
}) {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const startSession = usePracticeStore((s) => s.startSession);
  const [open, setOpen] = useState<RouteStep | null>(null);
  // FR-148: en pantalla ancha, la hoja va al lado del nodo que la abrió.
  const [anchor, setAnchor] = useState<Anchor | null>(null);
  // FR-163: el paso con candado que se tocó, para decir qué lo abre.
  const [locked, setLocked] = useState<RouteStep | null>(null);
  // La escena abierta: la unidad (N1 … N4), su número en la ruta y su título.
  const [scene, setScene] = useState<{ unit: string; n: number; title: string } | null>(
    null,
  );

  // Spec 008 FR-143: on opening, the route scrolls to the step the student is on.
  const scrolled = useRef(false);
  useEffect(() => {
    if (scrolled.current || steps.length === 0) return;
    scrolled.current = true;
    const here = document.querySelector('.node-anchor[data-current="true"]');
    here?.scrollIntoView?.({ block: "center" });
  }, [steps.length]);

  // Escape cierra la hoja o la escena.
  useEffect(() => {
    if (!open && !scene) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      setOpen(null);
      setScene(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, scene]);

  const { slots, units, height, bands, segments } = useMemo(() => {
    const out: Slot[] = [];
    let slot = 0;
    let unit = "";
    let units = 0;
    steps.forEach((step, i) => {
      if (step.unit !== unit) {
        unit = step.unit;
        units += 1;
        out.push({
          kind: "unit",
          y: TOP + slot * GAP,
          unit,
          title: step.unit_title,
          n: units,
        });
        slot += 1;
      }
      const lane = LANE_SEQ[i % LANE_SEQ.length];
      out.push({
        kind: "step",
        y: TOP + slot * GAP,
        x: (LANES[lane] / 100) * MAP_W,
        lane,
        i,
        step,
      });
      slot += 1;
    });
    const nodes = out.filter(
      (s): s is Extract<Slot, { kind: "step" }> => s.kind === "step",
    );
    const segs = [];
    for (let k = 0; k < nodes.length - 1; k++) {
      const a = nodes[k];
      const b = nodes[k + 1];
      const dy = b.y - a.y;
      segs.push({
        d: `M ${a.x} ${a.y} C ${a.x} ${a.y + dy * 0.5}, ${b.x} ${b.y - dy * 0.5}, ${b.x} ${b.y}`,
        traveled: a.step.state === "completed",
      });
    }
    const h = TOP + Math.max(0, slot - 1) * GAP + BOTTOM;
    return {
      slots: out,
      units: out.filter((s): s is Extract<Slot, { kind: "unit" }> => s.kind === "unit"),
      height: h,
      bands: mapBands(
        out.map((s) => ({
          y: s.y,
          bg: routeUnitBackground(courseId, s.kind === "unit" ? s.unit : s.step.unit),
        })),
        GAP,
        h,
      ),
      segments: segs,
    };
  }, [steps, courseId]);

  // El paso en que va el estudiante y su unidad (FR-146, FR-147).
  const current = steps.find((s) => s.state === "current") ?? null;

  // Spec 008 FR-164 (entrega VC): «Continuar mi ruta» abre el paso actual, como tocar su nodo.
  // La ruta ya abre en ese paso (FR-143), así que solo desplazarse hasta él no hacía nada visible.
  const goToCurrent = () => {
    const here = document.querySelector<HTMLElement>('.node-anchor[data-current="true"]');
    goTo(here);
    const node = here?.querySelector<HTMLButtonElement>("button.node");
    node?.focus({ preventScroll: true });
    if (current) openStep(current, node ?? undefined);
  };

  const goToUnit = (unit: string) =>
    goTo(document.querySelector(`button.lm-unit[data-unit="${CSS.escape(unit)}"]`));

  const openStep = (step: RouteStep, from?: HTMLElement) => {
    // FR-117: no se abre; FR-163: una hoja dice qué paso lo abre.
    if (step.state === "blocked") {
      setLocked(step);
      return;
    }
    setScene(null);
    setAnchor(from ? sideAnchor(from) : null);
    if (step.kind === "lesson" && step.lesson) {
      navigate(
        `/student/course/${courseId}/leccion/${encodeURIComponent(step.lesson.id)}`,
      );
      return;
    }
    setOpen(step);
  };

  const practise = (step: RouteStep) => {
    startSession(courseId, undefined, step.topic, step.subtopic);
    navigate("/student");
  };

  return (
    <>
      <div className="lm-stage">
        {/* portada del curso: KatIA en el mundo de este grado (FR-122) */}
        {COURSE_COVERS[courseId] && (
          <figure className="lm-cover">
            <img src={COURSE_COVERS[courseId]} alt="" aria-hidden="true" />
          </figure>
        )}
        <p className="lm-route-note">{t("courseMap.route.free")}</p>
        <div className="lm-route-body">
        {/* FR-147: las unidades del curso, siempre a la vista; la del paso actual dice su nombre. */}
        <nav className="lm-units" aria-label={t("courseMap.route.unitsAria")}>
          <span className="lm-units-k">{t("courseMap.route.units")}</span>
          {units.map((u) => {
            const isHere = current?.unit === u.unit;
            return (
              <button
                key={"i" + u.unit}
                type="button"
                className={"lm-uidx" + (isHere ? " here" : "")}
                onClick={() => goToUnit(u.unit)}
                aria-current={isHere ? "step" : undefined}
                aria-label={`${t("courseMap.route.unit", { n: u.n })}: ${u.title}`}
                title={u.title}
              >
                <span className="lm-uidx-n" aria-hidden="true">
                  {u.unit}
                </span>
                <span className="lm-uidx-t" aria-hidden="true">
                  {u.title}
                </span>
              </button>
            );
          })}
        </nav>
        <div className="lm-canvas" style={{ height }}>
          {/* fondo de cada unidad: el lugar donde está KatIA en ella */}
          <MapBands bands={bands} />
          <svg
            className="lm-trail"
            width={MAP_W}
            height={height}
            viewBox={`0 0 ${MAP_W} ${height}`}
            preserveAspectRatio="none"
            aria-hidden="true"
          >
            {segments.map((s, i) => (
              <path key={"r" + i} className="trail-ribbon" d={s.d} />
            ))}
            {segments.map((s, i) => (
              <path
                key={"s" + i}
                className={
                  "trail-stones " + (s.traveled ? "traveled" : "upcoming")
                }
                d={s.d}
              />
            ))}
          </svg>

          <div className="map-nodes">
            {slots.map((slot) =>
              slot.kind === "unit" ? (
                <button
                  key={"u" + slot.unit}
                  className="lm-unit"
                  data-unit={slot.unit}
                  style={{ top: slot.y }}
                  onClick={() =>
                    setScene({ unit: slot.unit, n: slot.n, title: slot.title })
                  }
                  aria-label={t("courseMap.route.sceneAria", { n: slot.n })}
                >
                  <span className="lm-unit-k">
                    {t("courseMap.route.unit", { n: slot.n })}
                  </span>
                  <span className="lm-unit-t">{slot.title}</span>
                  <span className="lm-unit-cta">{t("courseMap.route.seeScene")}</span>
                </button>
              ) : (
                <div
                  key={slot.step.step_id}
                  className={`node-anchor ${slot.lane === "R" ? "lbl-left" : "lbl-right"}`}
                  style={{ left: slot.x, top: slot.y }}
                  data-current={slot.step.state === "current" ? "true" : undefined}
                >
                  <button
                    className={`node ${slot.step.state}${slot.step.kind === "lesson" ? " lesson" : ""}`}
                    onClick={(e) => openStep(slot.step, e.currentTarget)}
                    aria-disabled={slot.step.state === "blocked" ? true : undefined}
                    aria-label={`${slot.step.title}: ${t(`courseMap.state.${slot.step.state}`)}`}
                    title={slot.step.title}
                  >
                    <span className="disc">
                      {slot.step.state === "completed" ? (
                        <span className="glyph">
                          <Check />
                        </span>
                      ) : slot.step.state === "blocked" ? (
                        <span className="glyph">
                          <Lock />
                        </span>
                      ) : slot.step.state === "current" ||
                        slot.step.kind === "lesson" ? (
                        <span className="glyph">
                          <Book />
                        </span>
                      ) : (
                        <span className="elo">{slot.i + 1}</span>
                      )}
                    </span>
                  </button>
                  <span className="node-label">
                    {/* «¡Aquí!» va con la etiqueta del paso, no flotando encima del nodo:
                        así no tapa la etiqueta del paso anterior (QA 10 dic). */}
                    {slot.step.state === "current" && (
                      <span className="here-tag">{t("courseMap.here")}</span>
                    )}
                    <span className="nl-idx">
                      {String(slot.i + 1).padStart(2, "0")}
                      {slot.step.kind === "lesson" &&
                        ` · ${t("courseMap.route.lessonTag")}`}
                    </span>
                    {short(slot.step.title)}
                  </span>
                </div>
              ),
            )}
          </div>
        </div>
        </div>
        {/* FR-146: «Continuar mi ruta» queda abajo mientras haya un paso actual. */}
        {current && (
          <div className="lm-continue">
            <button type="button" className="lm-continue-btn" onClick={goToCurrent}>
              <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                <path d="M8 5.5v13l11-6.5z" fill="currentColor" />
              </svg>
              {t("courseMap.route.continue")}
            </button>
          </div>
        )}
      </div>

      {/* La hoja va en un portal sobre la barra inferior del celular (z-index 50). */}
      {createPortal(
        <div className="lue-map lm-sheet-layer">
          <AnimatePresence>
            {scene && (
              <motion.div
                className="lm-sheet-scrim"
                onClick={() => setScene(null)}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
              >
                <motion.section
                  className="lm-sheet lm-scene"
                  role="dialog"
                  aria-modal="true"
                  aria-label={t("courseMap.route.sceneAria", { n: scene.n })}
                  onClick={(e) => e.stopPropagation()}
                  initial={{ y: 40, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  exit={{ y: 40, opacity: 0 }}
                  transition={{ type: "spring", stiffness: 420, damping: 34 }}
                >
                  <UnitScene
                    n={scene.n}
                    title={scene.title}
                    image={UNIT_IMAGES[`${courseId}/${scene.unit}`]}
                    portal={UNIT_PORTALS[`${courseId}/${scene.unit}`]}
                    steps={steps.filter((s) => s.unit === scene.unit)}
                    onOpen={openStep}
                    onClose={() => setScene(null)}
                  />
                </motion.section>
              </motion.div>
            )}
            {locked && (() => {
              // FR-163: lo abre el paso anterior de su unidad; el botón lleva al paso actual.
              const i = steps.findIndex((s) => s.step_id === locked.step_id);
              const before = i > 0 && steps[i - 1].unit === locked.unit ? steps[i - 1] : null;
              return (
                <motion.div
                  className="lm-sheet-scrim"
                  onClick={() => setLocked(null)}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                >
                  <motion.section
                    className="lm-sheet lm-locked"
                    role="dialog"
                    aria-modal="true"
                    aria-label={t("courseMap.route.lockedAria")}
                    onClick={(e) => e.stopPropagation()}
                    initial={{ y: 40, opacity: 0 }}
                    animate={{ y: 0, opacity: 1 }}
                    exit={{ y: 40, opacity: 0 }}
                    transition={{ type: "spring", stiffness: 420, damping: 34 }}
                  >
                    <span className="lm-sheet-k">{locked.unit_title}</span>
                    <h2>{locked.title}</h2>
                    <p>
                      {before
                        ? t("courseMap.route.opensWhen", { step: before.title })
                        : t("courseMap.route.blockedHint")}
                    </p>
                    <div className="lm-sheet-actions">
                      {current && (
                        <button
                          className="lm-sheet-btn primary"
                          onClick={() => {
                            setLocked(null);
                            goToCurrent();
                          }}
                        >
                          {t("courseMap.route.goToStep", { step: current.title })}
                        </button>
                      )}
                      <button className="lm-sheet-btn ghost" onClick={() => setLocked(null)}>
                        {t("courseMap.route.close")}
                      </button>
                    </div>
                  </motion.section>
                </motion.div>
              );
            })()}
            {open && (
              <motion.div
                className={"lm-sheet-scrim" + (anchor ? " side" : "")}
                onClick={() => setOpen(null)}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
              >
                <motion.section
                  className={"lm-sheet" + (anchor ? " side" : "")}
                  style={anchor ? { left: anchor.left, top: anchor.top, width: SIDE_W } : undefined}
                  role="dialog"
                  aria-modal="true"
                  aria-label={t("courseMap.route.sheetAria")}
                  onClick={(e) => e.stopPropagation()}
                  initial={{ y: 40, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  exit={{ y: 40, opacity: 0 }}
                  transition={{ type: "spring", stiffness: 420, damping: 34 }}
                >
                  <span className="lm-sheet-k">{open.unit_title}</span>
                  <h2>{open.title}</h2>
                  <h3>{t("courseMap.route.goal")}</h3>
                  <p>{open.objective}</p>
                  {open.prerequisites.length > 0 && (
                    <>
                      <h3>{t("courseMap.route.before")}</h3>
                      <p>{open.prerequisites.join(" · ")}</p>
                    </>
                  )}
                  {!preview && (
                    <p className={`lm-sheet-stat ${open.state}`}>
                      {open.state === "completed"
                        ? t("courseMap.route.done")
                        : open.answers > 0
                          ? t("courseMap.route.answers", {
                              answers: open.answers,
                              correct: open.correct,
                            })
                          : t("courseMap.route.noAnswers")}
                      {open.state !== "completed" && (
                        <small>
                          {t("courseMap.route.doneRule", { n: DONE_ANSWERS })}
                        </small>
                      )}
                    </p>
                  )}
                  <div className="lm-sheet-actions">
                    {!preview && (
                      <button
                        className="lm-sheet-btn primary"
                        onClick={() => practise(open)}
                      >
                        <Bolt />
                        {t("courseMap.route.practice")}
                      </button>
                    )}
                    {open.ficha && (
                      <button
                        className="lm-sheet-btn"
                        onClick={() =>
                          navigate(
                            `/student/course/${courseId}/ficha/${encodeURIComponent(open.ficha!.id)}`,
                          )
                        }
                      >
                        <Book />
                        {t("courseMap.route.readCard")}
                      </button>
                    )}
                    <button
                      className="lm-sheet-btn ghost"
                      onClick={() => setOpen(null)}
                    >
                      {t("courseMap.route.close")}
                    </button>
                  </div>
                </motion.section>
              </motion.div>
            )}
          </AnimatePresence>
        </div>,
        document.body,
      )}
    </>
  );
}
