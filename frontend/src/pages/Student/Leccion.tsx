/**
 * pages/Student/Leccion.tsx — una lección de entrada sin calificación (spec 008 FR-092)
 * ====================================================================================
 * Los apartados C11.R0 (repaso algebraico) y C11.L0 (lo infinitesimal) del mapa de 11.°:
 * texto con secciones libres, en orden, abierto desde el mapa del curso como una ficha. No mueve
 * el ELO. Al final, «Terminé la lección» (o «Practicar») la marca leída: su paso de la ruta del
 * mapa queda hecho (spec 008 FR-097). Reusa los bloques y estilos de la ficha (FichaView).
 * Spec 008 FR-169: si su paso de la ruta aún tiene candado (403, FR-118) lo dice y ofrece volver a
 * la ruta, en vez de culpar a la conexión.
 */

import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi } from "../../api/student";
import { ApiError } from "../../api/client";
import { Blocks, InlineText } from "../../components/Ficha/FichaView";
import { Button } from "../../components/ui/Button";
import { usePracticeStore } from "../../stores/practiceStore";
import { useAuthStore } from "../../stores/authStore";
import "./Ficha.css";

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
      {data && (
        <>
          <article className="lue-ficha" aria-labelledby={`leccion-${data.id}`}>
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
            {data.sections.map((section, i) => (
              <section key={i} className="fv-section">
                <h3><InlineText text={section.title} /></h3>
                <Blocks blocks={section.blocks} />
              </section>
            ))}
          </article>
          {isStudent && (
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
