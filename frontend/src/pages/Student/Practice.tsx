/**
 * pages/Student/Practice.tsx
 * ===========================
 * Sala de práctica adaptativa: pregunta + opciones + feedback KatIA.
 * Flujo: seleccionar opción → botón "Enviar respuesta" → feedback + KatIA.
 *
 * Crítica de diseño (diciembre de 2026, boceto aprobado por la docente: «Pasarlo al código»):
 * tras responder, la opción correcta se ve antes de la siguiente pregunta (spec 001 FR-014, entrega
 * UZ); tras fallar, la tarjeta dice «Era la A» sin teñirse de rojo, el botón principal es «Siguiente
 * pregunta» y debajo va «¿Por qué? Pregúntale a KatIA». El ELO del tema se sigue viendo como antes.
 */

import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi } from "../../api/student";
import { AnswerOptions } from "../../components/Question/AnswerOptions";
import { QuestionCard } from "../../components/Question/QuestionCard";
import { KatIAAvatar } from "../../components/KatIA/KatIAAvatar";
import { SocraticChat } from "../../components/KatIA/SocraticChat";
import { RankBadge } from "../../components/ELO/RankBadge";
import { Button } from "../../components/ui/Button";
import { StreakToast } from "../../components/ui/StreakToast";
import { useStudentSession } from "../../hooks/useStudentSession";
import { usePracticeStore } from "../../stores/practiceStore";
import { useSettingsStore } from "../../stores/settingsStore";
import { ProcedureSection } from "../../components/Procedure/ProcedureSection";
import { FichaReview } from "../../components/Ficha/FichaReview";
import { formatDecimal } from "../../lib/formatDecimal";
import { RouteStepBar } from "./RouteStepBar";
import { Icon } from "../../components/ui/Icon";
import { useRouteStep } from "./routeStep";
import "./StudentContent.css";

/** Estima delta ELO antes de enviar (K=24, fórmula ELO clásica). */
const STREAK_MILESTONES = [5, 10, 20];

