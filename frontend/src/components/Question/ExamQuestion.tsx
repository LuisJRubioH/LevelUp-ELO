/**
 * components/Question/ExamQuestion.tsx
 * ====================================
 * Una pregunta de examen como la ve el estudiante: enunciado, imagen y opciones. La usan el
 * examen y la vista previa de «Mis preguntas» (spec 008 FR-175), para que lo que el docente
 * revisa al escribir sea lo mismo que sale en el examen.
 */
import { MathText } from "../Math/MathContent";
import { displayFractions } from "../Math/displayFractions";
import { optionImage } from "./optionText";
import { QuestionImage, type ImageSize } from "./QuestionImage";

interface ExamQuestionProps {
  content: string;
  options: string[];
  imageUrl?: string | null;
  imageAlt?: string | null;
  imageSize?: ImageSize | null;
  selected?: string;
  /** Sin él, las opciones se ven pero no se marcan (la vista previa). */
  onSelect?: (option: string) => void;
}

export function ExamQuestion({
  content,
  options,
  imageUrl,
  imageAlt,
  imageSize,
  selected,
  onSelect,
}: ExamQuestionProps) {
  return (
    <>
      <div className="sp-card mb-5">
        <p className="leading-relaxed text-base" style={{ color: "var(--text)" }}>
          <MathText text={content} />
        </p>
        <QuestionImage imageUrl={imageUrl} alt={imageAlt} size={imageSize} />
      </div>

      <div className={options.some(optionImage) ? "qi-options" : "space-y-3"}>
        {options.map((opt, index) => {
          const className = [
            "block w-full text-left px-4 py-3 rounded-xl border text-sm transition-all",
            opt === selected
              ? "border-violet-500 bg-violet-600/20 text-violet-200 ring-1 ring-violet-500"
              : "border-slate-600 bg-slate-800/60 text-slate-300" +
                (onSelect ? " hover:border-slate-500 hover:bg-slate-700/60" : ""),
          ].join(" ");
          const text = <MathText text={displayFractions(opt)} />;
          return onSelect ? (
            <button key={opt} onClick={() => onSelect(opt)} className={className}>
              {text}
            </button>
          ) : (
            <div key={index} className={className}>
              {text}
            </div>
          );
        })}
      </div>
    </>
  );
}
