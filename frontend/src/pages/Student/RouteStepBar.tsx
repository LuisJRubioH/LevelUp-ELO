/**
 * pages/Student/RouteStepBar.tsx — el paso de la ruta dentro de la práctica (spec 008 UC, FR-135)
 * ==============================================================================================
 * Cuando la práctica viene de un paso de la ruta de 10.° y 11.° (un subtema), la sala dice qué paso
 * es, cuánto lleva (respuestas y correctas, como la hoja del paso) y cómo se completa; ofrece
 * «Volver a la ruta» sin salir de la materia; y cuando el paso se completa en esta práctica avisa
 * «¡Paso completado!» con el siguiente paso abierto de la ruta. El estado lo decide el servidor: la
 * barra lee la misma ruta que el mapa (queryKey ["course-map", courseId]), que la práctica vuelve a
 * pedir tras cada respuesta.
 *
 * Spec 008 FR-159 (entrega VA, boceto aprobado por la docente): la barra es una sola fila compacta —
 * el botón de volver a la ruta, el nombre del paso y cinco puntos con las últimas respuestas de esta
 * práctica («1 de 4 aciertos»). La unidad, las respuestas y correctas del paso y la regla para
 * completarlo siguen en la barra para lectores de pantalla.
 */

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { nextOpenStep, useRouteStep } from "./routeStep";
import { usePracticeStore } from "../../stores/practiceStore";
import { Button } from "../../components/ui/Button";
import { Icon } from "../../components/ui/Icon";

export function RouteStepBar({ courseId }: { courseId: string }) {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const topic = usePracticeStore((s) => s.topic);
  const subtopic = usePracticeStore((s) => s.subtopic);
  const startSession = usePracticeStore((s) => s.startSession);
  const { route, step } = useRouteStep(courseId, topic, subtopic);
  const sessionResults = usePracticeStore((s) => s.sessionResults);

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

  // Las últimas cinco respuestas de esta práctica, como en la regla «4 aciertos en 5 seguidas».
  const recent = sessionResults.slice(-5);
  const recentCorrect = recent.filter(Boolean).length;
  const dots = Array.from({ length: 5 }, (_, i) => recent[i]);

  return (
    <section className="sp-card space-y-2" data-testid="route-step-bar" aria-live="polite" style={{ padding: "8px 12px 8px 8px" }}>
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={toRoute}
          aria-label={t("courseMap.route.backToRouteButton")}
          className="flex h-11 w-11 flex-none items-center justify-center rounded-xl"
          style={{ background: "var(--surface-2)", color: "var(--text)" }}
        >
          <Icon name="back" size={20} />
        </button>
        <div className="min-w-0 flex-1">
          <span className="sr-only">{t("courseMap.route.stepBarEyebrow", { unit: step.unit_title })}. </span>
          <h2 style={{ margin: 0, fontSize: 16, fontWeight: 600, color: "var(--text)" }}>{step.title}</h2>
          {step.state === "completed" ? (
            <p className="text-sm" style={{ margin: 0, color: "var(--color-correct, #4ade80)" }}>
              {justCompleted ? t("courseMap.route.stepDoneTitle") : t("courseMap.route.done")}
            </p>
          ) : (
            <div className="mt-1 flex items-center gap-1.5" data-testid="route-step-dots">
              {dots.map((r, i) => (
                <span
                  key={i}
                  aria-hidden="true"
                  data-result={r === undefined ? "none" : r ? "right" : "wrong"}
                  className="inline-block h-2.5 w-2.5 rounded-full"
                  style={
                    r === undefined
                      ? { border: "1.5px solid var(--mute)" }
                      : { background: r ? "var(--color-correct, #34d399)" : "var(--color-wrong, #f87171)" }
                  }
                />
              ))}
              <span className="sp-mute ml-1 text-xs" aria-hidden="true">
                {t("courseMap.route.stepDots", { correct: recentCorrect })}
              </span>
              <span className="sr-only">
                {t("courseMap.route.stepDotsAria", { answers: recent.length, correct: recentCorrect })}{" "}
                {t("courseMap.route.answers", { answers: step.answers, correct: step.correct })}{" "}
                {t("courseMap.route.doneRuleShort")}
              </span>
            </div>
          )}
        </div>
      </div>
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
