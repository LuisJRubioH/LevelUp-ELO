/**
 * pages/Teacher/MyItems.tsx — Mis preguntas (spec 008, entrega MB; FR-170 … FR-177)
 * ================================================================================
 * El banco propio del docente, por materia: solo él lo ve y solo sus exámenes lo usan. La lista
 * vive aquí; escribir una pregunta, en MyItemEditor. La pregunta abierta va en la dirección
 * (`?pregunta=`), así el botón «atrás» del navegador vuelve a la lista.
 */
import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { ApiError, resolveImageUrl } from "../../api/client";
import { myItemsApi, type MyItem, type MyItemCourse } from "../../api/myItems";
import { MathText } from "../../components/Math/MathContent";
import { Icon } from "../../components/ui/Icon";
import { MyItemEditor } from "./MyItemEditor";
import { difficultyName } from "./myItemsDifficulty";
import "./MyItems.css";

/** Con más materias, las pestañas no caben y van en una lista. */
const MAX_TABS = 3;

const plain = (text: string) =>
  text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

export function TeacherMyItems() {
  const [params, setParams] = useSearchParams();
  const [courses, setCourses] = useState<MyItemCourse[]>([]);
  const [items, setItems] = useState<MyItem[]>([]);
  const [state, setState] = useState<"loading" | "ready" | "failed">("loading");
  const [attempt, setAttempt] = useState(0);
  const [courseId, setCourseId] = useState("");
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    let alive = true;
    myItemsApi
      .list()
      .then((bank) => {
        if (!alive) return;
        setCourses(bank.courses);
        setItems(bank.items);
        setState("ready");
      })
      .catch(() => alive && setState("failed"));
    return () => {
      alive = false;
    };
  }, [attempt]);

  // Abre en una materia que ya tenga preguntas.
  const course =
    courses.find((c) => c.id === courseId) ??
    courses.find((c) => items.some((it) => it.course_id === c.id)) ??
    courses[0];
  const count = (id: string) => items.filter((it) => it.course_id === id).length;
  const shown = useMemo(() => {
    const wanted = plain(search.trim());
    return items.filter(
      (it) =>
        it.course_id === course?.id && (!wanted || plain(`${it.content} ${it.topic}`).includes(wanted)),
    );
  }, [items, course, search]);

  const open = params.get("pregunta");
  const copied = params.get("copia") === "1";
  const editing = items.find((it) => it.id === open) ?? null;

  const show = (id: string, copy = false) =>
    setParams(copy ? { pregunta: id, copia: "1" } : { pregunta: id });
  const close = () => setParams({});

  const keep = (saved: MyItem) => {
    setItems((all) =>
      all.some((it) => it.id === saved.id)
        ? all.map((it) => (it.id === saved.id ? saved : it))
        : [saved, ...all],
    );
    setCourseId(saved.course_id);
  };

  // Una ya presentada no se edita, así que se borra desde aquí (FR-177).
  const remove = async (item: MyItem) => {
    if (!confirm("¿Borrar esta pregunta de tu banco? Los resultados de los exámenes no cambian.")) return;
    setError("");
    try {
      await myItemsApi.remove(item.id);
      setItems((all) => all.filter((it) => it.id !== item.id));
    } catch (e) {
      setError(e instanceof ApiError ? e.detail : "No se pudo borrar la pregunta.");
    }
  };

  if (state === "ready" && course && (open === "nueva" || editing)) {
    return (
      <MyItemEditor
        key={`${open}:${copied}`}
        courses={courses}
        courseId={course.id}
        item={editing}
        copy={copied}
        onSaved={keep}
        onReopen={(id) => show(id)}
        onRemoved={(id) => {
          setItems((all) => all.filter((it) => it.id !== id));
          close();
        }}
        onClose={close}
      />
    );
  }

  return (
    <>
      <div className="tc-head">
        <div className="ttl">
          <h1>Mis preguntas</h1>
          <p>Solo tú las ves. Úsalas en los exámenes de tus grupos.</p>
        </div>
        {course && (
          <div className="head-side">
            <button className="btn-pri" onClick={() => show("nueva")}>
              <Icon name="plus" size={18} /> Crear pregunta
            </button>
          </div>
        )}
      </div>

      {state === "loading" ? (
        <p className="mi-note" role="status">Cargando tus preguntas…</p>
      ) : state === "failed" ? (
        <div className="panel">
          <div className="empty">
            <p>No se pudieron cargar tus preguntas.</p>
            <button
              className="btn-soft"
              onClick={() => {
                setState("loading");
                setAttempt((n) => n + 1);
              }}
            >
              Reintentar
            </button>
          </div>
        </div>
      ) : !course ? (
        <div className="panel">
          <div className="empty">
            <div className="em-ic"><Icon name="groups" size={30} /></div>
            <p>Tus preguntas van por materia. Crea primero un grupo y aquí aparece la suya.</p>
            <Link className="btn-soft" to="/teacher/groups">Ir a Grupos</Link>
          </div>
        </div>
      ) : (
        <>
          <div className="mi-bar">
            {courses.length > MAX_TABS ? (
              <select
                className="mi-input mi-course"
                aria-label="Materia"
                value={course.id}
                onChange={(e) => setCourseId(e.target.value)}
              >
                {courses.map((c) => (
                  <option key={c.id} value={c.id}>{c.name} · {count(c.id)}</option>
                ))}
              </select>
            ) : (
              <div className="view-tabs mi-courses" role="group" aria-label="Materia">
                {courses.map((c) => (
                  <button
                    key={c.id}
                    className={c.id === course.id ? "on" : ""}
                    aria-pressed={c.id === course.id}
                    onClick={() => setCourseId(c.id)}
                  >
                    {c.name} · {count(c.id)}
                  </button>
                ))}
              </div>
            )}
            <div className="search mi-search">
              <span className="ic"><Icon name="search" size={18} /></span>
              <input
                type="search"
                placeholder="Buscar"
                aria-label="Buscar en mis preguntas"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>

          {error && <p className="mie-msg error" role="alert">{error}</p>}
          {shown.length === 0 ? (
            <div className="panel">
              <div className="empty">
                <div className="em-ic"><Icon name="bank" size={30} /></div>
                <p>
                  {search.trim()
                    ? "Ninguna pregunta de esta materia coincide con la búsqueda."
                    : "Todavía no tienes preguntas de esta materia. Crea la primera."}
                </p>
              </div>
            </div>
          ) : (
            <ul className="panel mi-list">
              {shown.map((it) => (
                <li key={it.id} className="mi-row">
                  {it.image_url && (
                    <img className="mi-thumb" src={resolveImageUrl(it.image_url)} alt="" loading="lazy" />
                  )}
                  <div className="mi-body">
                    <div className="mi-text">
                      {it.content ? <MathText text={it.content} /> : <em>Sin enunciado</em>}
                    </div>
                    <div className="mi-chips">
                      {it.topic && <span className="mi-chip topic">{it.topic}</span>}
                      <span className="mi-chip">{difficultyName(it.difficulty)}</span>
                      {it.draft && (
                        <span className="mi-chip warn">Borrador: {it.missing[0] ?? "sin terminar"}</span>
                      )}
                      {it.used && <span className="mi-chip">Ya presentada</span>}
                    </div>
                  </div>
                  <div className="mi-acts">
                    <button
                      className="mi-edit"
                      onClick={() => show(it.id, it.used)}
                      aria-label={`${it.used ? "Copiar" : "Editar"} la pregunta: ${it.content.slice(0, 60)}`}
                    >
                      <Icon name={it.used ? "plus" : "pen"} size={18} /> {it.used ? "Copiar" : "Editar"}
                    </button>
                    {it.used && (
                      <button
                        className="mi-edit danger"
                        onClick={() => remove(it)}
                        aria-label={`Borrar la pregunta: ${it.content.slice(0, 60)}`}
                      >
                        <Icon name="trash" size={18} /> Borrar
                      </button>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </>
      )}
    </>
  );
}