export function Practice() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { courseId, resetSession, setPhase } = usePracticeStore();
  const { currentItem, lastAnswer, phase, isLoading, sessionQuestionsCount, loadNextQuestion, submitAnswer } =
    useStudentSession();
  const { apiKey } = useSettingsStore();
  // Spec 008 FR-135: la práctica de un paso de la ruta (10.° y 11.°) sabe de qué paso viene.
  const queryClient = useQueryClient();
  const topic = usePracticeStore((s) => s.topic);
  const subtopic = usePracticeStore((s) => s.subtopic);
  const { step: routeStep } = useRouteStep(courseId, topic, subtopic);
  const toRoute = () => navigate(`/student/course/${courseId}/map`);

  // Opción seleccionada por el estudiante (antes de enviar)
  const [selectedOption, setSelectedOption] = useState<string | null>(null);
  // Si la respuesta ya fue enviada (esperando o recibida)
  const [submitted, setSubmitted] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  // Header: the API's display value and label (null while the diagnostic is pending).
  const [displayRating, setDisplayRating] = useState<number | null>(null);
  const [rankLabel, setRankLabel] = useState<string | null>(null);
  const preview = usePracticeStore((s) => s.preview);
  const [deltaElo, setDeltaElo] = useState<number | undefined>(undefined);
  const [showChat, setShowChat] = useState(false);
  const [fichaOpen, setFichaOpen] = useState(false);
  // Racha de respuestas correctas consecutivas
  const [consecutiveCorrect, setConsecutiveCorrect] = useState(0);
  const [streakToast, setStreakToast] = useState<number | null>(null);

  // Cargar ELO global al montar (para el header RankBadge)
  useEffect(() => {
    studentApi.stats()
      .then((s) => {
        setDisplayRating(s.display_rating ?? null);
        setRankLabel(s.rank_label ?? null);
      })
      .catch(() => {/* silencioso */});
  }, []);

  // Sin materia activa: la sala de práctica ya no tiene selector propio —
  // el flujo es siempre Materias → escoger curso → practicar.
  useEffect(() => {
    if (!courseId) {
      navigate("/student/courses", { replace: true });
    }
  }, [courseId, navigate]);

  // Cargar primera pregunta cuando el curso está seleccionado
  useEffect(() => {
    if (courseId && phase === "loading") {
      loadNextQuestion();
    }
  }, [courseId, phase, loadNextQuestion]);

  // Resetear estado local al cargar nueva pregunta. Se ajusta durante el render (no en un
  // efecto) para que la pregunta nueva nunca se pinte con la opción o el chat de la anterior.
  const [resetForItemId, setResetForItemId] = useState<string | null>(null);
  if (phase === "question" && currentItem && currentItem.id !== resetForItemId) {
    setResetForItemId(currentItem.id);
    setSelectedOption(null);
    setSubmitted(false);
    setSubmitting(false);
    setShowChat(false);
  }

  const handleSelectOption = (option: string) => {
    // Solo permite cambiar opción si no se ha enviado aún
    if (submitted) return;
    setSelectedOption(option);
  };

  const handleSubmit = async () => {
    if (!selectedOption || submitted) return;
    setSubmitted(true);
    setSubmitting(true);
    await submitAnswer(selectedOption);
    setSubmitting(false);
  };

  const handleNext = () => {
    setSelectedOption(null);
    setSubmitted(false);
    setSubmitting(false);
    setDeltaElo(undefined);
    setShowChat(false);
    setFichaOpen(false);
    loadNextQuestion();
  };

  // Mostrar delta ELO al recibir respuesta + actualizar racha
  // OJO: lastAnswer.eloAfter es el ELO del TÓPICO, no el ELO GLOBAL.
  // El header (RankBadge) muestra ELO global, así que lo refrescamos desde
  // /stats en lugar de pisarlo con el del tópico (causaba la inconsistencia
  // entre sidebar 1022 vs feedback 1009).
  const [handledAnswer, setHandledAnswer] = useState<typeof lastAnswer>(null);
  if (lastAnswer && lastAnswer !== handledAnswer) {
    setHandledAnswer(lastAnswer);
    setDeltaElo(lastAnswer.deltaElo);
    setSubmitting(false);
    const next = lastAnswer.isCorrect ? consecutiveCorrect + 1 : 0;
    setConsecutiveCorrect(next);
    if (lastAnswer.isCorrect && STREAK_MILESTONES.includes(next)) {
      setStreakToast(next);
    }
  }
  useEffect(() => {
    if (!lastAnswer || !courseId || !subtopic) return;
    queryClient.invalidateQueries({ queryKey: ["course-map", courseId] });
  }, [lastAnswer, courseId, subtopic, queryClient]);
  useEffect(() => {
    if (!lastAnswer) return;
    studentApi.stats()
      .then((s) => {
        setDisplayRating(s.display_rating ?? null);
        setRankLabel(s.rank_label ?? null);
      })
      .catch(() => {/* silencioso — siguiente respuesta volverá a intentar */});
  }, [lastAnswer]);

  const dismissStreakToast = useCallback(() => setStreakToast(null), []);

  // ── Sin curso seleccionado: redirigiendo a Materias (ver useEffect arriba) ─
  if (!courseId) {
    return (
      <div className="sp-page">
        <div className="sp-mute text-center animate-pulse py-8">{t("practice.loadingCourses")}</div>
      </div>
    );
  }

  // ── Sesión vacía ──────────────────────────────────────────────────────────
  if (phase === "empty") {
    return (
      <div className="max-w-xl mx-auto py-8 px-4 text-center">
        <KatIAAvatar state="correct" message={t("practice.noMoreQuestions")} size="lg" />
        {routeStep ? (
          <Button className="mt-6" variant="secondary" onClick={toRoute}>
            {t("courseMap.route.backToRouteButton")}
          </Button>
        ) : (
          <Button className="mt-6" variant="secondary" onClick={() => resetSession()}>
            {t("practice.changeCourseSelector")}
          </Button>
        )}
      </div>
    );
  }

  // ── Error de red / servidor ───────────────────────────────────────────────
  if (phase === "error") {
    return (
      <div className="max-w-xl mx-auto py-8 px-4 text-center space-y-4">
        <KatIAAvatar state="error" message={t("practice.errorLoading")} size="lg" />
        <Button onClick={() => setPhase("loading")} variant="secondary">
          {t("practice.retry")}
        </Button>
        <button
          onClick={() => (routeStep ? toRoute() : resetSession())}
          className="block mx-auto text-xs text-slate-500 hover:text-slate-400"
        >
          {routeStep ? t("courseMap.route.backToRoute") : t("practice.changeCourse")}
        </button>
      </div>
    );
  }

  // ── Cargando ──────────────────────────────────────────────────────────────
  if (isLoading || !currentItem) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-pulse text-slate-400">{t("practice.loadingQuestion")}</div>
      </div>
    );
  }

  // ── Pregunta activa ───────────────────────────────────────────────────────
  // Estado de la respuesta: null = sin respuesta, lastAnswer = recibida, submitted+!lastAnswer = enviando
  const answerReceived = submitted && !!lastAnswer;
  const answerFailed = submitted && !submitting && !lastAnswer;

  // Previsión del motor (spec 001, FR-030): la API la calcula con la misma fórmula del update.
  const eloPreview = currentItem && selectedOption && !submitted && preview
    ? { onCorrect: preview.on_correct, onWrong: preview.on_wrong }
    : null;

  return (
    <div className="max-w-2xl mx-auto py-6 px-4 space-y-4">
      {/* Toast de racha */}
      {streakToast && (
        <StreakToast streak={streakToast} onDismiss={dismissStreakToast} />
      )}

      {/* Header: ELO global + rango */}
      <div className="flex items-center justify-between">
        {/* Spec 008 FR-135: desde un paso de la ruta, la barra del paso lleva «Volver a la ruta»;
            «Cambiar materia» (que cierra la sesión) queda para la práctica libre. */}
        {routeStep ? (
          <span />
        ) : (
          <button
            onClick={() => resetSession()}
            className="text-xs text-slate-500 hover:text-slate-400"
          >
            {t("practice.changeCourse")}
          </button>
        )}
        <RankBadge displayRating={displayRating} rankLabel={rankLabel} deltaElo={deltaElo} />
      </div>

      {routeStep && courseId && <RouteStepBar courseId={courseId} />}

      {/* Tarjeta de pregunta */}
      <QuestionCard
        content={currentItem.content}
        imageUrl={currentItem.image_url}
        // QA #17: al responder, recordAnswer ya sumó la pregunta al contador;
        // en «feedback» la pregunta en pantalla es la última contada.
        questionNumber={phase === "feedback" ? sessionQuestionsCount : sessionQuestionsCount + 1}
      />

      {/* Opciones */}
      <AnswerOptions
        options={currentItem.options}
        selectedOption={selectedOption}
        isCorrect={answerReceived ? (lastAnswer?.isCorrect ?? null) : null}
        correctOption={answerReceived ? (lastAnswer?.correctOption ?? null) : null}
        onSelect={handleSelectOption}
        disabled={submitted}
      />

      {/* KatIA pre-answer: pedir ayuda antes de responder */}
      {!submitted && (
        <div className="flex justify-end">
          <button
            onClick={() => setShowChat((v) => !v)}
            className="text-xs text-violet-400 hover:text-violet-300 transition-colors"
          >
            {showChat ? t("practice.hideChat") : t("practice.katiaHelp")}
          </button>
        </div>
      )}

      {!submitted && showChat && (
        <SocraticChat
          itemId={currentItem.id}
          itemContent={currentItem.content}
          courseId={courseId ?? ""}
          apiKey={apiKey}
          selectedOption={selectedOption}
        />
      )}

      {/* Preview ELO + botón enviar */}
      {selectedOption && !submitted && (
        <div className="space-y-2">
          {eloPreview && (
            <div className="flex justify-center gap-4 text-xs">
              <span className="text-green-400">
                {t("practice.ifCorrect")} <strong>+{eloPreview.onCorrect}</strong>
              </span>
              <span className="text-slate-500">|</span>
              <span className="text-red-400">
                {t("practice.ifWrong")} <strong>{eloPreview.onWrong}</strong>
              </span>
            </div>
          )}
          <Button onClick={handleSubmit} size="lg" className="w-full">
            {t("practice.sendAnswer")}
          </Button>
        </div>
      )}

      {/* Enviando (spinner) */}
      {submitting && (
        <div className="text-center text-slate-400 text-sm animate-pulse py-2">
          {t("practice.sending")}
        </div>
      )}

      {/* Error al enviar — permite continuar */}
      {answerFailed && (
        <div className="rounded-xl p-4 border border-yellow-600 bg-yellow-900/20 space-y-2">
          <p className="text-sm text-yellow-300">{t("practice.connectionError")}</p>
          <Button onClick={handleNext} size="sm" variant="secondary">
            {t("practice.nextQuestion")}
          </Button>
        </div>
      )}

      {/* Feedback post-respuesta: una sola tarjeta con el resultado y el ELO del tema; debajo, el
          botón principal a todo el ancho y luego las ayudas (ficha y KatIA). Tras fallar con la
          opción correcta a la vista, la tarjeta dice cuál era, en un tono neutro (no todo rojo). */}
      {answerReceived && lastAnswer && (() => {
        const letterOf = (option: string | null) => {
          const i = option ? currentItem.options.indexOf(option) : -1;
          return i >= 0 ? (["A", "B", "C", "D"][i] ?? String(i + 1)) : null;
        };
        const correctLetter = letterOf(lastAnswer.correctOption);
        const chosenLetter = letterOf(lastAnswer.selectedOption);
        const revealed = !lastAnswer.isCorrect && !!correctLetter;
        const offerFicha = !lastAnswer.isCorrect && !!currentItem.ficha && !!courseId;
        return (
          <div className="fade-in space-y-3" data-testid="answer-feedback">
            <div
              className={`flex items-start gap-3 rounded-xl p-4 border ${
                lastAnswer.isCorrect
                  ? "border-green-600 bg-green-900/30"
                  : revealed
                    ? "sp-card"
                    : "border-red-600 bg-red-900/30"
              }`}
            >
              {!revealed && (
                <img
                  src={lastAnswer.isCorrect ? "/katia/correcto_compressed.webp" : "/katia/errores_compressed.webp"}
                  alt="KatIA"
                  className="h-14 w-14 flex-none rounded-full border border-slate-600 object-cover"
                  style={{ objectPosition: "54% 22%" }}
                />
              )}
              <div className="min-w-0 space-y-1">
                {revealed ? (
                  <>
                    <p style={{ margin: 0, fontSize: 16, fontWeight: 600, color: "var(--text)" }}>
                      {t("practice.feedbackWasOption", { letter: correctLetter })}
                    </p>
                    {chosenLetter && (
                      <p className="text-sm sp-dim" style={{ margin: 0 }}>
                        {t("practice.feedbackYourOption", { letter: chosenLetter })}
                      </p>
                    )}
                  </>
                ) : (
                  <>
                    <p className="text-sm font-semibold">
                      {lastAnswer.isCorrect ? t("practice.feedbackCorrect") : t("practice.feedbackWrong")}
                    </p>
                    <p className="text-sm text-slate-300">
                      <span className="font-medium text-violet-400">KatIA: </span>
                      {lastAnswer.isCorrect ? t("practice.katiaCorrect") : t("practice.katiaWrong")}
                    </p>
                  </>
                )}
                {lastAnswer.eloValid === false && (
                  <p className="text-xs text-amber-300" data-testid="elo-not-counted">
                    {t("practice.eloNotCounted")}
                  </p>
                )}
                <p className="text-xs text-slate-400">
                  {t("practice.topicEloLabel")} ({currentItem.topic}):{" "}
                  {Math.round(lastAnswer.eloBefore)} →{" "}
                  <span
                    className={
                      lastAnswer.deltaElo === 0
                        ? "text-slate-300"
                        : lastAnswer.deltaElo > 0
                          ? "text-green-400"
                          : "text-red-400"
                    }
                  >
                    {Math.round(lastAnswer.eloAfter)}
                  </span>{" "}
                  ({lastAnswer.deltaElo >= 0 ? "+" : ""}
                  {formatDecimal(lastAnswer.deltaElo)})
                </p>
              </div>
            </div>

            <Button onClick={handleNext} size="lg" className="w-full">
              {t("practice.nextQuestion")}
            </Button>

            {/* Spec 008 FR-088: tras fallar, «Repasa la ficha» junto a la ayuda de KatIA. En el
                celular van una debajo de la otra, a todo el ancho. */}
            <div className={`grid gap-2 ${offerFicha ? "sm:grid-cols-2" : ""}`}>
              {offerFicha && (
                <Button
                  variant="secondary"
                  size="sm"
                  className="whitespace-normal text-center"
                  onClick={() => setFichaOpen((v) => !v)}
                  aria-expanded={fichaOpen}
                >
                  {fichaOpen ? t("ficha.hide") : t("ficha.review", { title: currentItem.ficha!.title })}
                </Button>
              )}
              <Button
                variant="secondary"
                size="sm"
                className="whitespace-normal text-center"
                onClick={() => setShowChat((v) => !v)}
                aria-expanded={showChat}
              >
                <Icon name="katia" size={18} />
                {showChat
                  ? t("practice.hideChat")
                  : lastAnswer.isCorrect
                    ? t("practice.katiaHelp")
                    : t("practice.katiaWhy")}
              </Button>
            </div>

            {fichaOpen && !lastAnswer.isCorrect && currentItem.ficha && courseId && (
              <FichaReview key={currentItem.id} courseId={courseId} ficha={currentItem.ficha} />
            )}

            {showChat && (
              <SocraticChat
                itemId={currentItem.id}
                itemContent={currentItem.content}
                courseId={courseId ?? ""}
                apiKey={apiKey}
                selectedOption={selectedOption}
              />
            )}
          </div>
        );
      })()}

      {/* Procedimiento manuscrito — vinculado a la pregunta actual (como V1) */}
      <ProcedureSection
        itemId={currentItem.id}
        itemContent={currentItem.content}
      />
    </div>
  );
}
