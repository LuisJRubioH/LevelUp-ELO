/**
 * pages/Student/Leccion.tsx — una lección de entrada sin calificación (spec 008 FR-092)
 * ====================================================================================
 * Los apartados C11.R0 (repaso algebraico) y C11.L0 (lo infinitesimal) del mapa de 11.°:
 * texto con secciones libres, en orden, abierto desde el mapa del curso como una ficha. No mueve
 * el ELO. Al final, «Terminé la lección» (o «Practicar») la marca leída: su paso de la ruta del
 * mapa queda hecho (spec 008 FR-097). Reusa los bloques y estilos de la ficha (FichaView).
 * Spec 008 FR-169: si su paso de la ruta aún tiene candado (403, FR-118) lo dice y ofrece volver a
 * la ruta, en vez de culpar a la conexión.
 *
 * Delivery VF (boceto de la ruta de 11.°, «Pasarlo al código» y «Quedan así», 2026-12-29): la lección
 * empieza con tres preguntas, una a la vez, con las opciones en otro orden en cada intento (FR-178);
 * quien acierta las tres puede saltarse la lectura, y su paso queda hecho (FR-179); la lectura va
 * por partes, una parada a la vez, con su avance arriba (FR-180).
 */

import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi, type WarmupQuestion } from "../../api/student";
import { ApiError } from "../../api/client";
import { Blocks, InlineText } from "../../components/Ficha/FichaView";
import { Button } from "../../components/ui/Button";
import { usePracticeStore } from "../../stores/practiceStore";
import { useAuthStore } from "../../stores/authStore";
import "./Ficha.css";

// Spec 008 FR-179: quien acierta las tres preguntas puede saltarse la lectura (decisión de la
// docente del equipo, 2026-12-29). Poner false quita la opción y deja las preguntas.
const WARMUP_CAN_SKIP = true;

/** Las posiciones 0…n-1 en otro orden (Fisher–Yates). */
function shuffled(n: number): number[] {
  const order = Array.from({ length: n }, (_, i) => i);
  for (let i = n - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [order[i], order[j]] = [order[j], order[i]];
  }
  return order;
}

/**
 * FR-178: las preguntas para empezar, una a la vez. Al elegir se ve si acertó, la correcta y su
 * porqué; al final, cuántas acertó y qué sigue.
 */
function Warmup({
  questions,
  onSkip,
  onRead,
  marking,
}: {
  questions: WarmupQuestion[];
  onSkip: () => void;
  onRead: () => void;
  marking: boolean;
}) {
  const { t } = useTranslation();
  // El orden de las opciones cambia en cada intento, para que no se aprenda la letra.
  const orders = useMemo(() => questions.map((q) => shuffled(q.options.length)), [questions]);
  const [n, setN] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [right, setRight] = useState(0);
  const [done, setDone] = useState(false);
  const total = questions.length;
  const q = questions[n];

  if (done) {
    const all = right === total;
    return (
      <section className="lw" aria-label={t("leccion.warmupAria")}>
        <p className="lw-result" role="status">
          {all
            ? t("leccion.warmupAllRight", { total })
            : t("leccion.warmupSome", { n: right, total })}
        </p>
        <div className="fp-actions lw-actions">
          {all && WARMUP_CAN_SKIP ? (
            <>
              <Button variant="secondary" disabled={marking} onClick={onRead}>
                {t("leccion.warmupReadAnyway")}
              </Button>
              <Button disabled={marking} onClick={onSkip}>
                {t("leccion.warmupSkip")}
              </Button>
            </>
          ) : (
            <Button onClick={onRead}>{t("leccion.warmupRead")}</Button>
          )}
        </div>
      </section>
    );
  }

  const answered = picked !== null;
  return (
    <section className="lw" aria-label={t("leccion.warmupAria")}>
      <p className="lw-count">{t("leccion.warmupCount", { n: n + 1, total })}</p>
      <div className="lw-bar" aria-hidden="true">
        {questions.map((_, i) => (
          <span key={i} className={i < n || (i === n && answered) ? "on" : ""} />
        ))}
      </div>
      <p className="lw-stem">
        <InlineText text={q.stem} />
      </p>
      <div className="lw-options">
        {orders[n].map((i) => {
          const state = !answered
            ? ""
            : i === q.answer
              ? " right"
              : i === picked
                ? " wrong"
                : "";
          return (
            <button
              key={i}
              type="button"
              className={"lw-option" + state}
              aria-pressed={picked === i}
              disabled={answered}
              onClick={() => {
                setPicked(i);
                if (i === q.answer) setRight((r) => r + 1);
              }}
            >
              <InlineText text={q.options[i]} />
            </button>
          );
        })}
      </div>
      {answered && (
        <p className={"lw-why" + (picked === q.answer ? " right" : " wrong")} role="status">
          <b>
            {picked === q.answer ? (
              t("leccion.warmupRight")
            ) : (
              <>
                {t("leccion.warmupWrong")}{" "}
                <InlineText text={q.options[q.answer]} />.
              </>
            )}
          </b>{" "}
          <InlineText text={q.why} />
        </p>
      )}
      <div className="fp-actions lw-actions">
        {!answered && (
          <Button variant="ghost" onClick={onRead}>
            {t("leccion.warmupJump")}
          </Button>
        )}
        {answered && (
          <Button
            onClick={() => {
              if (n + 1 < total) {
                setN(n + 1);
                setPicked(null);
              } else setDone(true);
            }}
          >
            {n + 1 < total ? t("leccion.warmupNext") : t("leccion.warmupSee")}
          </Button>
        )}
      </div>
    </section>
  );
}

