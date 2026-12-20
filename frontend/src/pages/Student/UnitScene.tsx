/**
 * pages/Student/UnitScene.tsx — La escena de una unidad de 10.° y 11.° (spec 008 FR-119)
 * ======================================================================================
 * El cartel de cada unidad de la ruta abre su escena: el lugar donde está KatIA en esa unidad,
 * con una tarjeta por paso, en el orden del mapa. Es el gesto de las pantallas de entrada de 8.°
 * (la ciudad, la fábrica, el puerto), donde cada parada tiene su dibujo y se va abriendo.
 *
 * Decisión de diseño (D1): un paso bloqueado muestra **el mismo dibujo** apagado (gris y oscuro)
 * con un candado, en lugar de esconderlo o de pedir un segundo dibujo. El estudiante ve desde el
 * principio todo lo que tiene la unidad, y el color es la recompensa de avanzar. El servidor decide
 * el estado (FR-117); aquí solo se pinta. Una tarjeta abierta abre lo mismo que su nodo del sendero.
 *
 * Arriba va la imagen de KatIA de la unidad, cuando la tiene (FR-121, unitImages.ts): el lugar y la
 * época de esa unidad, como en 8.° cada escena abre con su lugar. Debajo va su historia, cuando la
 * tiene (FR-123: bienvenida, escena y «Antes de entrar»), y al completarla su cierre (FR-124).
 */

import { useTranslation } from "react-i18next";
import type { RouteStep } from "../../api/student";
import { SCENE_IMAGES } from "./sceneImages";
import { UnitPortalClosing, UnitPortalStory } from "./UnitPortal";
import type { UnitPortal } from "./unitPortals";

const Lock = () => (
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth={2.2}
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
  >
    <rect x="5" y="11" width="14" height="10" rx="2" />
    <path d="M8 11V8a4 4 0 0 1 8 0v3" />
  </svg>
);

export function UnitScene({
  n,
  title,
  image,
  portal,
  steps,
  onOpen,
  onClose,
}: {
  n: number;
  title: string;
  /** La imagen de KatIA de la unidad (FR-121), o nada. */
  image?: string;
  /** La historia de la unidad (FR-123, FR-124), o nada. */
  portal?: UnitPortal;
  steps: RouteStep[];
  onOpen: (step: RouteStep) => void;
  onClose: () => void;
}) {
  const { t } = useTranslation();
  const done = steps.filter((s) => s.state === "completed").length;

  return (
    <>
      {image && (
        <span className="lm-scene-hero">
          <img src={image} alt="" aria-hidden="true" />
        </span>
      )}
      <span className="lm-sheet-k">{t("courseMap.route.unit", { n })}</span>
      <h2>{title}</h2>
      <p className="lm-scene-progress">
        {t("courseMap.route.progress", { done, total: steps.length })}
      </p>
      {portal && <UnitPortalStory portal={portal} />}
      <ol className="lm-scene-grid">
        {steps.map((step, i) => {
          const image = SCENE_IMAGES[step.step_id];
          const locked = step.state === "blocked";
          const before = i > 0 ? steps[i - 1].title : "";
          return (
            <li key={step.step_id}>
              <button
                className={`lm-scene-card ${step.state}${step.kind === "lesson" ? " lesson" : ""}`}
                onClick={() => !locked && onOpen(step)}
                disabled={locked}
                aria-label={`${step.title}: ${t(`courseMap.state.${step.state}`)}`}
              >
                <span className="lm-scene-art">
                  {image && <img src={image} alt="" aria-hidden="true" loading="lazy" />}
                  {locked && (
                    <span className="lm-scene-lock">
                      <Lock />
                    </span>
                  )}
                </span>
                <span className="lm-scene-cap">
                  <span className="lm-scene-k">
                    {step.kind === "lesson"
                      ? t("courseMap.route.lessonTag")
                      : t(`courseMap.state.${step.state}`)}
                  </span>
                  <span className="lm-scene-t">{step.title}</span>
                  {locked && before && (
                    <span className="lm-scene-hint">
                      {t("courseMap.route.opensAfter", { step: before })}
                    </span>
                  )}
                </span>
              </button>
            </li>
          );
        })}
      </ol>
      {portal && steps.length > 0 && done === steps.length && <UnitPortalClosing portal={portal} />}
      <div className="lm-sheet-actions">
        <button className="lm-sheet-btn ghost" onClick={onClose}>
          {t("courseMap.route.close")}
        </button>
      </div>
    </>
  );
}
