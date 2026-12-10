/**
 * pages/Student/Ficha.tsx — la ficha de un subtema, abierta desde el mapa (spec 008 FR-086)
 * ======================================================================================
 * Vive en el shell del estudiante, como el mapa y las lecciones. Desde aquí se vuelve al
 * mapa o se practica el tema de la ficha.
 */

import { useNavigate, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi } from "../../api/student";
import { FichaView } from "../../components/Ficha/FichaView";
import { Button } from "../../components/ui/Button";
import { usePracticeStore } from "../../stores/practiceStore";
import { useAuthStore } from "../../stores/authStore";
import "./Ficha.css";

export function Ficha() {
  const { courseId = "", fichaId = "" } = useParams();
  const navigate = useNavigate();
  const { t } = useTranslation();
  const startSession = usePracticeStore((s) => s.startSession);
  const isStudent = useAuthStore((s) => s.user?.role) === "student";
  const { data, isLoading, isError } = useQuery({
    queryKey: ["ficha", courseId, fichaId],
    queryFn: () => studentApi.ficha(courseId, fichaId),
    enabled: !!courseId && !!fichaId,
    staleTime: Infinity, // texto fijo: no cambia mientras la app está abierta
  });
  const toMap = () => navigate(`/student/course/${courseId}/map`);

  return (
    <div className="ficha-page">
      <button className="fp-back" onClick={toMap}>
        ← {t("ficha.backToMap")}
      </button>
      {isLoading && <p className="fp-state">{t("ficha.loading")}</p>}
      {(isError || (!isLoading && !data)) && (
        <div className="fp-state">
          <h2>{t("ficha.errorTitle")}</h2>
          <p>{t("ficha.errorBody")}</p>
        </div>
      )}
      {data && (
        <>
          <FichaView ficha={data} />
          {isStudent && (
            <div className="fp-actions">
              <Button
                onClick={() => {
                  startSession(courseId, undefined, data.topic, data.subtopic);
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
