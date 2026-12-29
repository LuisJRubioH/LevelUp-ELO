/**
 * pages/Teacher/LatexField.tsx — Un campo de texto con fórmulas entre $ (spec 008 FR-175)
 * ======================================================================================
 * Un <textarea> que crece con lo escrito y pinta de otro color lo que va entre $…$: el color lo
 * da una capa detrás con el mismo texto y las mismas medidas; el textarea, transparente, sigue
 * siendo un campo normal (lector de pantalla, corrector, deshacer).
 */
import { useLayoutEffect, useRef } from "react";
import { formulaProblem, MATH_TOKENS } from "../../components/Math/latex";
import { Icon } from "../../components/ui/Icon";

interface LatexFieldProps {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  onFocus: () => void;
  fieldRef: (node: HTMLTextAreaElement | null) => void;
  /** Un solo renglón lógico: Enter no parte una opción. */
  single?: boolean;
  placeholder?: string;
  maxLength: number;
}

export function LatexField({
  id,
  label,
  value,
  onChange,
  onFocus,
  fieldRef,
  single = false,
  placeholder,
  maxLength,
}: LatexFieldProps) {
  const own = useRef<HTMLTextAreaElement | null>(null);
  const problem = formulaProblem(value);

  useLayoutEffect(() => {
    const field = own.current;
    if (!field) return;
    field.style.height = "0";
    field.style.height = `${field.scrollHeight}px`;
  }, [value]);

  return (
    <div className={"lf" + (single ? " single" : "") + (problem ? " bad" : "")}>
      <div className="lf-box">
        <div className="lf-paint" aria-hidden="true">
          {value.split(MATH_TOKENS).map((part, i) =>
            i % 2 ? <span key={i} className="lf-math">{part}</span> : <span key={i}>{part}</span>,
          )}
          {"\u200b"}
        </div>
        <textarea
          id={id}
          ref={(node) => {
            own.current = node;
            fieldRef(node);
          }}
          aria-label={label}
          aria-invalid={problem !== null}
          aria-describedby={problem ? `${id}-aviso` : undefined}
          rows={1}
          spellCheck
          autoCapitalize="off"
          maxLength={maxLength}
          placeholder={placeholder}
          value={value}
          onFocus={onFocus}
          onKeyDown={(e) => {
            if (single && e.key === "Enter") e.preventDefault();
          }}
          onChange={(e) => onChange(single ? e.target.value.replace(/\s*\n\s*/g, " ") : e.target.value)}
        />
      </div>
      {problem && (
        <p className="lf-problem" id={`${id}-aviso`}>
          <Icon name="alert" size={16} /> {problem.message}.
          {problem.fixed && problem.fixed !== value && (
            <button type="button" onClick={() => onChange(problem.fixed!)}>
              Cerrarla
            </button>
          )}
        </p>
      )}
    </div>
  );
}
