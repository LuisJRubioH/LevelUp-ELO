/**
 * pages/Admin/DateField.tsx
 * =========================
 * Campo de fecha en día/mes/año (es-CO), sea cual sea el idioma del navegador
 * (QA 2026-12-09 #11: el `<input type="date">` nativo sale en mm/dd/yyyy en un
 * navegador en inglés). Recibe y entrega la fecha ISO `yyyy-mm-dd` ("" = vacía),
 * igual que el campo nativo, así que las páginas no cambian su estado. El botón
 * abre el calendario nativo del navegador.
 */

import { useRef, useState } from "react";

type Props = {
  value: string;
  onChange: (iso: string) => void;
  className?: string;
  "aria-label"?: string;
};

function isoToText(iso: string): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  return m ? `${m[3]}/${m[2]}/${m[1]}` : "";
}

/** "31/12/2026" → "2026-12-31"; null if the text is not a real day. */
function textToIso(text: string): string | null {
  const m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(text.trim());
  if (!m) return null;
  const [d, mo, y] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const date = new Date(Date.UTC(y, mo - 1, d));
  if (date.getUTCFullYear() !== y || date.getUTCMonth() !== mo - 1 || date.getUTCDate() !== d) return null;
  return `${y}-${String(mo).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}

/** Keeps digits and inserts the slashes as the user types: "3112" → "31/12". */
function mask(raw: string): string {
  const digits = raw.replace(/\D/g, "").slice(0, 8);
  const parts = [digits.slice(0, 2), digits.slice(2, 4), digits.slice(4, 8)].filter(Boolean);
  return parts.join("/");
}

export function DateField({ value, onChange, className = "", "aria-label": ariaLabel }: Props) {
  const [text, setText] = useState(() => isoToText(value));
  // The page may reset the value (e.g. after creating): follow it without an effect.
  const [seen, setSeen] = useState(value);
  if (value !== seen) {
    setSeen(value);
    setText(isoToText(value));
  }
  const picker = useRef<HTMLInputElement>(null);
  // Incomplete or not a real day: marked, and the page sees no date until it is fixed.
  const invalid = text !== "" && textToIso(text) === null;

  const update = (next: string) => {
    setText(next);
    if (next === "") {
      setSeen("");
      onChange("");
      return;
    }
    const iso = textToIso(next) ?? "";
    setSeen(iso);
    onChange(iso);
  };

  return (
    <span className={"adm-date " + className} data-invalid={invalid || undefined}>
      <input
        type="text"
        inputMode="numeric"
        placeholder="dd/mm/aaaa"
        aria-label={ariaLabel}
        aria-invalid={invalid || undefined}
        value={text}
        onChange={(e) => {
          // A pasted (or scripted) ISO date is taken as is: "2026-12-31" → "31/12/2026".
          const raw = e.target.value.trim();
          update(/^\d{4}-\d{2}-\d{2}$/.test(raw) ? isoToText(raw) : mask(raw));
        }}
      />
      <button
        type="button"
        className="adm-date-btn"
        aria-label="Abrir calendario"
        onClick={() => picker.current?.showPicker?.()}
      >
        📅
      </button>
      <input
        ref={picker}
        type="date"
        tabIndex={-1}
        aria-hidden="true"
        className="adm-date-native"
        value={textToIso(text) ?? ""}
        onChange={(e) => update(isoToText(e.target.value))}
      />
    </span>
  );
}
