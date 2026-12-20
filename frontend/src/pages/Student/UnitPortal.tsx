/**
 * pages/Student/UnitPortal.tsx — La historia de una unidad, arriba y abajo de su escena (spec 008 FR-123, FR-124)
 * ============================================================================================================
 * Arriba de las tarjetas: la bienvenida, la escena con el guía y la pregunta de KatIA, y las tres
 * preguntas de «Antes de entrar». Se comprueban aquí mismo, sin servidor: no se califican, no se
 * guardan y no bloquean nada, como las del portal de Kemet. Abajo, cuando la unidad está completa, su
 * cierre y hacia dónde sigue la historia. El texto viene de unitPortals.ts.
 */

import { useState } from "react";
import { useTranslation } from "react-i18next";
import type { PortalIcebreaker, UnitPortal } from "./unitPortals";

/** «12», «12,0» y «12.0» son la misma respuesta. */
function sameNumber(given: string, answer: string): boolean {
  const n = Number(given.trim().replace(",", "."));
  return given.trim() !== "" && Number.isFinite(n) && n === Number(answer);
}

function Icebreaker({ item }: { item: PortalIcebreaker }) {
  const { t } = useTranslation();
  const [value, setValue] = useState("");
  const [result, setResult] = useState<"correct" | "wrong" | null>(null);

  const check = () => {
    const ok = item.kind === "numeric" ? sameNumber(value, item.answer) : value === item.expected;
    setResult(ok ? "correct" : "wrong");
  };

  return (
    <li className="lm-portal-ice">
      <p className="lm-portal-ice-q">{item.prompt}</p>
      {item.kind === "numeric" ? (
        <input
          className="lm-portal-ice-input"
          inputMode="decimal"
          aria-label={t("courseMap.route.portalAnswer")}
          value={value}
          onChange={(e) => {
            setValue(e.target.value);
            setResult(null);
          }}
        />
      ) : (
        <div className="lm-portal-ice-options" role="radiogroup" aria-label={item.prompt}>
          {item.options.map((option) => (
            <label key={option.id}>
              <input
                type="radio"
                name={`ice-${item.id}`}
                value={option.id}
                checked={value === option.id}
                onChange={() => {
                  setValue(option.id);
                  setResult(null);
                }}
              />
              {option.text}
            </label>
          ))}
        </div>
      )}
      <button className="lm-portal-ice-btn" onClick={check} disabled={value.trim() === ""}>
        {t("courseMap.route.portalCheck")}
      </button>
      {result && (
        <p className={`lm-portal-ice-fb ${result}`} role="status">
          {result === "correct" ? t("courseMap.route.portalCorrect") : item.hint}
        </p>
      )}
    </li>
  );
}

/** La historia de la unidad, arriba de sus tarjetas. */
export function UnitPortalStory({ portal }: { portal: UnitPortal }) {
  const { t } = useTranslation();
  return (
    <section className="lm-portal">
      <h3 className="lm-portal-title">{portal.title}</h3>
      <p className="lm-portal-welcome">{portal.welcome}</p>
      {portal.scene.map((paragraph, i) => (
        <p key={i}>{paragraph}</p>
      ))}
      <p className="lm-portal-question">{portal.question}</p>
      <section className="lm-portal-before" aria-label={t("courseMap.route.portalAria")}>
        <h3>{t("courseMap.route.portalBefore")}</h3>
        <p className="lm-portal-intro">{t("courseMap.route.portalBeforeIntro")}</p>
        <ol>
          {portal.icebreakers.map((item) => (
            <Icebreaker key={item.id} item={item} />
          ))}
        </ol>
      </section>
    </section>
  );
}

/** El cierre de la unidad, cuando todos sus pasos están completos. */
export function UnitPortalClosing({ portal }: { portal: UnitPortal }) {
  const { t } = useTranslation();
  return (
    <section className="lm-portal lm-portal-closing">
      <h3>{t("courseMap.route.portalClosing")}</h3>
      {portal.closing.map((paragraph, i) => (
        <p key={i}>{paragraph}</p>
      ))}
      <p className="lm-portal-next">{t("courseMap.route.portalNext", { next: portal.next })}</p>
    </section>
  );
}
