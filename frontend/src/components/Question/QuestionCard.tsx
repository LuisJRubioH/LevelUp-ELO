/**
 * components/Question/QuestionCard.tsx
 * =====================================
 * Tarjeta que muestra el enunciado de la pregunta con renderizado LaTeX
 * y una imagen opcional.
 *
 * Crítica de diseño (diciembre de 2026, boceto aprobado por la docente): la tarjeta lleva solo el
 * enunciado y su figura. El cronómetro, las estrellas de dificultad, el chip del tema y las etiquetas
 * de taxonomía se quitaron: distraían de la pregunta y el tiempo ya se mide sin mostrarlo.
 */

import { useTranslation } from "react-i18next";
import { QuestionImage } from "./QuestionImage";
import { MathText } from "../Math/MathContent";
import "../../pages/Student/StudentContent.css";

interface QuestionCardProps {
  content: string;
  imageUrl?: string;
  /** Número de la pregunta en la sesión, solo para lectores de pantalla. */
  questionNumber: number;
}

export function QuestionCard({ content, imageUrl, questionNumber }: QuestionCardProps) {
  const { t } = useTranslation();
  return (
    <section className="sp-card fade-in" aria-label={`${t("practice.question")} ${questionNumber}`}>
      <p className="text-base leading-relaxed text-slate-100" style={{ margin: 0 }}>
        <MathText text={content} />
      </p>

      <QuestionImage
        imageUrl={imageUrl}
        alt="Figura del problema"
        className="max-w-full rounded-lg border border-slate-600 mt-4"
      />
    </section>
  );
}
