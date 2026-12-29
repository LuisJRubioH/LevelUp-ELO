/**
 * components/Question/OptionImage.tsx — La imagen de una opción (spec 008 FR-176)
 * ==============================================================================
 * La dibuja MathText, así que se ve igual en el examen, su vista previa, los resultados y la hoja
 * impresa. Va dentro del botón de la opción: si no carga se reintenta sola, sin otro botón.
 */
import { useEffect, useState } from "react";
import { resolveImageUrl } from "../../api/client";
import type { OptionImageParts } from "./optionText";
import "./QuestionImage.css";

const RETRIES = 3;

export function OptionImage({ url, alt }: OptionImageParts) {
  const [tries, setTries] = useState(0);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (!failed || tries >= RETRIES) return;
    const again = setTimeout(() => {
      setTries((n) => n + 1);
      setFailed(false);
    }, 2000 * (tries + 1));
    return () => clearTimeout(again);
  }, [failed, tries]);

  if (failed) return <span className="qi-lost">No cargó la imagen{alt && `: ${alt}`}</span>;
  return (
    <img
      key={tries}
      className="qi-option"
      src={resolveImageUrl(url)}
      alt={alt || "Opción con imagen"}
      onError={() => setFailed(true)}
    />
  );
}
