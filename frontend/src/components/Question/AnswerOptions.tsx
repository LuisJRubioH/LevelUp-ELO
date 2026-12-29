/**
 * components/Question/AnswerOptions.tsx
 * ======================================
 * Botones de opciones de respuesta con feedback visual post-respuesta.
 *
 * Spec 001 FR-014 (entrega UZ, la docente: «mostremos la respuesta correcta antes de pasar a la
 * siguiente»): tras responder, la opción correcta queda en verde con «Correcta» y, si falló, la
 * elegida en rojo con «Tu respuesta»; las demás quedan atenuadas. La correcta solo llega del servidor
 * después de responder; si no llega (un ítem reservado), solo se colorea la elegida, como antes.
 */

import { useTranslation } from "react-i18next";
import { MathText } from "../Math/MathContent";
import { displayFractions } from "../Math/displayFractions";
import { Icon } from "../ui/Icon";

interface AnswerOptionsProps {
  options: string[];
  selectedOption: string | null;
  /** null = pre-respuesta; true/false = feedback de la opción elegida */
  isCorrect: boolean | null;
  onSelect: (option: string) => void;
  disabled?: boolean;
  /** La opción correcta, solo después de responder (null: el servidor no la mandó). */
  correctOption?: string | null;
}

type OptionState = "idle" | "selected" | "correct" | "wrong" | "faded";

function optionState(
  option: string,
  selected: string | null,
  isCorrect: boolean | null,
  correctOption: string | null,
): OptionState {
  if (isCorrect === null) return option === selected ? "selected" : "idle";
  if (correctOption) {
    if (option === correctOption) return "correct";
    return option === selected ? "wrong" : "faded";
  }
  // Sin la opción correcta: solo se colorea la elegida.
  if (option === selected) return isCorrect ? "correct" : "wrong";
  return "faded";
}

const BASE =
  "w-full flex items-center gap-3 text-left px-4 py-3 min-h-[56px] rounded-xl text-sm font-medium transition-all duration-200";

const OPTION_CLASS: Record<OptionState, string> = {
  idle: `${BASE} cursor-pointer border border-slate-600 bg-slate-800 text-slate-200 hover:border-violet-500/60 hover:bg-slate-700`,
  selected: `${BASE} cursor-pointer border-2 border-violet-400 bg-violet-900/40 text-violet-100`,
  correct: `${BASE} border-2 border-emerald-400 bg-emerald-900/25 text-slate-100`,
  wrong: `${BASE} border-2 border-red-400 bg-red-900/20 text-slate-100`,
  faded: `${BASE} border border-slate-700 bg-slate-800/50 text-slate-400`,
};

const BADGE_CLASS: Record<OptionState, string> = {
  idle: "bg-slate-700 text-slate-200",
  selected: "bg-violet-500 text-white",
  correct: "bg-emerald-400 text-emerald-950",
  wrong: "bg-red-950 text-red-300",
  faded: "bg-slate-700/60 text-slate-400",
};

const LABELS = ["A", "B", "C", "D"];

export function AnswerOptions({
  options,
  selectedOption,
  isCorrect,
  onSelect,
  disabled = false,
  correctOption = null,
}: AnswerOptionsProps) {
  const { t } = useTranslation();
  const answered = isCorrect !== null;
  return (
    <div className="flex flex-col gap-3 mt-4" role="group" aria-label={t("answers.groupLabel")}>
      {options.map((option, idx) => {
        const label = LABELS[idx] ?? String(idx + 1);
        const isSelected = option === selectedOption;
        const state = optionState(option, selectedOption, isCorrect, correctOption);
        let ariaLabel = t("answers.option", { letter: label });
        if (answered && isSelected) {
          ariaLabel += " " + (isCorrect ? t("answers.correctSuffix") : t("answers.incorrectSuffix"));
        } else if (answered && state === "correct") {
          ariaLabel += " " + t("answers.correctOptionSuffix");
        }
        // Tras responder, la etiqueta dice qué es cada opción marcada.
        const tag =
          answered && state === "correct"
            ? t("answers.correctTag")
            : answered && state === "wrong"
              ? t("answers.yourAnswerTag")
              : null;
        return (
          <button
            key={idx}
            className={OPTION_CLASS[state]}
            onClick={() => onSelect(option)}
            disabled={disabled || answered}
            aria-pressed={isSelected}
            aria-label={ariaLabel}
            aria-disabled={disabled || answered}
          >
            <span
              className={`flex-none inline-flex w-7 h-7 rounded-full text-xs font-bold items-center justify-center ${BADGE_CLASS[state]}`}
              aria-hidden="true"
            >
              {label}
            </span>
            <span className="min-w-0">
              <MathText text={displayFractions(option)} />
            </span>
            {tag && (
              <span
                className={`ml-auto flex flex-none items-center gap-1.5 text-sm font-semibold ${
                  state === "correct" ? "text-emerald-300" : "text-red-300"
                }`}
                aria-hidden="true"
              >
                <Icon name={state === "correct" ? "check" : "x"} size={18} />
                {tag}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
