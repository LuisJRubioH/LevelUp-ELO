/**
 * components/OwnApiKeyInput.tsx — La API key propia, con botón para verla.
 * ========================================================================
 * Docente, admin y observador escriben aquí su propia key (settingsStore, guardada solo en
 * este navegador y borrada al cerrar sesión o al entrar otra cuenta). La key por defecto del
 * sistema vive en el servidor (SYSTEM_AI_API_KEY) y nunca llega al navegador: el campo vacío
 * significa «se usa la del sistema», sin mostrarla. «Ver» muestra solo la key propia.
 */

import { useState } from "react";
import { useTranslation } from "react-i18next";

interface Props {
  value: string;
  onChange: (key: string) => void;
  placeholder?: string;
  inputClassName?: string;
  buttonClassName?: string;
}

export function OwnApiKeyInput({ value, onChange, placeholder, inputClassName, buttonClassName }: Props) {
  const { t } = useTranslation();
  const [visible, setVisible] = useState(false);
  const label = visible ? t("layout.hideKey") : t("layout.showKey");
  return (
    <div className="own-key" style={{ display: "flex", gap: 6, alignItems: "center" }}>
      <input
        className={inputClassName}
        style={{ flex: 1, minWidth: 0 }}
        type={visible ? "text" : "password"}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        autoComplete="off"
        spellCheck={false}
        aria-label={t("layout.apiKey")}
      />
      {value && (
        <button
          type="button"
          className={buttonClassName}
          onClick={() => setVisible((v) => !v)}
          aria-pressed={visible}
        >
          {label}
        </button>
      )}
    </div>
  );
}
