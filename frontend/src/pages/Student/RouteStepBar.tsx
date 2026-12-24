/**
 * pages/Student/RouteStepBar.tsx — el paso de la ruta dentro de la práctica (spec 008 UC, FR-135)
 * ==============================================================================================
 * Cuando la práctica viene de un paso de la ruta de 10.° y 11.° (un subtema), la sala dice qué paso
 * es, cuánto lleva (respuestas y correctas, como la hoja del paso) y cómo se completa; ofrece
 * «Volver a la ruta» sin salir de la materia; y cuando el paso se completa en esta práctica avisa
 * «¡Paso completado!» con el siguiente paso abierto de la ruta. El estado lo decide el servidor: la
 * barra lee la misma ruta que el mapa (queryKey ["course-map", courseId]), que la práctica vuelve a
 * pedir tras cada respuesta.
 */

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { nextOpenStep, useRouteStep } from "./routeStep";
import { usePracticeStore } from "../../stores/practiceStore";
import { Button } from "../../components/ui/Button";

export function RouteStepBar({ courseId }: { courseId: string }) {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const topic = usePracticeStore((s) => s.topic);
  const subtopic = usePracticeStore((s) => s.subtopic);
  const startSession = usePracticeStore((s) => s.startSession);
  const { route, step } = useRouteStep(courseId, topic, subtopic);

  // Si el paso ya estaba completo al empezar esta práctica, no se anuncia otra vez.
  // Se ajusta durante el render (como Practice), no en un efecto.
  const [doneAtStart, setDoneAtStart] = useState<Record<string, boolean>>({});
  if (step && !(step.step_id in doneAtStart)) {
    setDoneAtStart({ ...doneAtStart, [step.step_id]: step.state === "completed" });
  }
  if (!step) return null;

  const justCompleted =
    step.step_id in doneAtStart && step.state === "completed" && !doneAtStart[step.step_id];
  const next = justCompleted ? nextOpenStep(route, step) : null;
  const toRoute = () => navigate(`/student/course/${courseId}/map`);
  const goNext = () => {
    if (!next) return toRoute();
    if (next.kind === "lesson" && next.lesson) {
      navigate(`/student/course/${courseId}/leccion/${encodeURIComponent(next.lesson.id)}`);
      return;
    }
    startSession(courseId, undefined, next.topic, next.subtopic);
  };

  return (
    <section className="sp-card space-y-2" data-testid="route-step-bar" aria-live="polite">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="sp-mute text-[11px] uppercase tracking-wider">
            {t("courseMap.route.stepBarEyebrow", { unit: step.unit_title })}
          </p>
          <h2 style={{ margin: 0, fontSize: 16, fontWeight: 600, color: "var(--text)" }}>{step.title}</h2>
        </div>
        <button type="button" className="text-xs text-violet-400 hover:text-violet-300 shrink-0" onClick={toRoute}>
          {t("courseMap.route.backToRoute")}
        </button>
      </div>
      {step.state === "completed" ? (
        <p className="text-sm" style={{ color: "var(--color-correct, #4ade80)" }}>
          {justCompleted ? t("courseMap.route.stepDoneTitle") : t("courseMap.route.done")}
        </p>
      ) : (
        <p className="text-sm sp-dim">
          {t("courseMap.route.answers", { answers: step.answers, correct: step.correct })}{" "}
          {t("courseMap.route.doneRuleShort")}
        </p>
      )}
      {justCompleted && (
        <div className="grid gap-2 sm:grid-cols-2" data-testid="route-step-done">
          <Button size="sm" className="whitespace-normal text-center" onClick={goNext}>
            {next ? t("courseMap.route.goNext", { step: next.title }) : t("courseMap.route.backToRouteButton")}
          </Button>
          <Button
            size="sm"
            variant="secondary"
            className="whitespace-normal text-center"
            onClick={() => {
              setDoneAtStart({ ...doneAtStart, [step.step_id]: true });
              startSession(courseId, undefined, step.topic, step.subtopic);
            }}
          >
            {t("courseMap.route.keepPracticing")}
          </Button>
        </div>
      )}
    </section>
  );
}
