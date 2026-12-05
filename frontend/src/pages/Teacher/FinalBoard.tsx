/**
 * pages/Teacher/FinalBoard.tsx
 * ============================
 * Spec 006 TB (FR-107 … FR-111): the board of the olympiad's final, projected in the room from the
 * teacher's panel. «En vivo»: each institution with its finalists by code — never a name nor a
 * grade — and their multiple-choice items right so far, refreshed every few seconds, with each
 * test's weights. «Premiación»: once every grade is decided, the first three of each grade and the
 * main prize by the criterion the organisers chose; before that, only how many grades are pending.
 */

import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import { teacherApi, type BoardCriterion } from "../../api/teacher";
import "./TeacherConsole.css";

type Mode = "live" | "awards";

const PLACE_LABEL = ["", "1.er puesto", "2.º puesto", "3.er puesto"];

function Live({ templates }: { templates: string }) {
  const { data, isError } = useQuery({
    queryKey: ["final-board-live", templates],
    queryFn: () => teacherApi.boardLive(templates),
    refetchInterval: 5_000,
  });
  if (isError) return <p className="fb-note" role="alert">No se pudo leer el tablero.</p>;
  if (!data) return <p className="fb-note">Cargando…</p>;
  return (
    <>
      <div className="fb-weights" aria-label="Peso de cada tipo de pregunta">
        {data.tests.map((t) => (
          <span key={t.template_id}>
            <b>{t.title}</b> · opción múltiple {t.weights.multiple_choice} %
            {t.weights.open > 0 && ` · abiertas ${t.weights.open} % (se revelan en la premiación)`}
          </span>
        ))}
      </div>
      <div className="fb-grid">
        {data.institutions.map((inst) => (
          <section key={inst.institution} className="fb-inst" aria-label={inst.institution}>
            <h2>{inst.institution}</h2>
            <ul>
              {inst.finalists.map((f) => (
                <li key={f.code} className={`fb-${f.status}`}>
                  <span className="fb-code">{f.code}</span>
                  <span className="fb-bar" aria-hidden="true">
                    <motion.span
                      animate={{ width: f.total ? `${(f.right / f.total) * 100}%` : "0%" }}
                      transition={{ type: "spring", stiffness: 90, damping: 18 }}
                    />
                  </span>
                  <span className="fb-count">
                    {f.status === "not_started"
                      ? "—"
                      : f.status === "paper"
                        ? "en papel"
                        : `${f.right} aciertos`}
                    {f.status === "submitted" && " · entregó"}
                  </span>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </>
  );
}

function Awards({ templates }: { templates: string }) {
  const [criterion, setCriterion] = useState<BoardCriterion>("percentage");
  const [revealed, setRevealed] = useState(false);
  const { data, isError, refetch, isFetching } = useQuery({
    queryKey: ["final-board-awards", templates, criterion],
    queryFn: () => teacherApi.boardAwards(templates, criterion),
    enabled: revealed,
  });

  if (!revealed) {
    return (
      <div className="fb-reveal">
        <label>
          Criterio del premio mayor
          <select value={criterion} onChange={(e) => setCriterion(e.target.value as BoardCriterion)}>
            <option value="percentage">Mayor porcentaje de acierto (opción A)</option>
            <option value="standardized">Mayor distancia sobre el promedio de su grado (opción B)</option>
          </select>
        </label>
        <button className="btn-pri" onClick={() => setRevealed(true)}>
          Revelar resultados
        </button>
      </div>
    );
  }
  if (isError) return <p className="fb-note" role="alert">No se pudieron leer los resultados.</p>;
  if (!data) return <p className="fb-note">Cargando…</p>;
  if (!data.ready) {
    return (
      <div className="fb-reveal" role="status">
        <p className="fb-note">
          Faltan {data.pending} {data.pending === 1 ? "nota" : "notas"} por verificar. Los resultados se
          revelan cuando todas estén calificadas.
        </p>
        <button className="btn-soft" disabled={isFetching} onClick={() => refetch()}>
          Volver a comprobar
        </button>
      </div>
    );
  }
  return (
    <div className="fb-awards">
      {data.grades.map((g, gi) => (
        <section key={g.template_id} className="fb-podium" aria-label={g.title}>
          <h2>{g.title}</h2>
          <ol>
            <AnimatePresence>
              {g.podium.map((p, i) => (
                <motion.li
                  key={`${p.position}-${p.name}`}
                  initial={{ opacity: 0, scale: 0.85 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: gi * 0.4 + (g.podium.length - i) * 0.5 }}
                >
                  <span className="fb-place">
                    {PLACE_LABEL[p.position] ?? `${p.position}.º`}
                    {p.tied && " · empate"}
                  </span>
                  <b>{p.name}</b>
                  <span>{p.institution}</span>
                </motion.li>
              ))}
            </AnimatePresence>
          </ol>
        </section>
      ))}
      {data.prize.length > 0 && (
        <motion.section
          className="fb-prize"
          aria-label="Premio mayor"
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: data.grades.length * 0.4 + 2 }}
        >
          <h2>Premio mayor</h2>
          {data.prize.map((w) => (
            <p key={`${w.title}-${w.name}`}>
              <b>{w.name}</b> · {w.institution} · {w.title}
            </p>
          ))}
          {data.prize.length > 1 && <p className="fb-note">Empate: se resuelve con el problema de desempate.</p>}
        </motion.section>
      )}
    </div>
  );
}

export function FinalBoard() {
  const [params] = useSearchParams();
  const templates = params.get("templates") ?? "";
  const [mode, setMode] = useState<Mode>("live");

  return (
    <div className="lue-tc fb-page">
      <header className="fb-head">
        <h1>Olimpiada · Final</h1>
        <nav aria-label="Modo del tablero">
          <button aria-pressed={mode === "live"} onClick={() => setMode("live")}>
            En vivo
          </button>
          <button aria-pressed={mode === "awards"} onClick={() => setMode("awards")}>
            Premiación
          </button>
        </nav>
      </header>
      {!templates ? (
        <p className="fb-note">Elige las pruebas de la final desde Exámenes.</p>
      ) : mode === "live" ? (
        <Live templates={templates} />
      ) : (
        <Awards templates={templates} />
      )}
    </div>
  );
}
