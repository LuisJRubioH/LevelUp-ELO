/**
 * Spec 007 EX (FR-080): the League's exhibition, opened by the teacher for one of their subjects —
 * while it is open, its students may play students of any institution, and no match moves a
 * rating. Opened for a set time; closed early here. Matches already playing finish as they are.
 */
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { teacherApi, type Group, type LeagueExhibition } from "../../api/teacher";

/** Spec 007 FR-085: the server's UTC time ("YYYY-MM-DD HH:MM:SS") in the teacher's own clock. */
function localTime(utc: string): string {
  const iso = /[zZ]|[+-]\d\d:?\d\d$/.test(utc) ? utc : utc.replace(" ", "T") + "Z";
  const d = new Date(iso);
  return isNaN(d.getTime())
    ? utc.slice(11, 16)
    : d.toLocaleTimeString("es-CO", { hour: "2-digit", minute: "2-digit" });
}

export function LeagueExhibitionModal({
  groups,
  courseNames,
  onClose,
}: {
  groups: Group[];
  courseNames: Map<string, string>;
  onClose: () => void;
}) {
  const courses = [...new Set(groups.map((g) => g.course_id).filter((c): c is string => !!c))];
  const [course, setCourse] = useState(courses[0] ?? "");
  const [minutes, setMinutes] = useState(120);
  const [title, setTitle] = useState("Exhibición de la Liga");
  const [list, setList] = useState<LeagueExhibition[] | null>(null);
  const [error, setError] = useState("");

  const load = () =>
    teacherApi
      .exhibitions()
      .then((r) => setList(r.exhibitions))
      .catch(() => setList([]));
  useEffect(() => {
    load();
  }, []);

  const open = async () => {
    setError("");
    try {
      await teacherApi.openExhibition({ course_id: course, minutes, title });
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo abrir la exhibición.");
    }
  };
  const close = async (id: number) => {
    setError("");
    try {
      await teacherApi.closeExhibition(id);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo cerrar la exhibición.");
    }
  };

  return (
    <div className="grp-backdrop center" onClick={onClose}>
      <motion.div
        className="grp-modal"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label="Exhibición de la Liga"
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h2>Exhibición de la Liga</h2>
        <p className="gm-sub">
          Mientras esté abierta, los estudiantes de la materia pueden jugar contra estudiantes de
          cualquier institución. Ninguna partida de exhibición cambia el ELO.
        </p>
        <label className="gm-field">
          <span>Materia</span>
          <select value={course} onChange={(e) => setCourse(e.target.value)}>
            {courses.map((c) => (
              <option key={c} value={c}>
                {courseNames.get(c) ?? c}
              </option>
            ))}
          </select>
        </label>
        <label className="gm-field">
          <span>Nombre en la pantalla</span>
          <input value={title} maxLength={120} onChange={(e) => setTitle(e.target.value)} />
        </label>
        <label className="gm-field">
          <span>Minutos abierta (10 a 480)</span>
          <input
            type="number"
            min={10}
            max={480}
            value={minutes}
            onChange={(e) => setMinutes(Number(e.target.value) || 0)}
          />
        </label>
        {error && (
          <p className="gm-err" role="alert">
            {error}
          </p>
        )}
        <div className="gm-foot">
          <button className="btn-soft" onClick={onClose}>
            Cerrar
          </button>
          <button className="btn-pri" disabled={!course} onClick={open}>
            Abrir exhibición
          </button>
        </div>
        {list && list.length > 0 && (
          <ul className="lx-list" aria-label="Exhibiciones">
            {list.map((x) => (
              <li key={x.id}>
                <span>
                  <b>{x.title}</b> · {courseNames.get(x.course_id) ?? x.course_id} · hasta{" "}
                  {localTime(x.ends_at)}
                </span>
                {x.open ? (
                  <button
                    className="btn-soft"
                    onClick={() => {
                      // Spec 007 FR-085: the exhibition ends only once the teacher says so.
                      if (confirm(`¿Terminar la exhibición «${x.title}»? Se cierra para todos.`)) close(x.id);
                    }}
                  >
                    Terminar
                  </button>
                ) : (
                  <span className="lx-closed">cerrada</span>
                )}
              </li>
            ))}
          </ul>
        )}
      </motion.div>
    </div>
  );
}