export function Leccion() {
  const { courseId = "", lessonId = "" } = useParams();
  const navigate = useNavigate();
  const { t } = useTranslation();
  const startSession = usePracticeStore((s) => s.startSession);
  const isStudent = useAuthStore((s) => s.user?.role) === "student";
  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["leccion", courseId, lessonId],
    queryFn: () => studentApi.leccion(courseId, lessonId),
    enabled: !!courseId && !!lessonId,
    // FR-169: un candado no se arregla reintentando.
    retry: (count, err) => !(err instanceof ApiError && err.status === 403) && count < 2,
    staleTime: Infinity, // texto fijo: no cambia mientras la app está abierta
  });
  const toMap = () => navigate(`/student/course/${courseId}/map`);
  const queryClient = useQueryClient();
  // Spec 008 FR-097: marcar la lección leída; el mapa se vuelve a pedir para ver el paso hecho.
  // Spec 008 FR-144: while it is sent the buttons wait; if it fails the student is told and stays,
  // so the step is never left pending without a word.
  const [marking, setMarking] = useState(false);
  const [markFailed, setMarkFailed] = useState(false);
  const markRead = async (): Promise<boolean> => {
    setMarking(true);
    setMarkFailed(false);
    try {
      await studentApi.leccionLeida(courseId, lessonId);
    } catch {
      setMarking(false);
      setMarkFailed(true);
      return false;
    }
    await queryClient.invalidateQueries({ queryKey: ["course-map", courseId] });
    setMarking(false);
    return true;
  };

  // FR-178: las preguntas van primero, solo para un estudiante y si la lección las trae.
  const warmup = isStudent ? (data?.warmup ?? []) : [];
  const [reading, setReading] = useState(false);
  const inWarmup = warmup.length > 0 && !reading;
  // FR-180: la lectura va por partes, una sección a la vez; la cabecera va con la primera.
  const [part, setPart] = useState(0);
  const parts = data?.sections.length ?? 0;
  const lastPart = parts === 0 || part >= parts - 1;
  useEffect(() => {
    window.scrollTo?.({ top: 0 });
  }, [part, reading]);

  return (
    <div className="ficha-page">
      <button className="fp-back" onClick={toMap}>
        ← {t("ficha.backToMap")}
      </button>
      {isLoading && <p className="fp-state">{t("leccion.loading")}</p>}
      {isError && error instanceof ApiError && error.status === 403 ? (
        <div className="fp-state">
          <h2>{t("leccion.lockedTitle")}</h2>
          <p>{t("leccion.lockedBody")}</p>
          <Button onClick={toMap}>{t("courseMap.route.backToRouteButton")}</Button>
        </div>
      ) : (
        (isError || (!isLoading && !data)) && (
          <div className="fp-state">
            <h2>{t("leccion.errorTitle")}</h2>
            <p>{t("ficha.errorBody")}</p>
          </div>
        )
      )}
      {data && inWarmup && (
        <div className="lue-ficha">
          <header className="fv-head">
            <span className="fv-kicker">
              {t("leccion.kicker")} · {data.topic}
            </span>
            <h2 id={`leccion-${data.id}`}>{data.title}</h2>
            <p className="fv-purpose">
              {t(WARMUP_CAN_SKIP ? "leccion.warmupLead" : "leccion.warmupLeadNoSkip")}
            </p>
          </header>
          {markFailed && (
            <p className="fp-state" role="alert">
              {t("leccion.markFailed")}
            </p>
          )}
          <Warmup
            questions={warmup}
            marking={marking}
            onRead={() => setReading(true)}
            onSkip={async () => {
              // FR-179: saltarse la lectura deja el paso hecho, como «Terminé la lección».
              if (await markRead()) toMap();
            }}
          />
        </div>
      )}
      {data && !inWarmup && (
        <>
          <article className="lue-ficha" aria-labelledby={`leccion-${data.id}`}>
            {parts > 1 && (
              <div className="lp-progress">
                <span className="lp-count">{t("leccion.part", { n: part + 1, total: parts })}</span>
                <div className="lw-bar" aria-hidden="true">
                  {data.sections.map((_, i) => (
                    <span key={i} className={i <= part ? "on" : ""} />
                  ))}
                </div>
              </div>
            )}
            {part === 0 && (
              <header className="fv-head">
                <span className="fv-kicker">
                  {t("leccion.kicker")} · {data.topic}
                </span>
                <h2 id={`leccion-${data.id}`}>{data.title}</h2>
                <p className="fv-purpose"><InlineText text={data.purpose} /></p>
                <p className="fv-before">
                  <b>{t("ficha.before")}.</b> <InlineText text={data.prerequisites} />
                </p>
                <div className="fv-intro"><Blocks blocks={data.intro} /></div>
              </header>
            )}
            {part > 0 && (
              <h2 className="lp-title" id={`leccion-${data.id}`}>
                {data.title}
              </h2>
            )}
            {data.sections[part] && (
              <section className="fv-section">
                <h3><InlineText text={data.sections[part].title} /></h3>
                <Blocks blocks={data.sections[part].blocks} />
              </section>
            )}
          </article>
          {!lastPart && (
            <div className="fp-actions">
              {part > 0 && (
                <Button variant="secondary" onClick={() => setPart(part - 1)}>
                  {t("leccion.partPrev")}
                </Button>
              )}
              <Button onClick={() => setPart(part + 1)}>{t("leccion.partNext")}</Button>
            </div>
          )}
          {lastPart && parts > 1 && (
            <div className="fp-actions lp-back">
              <Button variant="ghost" onClick={() => setPart(part - 1)}>
                {t("leccion.partPrev")}
              </Button>
            </div>
          )}
          {lastPart && isStudent && (
            <div className="fp-actions">
              {markFailed && (
                <p className="fp-state" role="alert" style={{ width: "100%" }}>
                  {t("leccion.markFailed")}
                </p>
              )}
              <Button
                disabled={marking}
                onClick={async () => {
                  if (await markRead()) toMap();
                }}
              >
                {t("leccion.finished")}
              </Button>
              <Button
                variant="secondary"
                disabled={marking}
                onClick={async () => {
                  if (!(await markRead())) return;
                  startSession(courseId, undefined, data.topic);
                  navigate("/student");
                }}
              >
                {t("ficha.practiceTopic", { topic: data.topic })}
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
