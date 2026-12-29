/**
 * pages/Teacher/MyItemEditor.tsx — Crear o editar una pregunta propia (spec 008, entregas MB y MC)
 * ========================================================================================
 * A la izquierda se escribe; a la derecha se ve la pregunta con el mismo componente del examen
 * (FR-175). En el celular son dos pestañas, «Escribir» y «Ver». Una pregunta incompleta se
 * guarda como borrador y el servidor dice qué le falta (FR-171).
 */
import { useEffect, useRef, useState, type ClipboardEvent, type DragEvent } from "react";
import { ApiError, resolveImageUrl } from "../../api/client";
import { myItemsApi, type MyItem, type MyItemCourse, type MyItemFiles } from "../../api/myItems";
import { MathFormula } from "../../components/Math/MathContent";
import { formulaProblem } from "../../components/Math/latex";
import { ExamQuestion } from "../../components/Question/ExamQuestion";
import { imageOption, optionImage } from "../../components/Question/optionText";
import type { ImageSize } from "../../components/Question/QuestionImage";
import { Icon } from "../../components/ui/Icon";
import "../Student/StudentContent.css";
import { ImageAdjuster } from "./ImageAdjuster";
import { LatexField } from "./LatexField";
import { LATEX_KEYS, pressKey, type LatexKey } from "./latexKeys";
import { DIFFICULTIES, difficultyName } from "./myItemsDifficulty";

const MAX_OPTIONS = 6;
const ACCEPT = "image/png,image/jpeg,image/webp,image/gif";
const LETTERS = "ABCDEF";

/** Dónde va una imagen: en el enunciado o en la opción de ese puesto. */
type Place = "content" | number;
/** Un recorte sin guardar: lo que se envía y el original, para reajustar. */
interface Cut { blob: Blob; original: Blob }

/** La opción sobre la que se pegó o se soltó una imagen; fuera de una opción, el enunciado. */
const placeOf = (target: EventTarget): Place => {
  const option = target instanceof Element && target.closest<HTMLElement>("[data-option]");
  return option ? Number(option.dataset.option) : "content";
};

interface Draft {
  courseId: string;
  topic: string;
  content: string;
  options: string[];
  correct: number | null;
  difficulty: number;
  imageUrl: string | null;
  imageAlt: string;
  imageSize: ImageSize;
}

const blank = (courseId: string, topic = "", difficulty = 1200): Draft => ({
  courseId,
  topic,
  content: "",
  options: ["", "", "", ""],
  correct: null,
  difficulty,
  imageUrl: null,
  imageAlt: "",
  imageSize: "medium",
});

const fromItem = (it: MyItem): Draft => ({
  courseId: it.course_id,
  topic: it.topic,
  content: it.content,
  options: it.options.length >= 2 ? it.options : [...it.options, "", ""].slice(0, 2),
  correct: it.correct_index,
  difficulty: it.difficulty,
  imageUrl: it.image_url,
  imageAlt: it.image_alt ?? "",
  imageSize: it.image_size ?? "medium",
});

interface MyItemEditorProps {
  courses: MyItemCourse[];
  courseId: string;
  item: MyItem | null;
  /** Se parte de `item`, pero se guarda como pregunta nueva. */
  copy: boolean;
  onSaved: (item: MyItem) => void;
  onReopen: (id: string) => void;
  onRemoved: (id: string) => void;
  onClose: () => void;
}

export function MyItemEditor({
  courses,
  courseId,
  item,
  copy,
  onSaved,
  onReopen,
  onRemoved,
  onClose,
}: MyItemEditorProps) {
  const [draft, setDraft] = useState<Draft>(() => (item ? fromItem(item) : blank(courseId)));
  const [saved, setSaved] = useState(() => JSON.stringify(draft));
  const [picked, setPicked] = useState<(Cut & { url: string }) | null>(null);
  // Los recortes de las opciones, por la dirección `blob:` que lleva cada una.
  const [cuts, setCuts] = useState<Record<string, Cut>>({});
  const [adjusting, setAdjusting] = useState<{ blob: Blob; url: string; place: Place } | null>(null);
  const [view, setView] = useState<"write" | "see">("write");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [over, setOver] = useState(false);
  const file = useRef<HTMLInputElement>(null);
  const wanted = useRef<Place>("content");
  const optionUrls = useRef<string[]>([]);
  const fields = useRef<Record<string, HTMLTextAreaElement | null>>({});
  const focused = useRef("content");

  const editing = item && !copy ? item : null;
  const course = courses.find((c) => c.id === draft.courseId);
  const dirty = JSON.stringify(draft) !== saved || picked !== null;
  const shownImage = picked?.url ?? resolveImageUrl(draft.imageUrl) ?? null;

  const change = (patch: Partial<Draft>) => {
    setDraft((d) => ({ ...d, ...patch }));
    setNotice("");
  };
  const setOption = (index: number, value: string) =>
    change({ options: draft.options.map((o, i) => (i === index ? value : o)) });

  useEffect(() => {
    if (!dirty) return;
    const warn = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);

  useEffect(() => {
    const url = picked?.url;
    return () => {
      if (url) URL.revokeObjectURL(url);
    };
  }, [picked]);

  useEffect(() => {
    const urls = optionUrls.current;
    return () => urls.forEach((url) => URL.revokeObjectURL(url));
  }, []);

  const press = (key: LatexKey) => {
    const name = fields.current[focused.current] ? focused.current : "content";
    const field = fields.current[name];
    if (!field) return;
    const next = pressKey(field.value, field.selectionStart, field.selectionEnd, key);
    if (name === "content") change({ content: next.text });
    else setOption(Number(name), next.text);
    requestAnimationFrame(() => {
      field.focus();
      field.setSelectionRange(next.cursor, next.cursor);
    });
  };

  const choose = (place: Place) => {
    wanted.current = place;
    file.current?.click();
  };
  const openAdjuster = (blob: Blob, place: Place) =>
    setAdjusting({ blob, url: URL.createObjectURL(blob), place });
  const closeAdjuster = () => {
    if (adjusting) URL.revokeObjectURL(adjusting.url);
    setAdjusting(null);
  };
  const take = (chosen: File | null | undefined, place: Place) => {
    if (!chosen) return;
    if (!chosen.type.startsWith("image/")) {
      setError("Ese archivo no es una imagen.");
      return;
    }
    setError("");
    openAdjuster(chosen, place);
  };
  const paste = (e: ClipboardEvent) => {
    const image = [...e.clipboardData.files].find((f) => f.type.startsWith("image/"));
    if (!image) return;
    e.preventDefault();
    take(image, placeOf(e.target));
  };
  const dropped = (e: DragEvent) => {
    if (!e.dataTransfer.types.includes("Files")) return;
    e.preventDefault();
    setOver(false);
    take(e.dataTransfer.files[0], placeOf(e.target));
  };

  const adjust = async (place: Place) => {
    const url = place === "content" ? draft.imageUrl : optionImage(draft.options[place])?.url;
    const cut = place === "content" ? picked : cuts[url ?? ""];
    if (cut) return openAdjuster(cut.original, place);
    try {
      const answer = await fetch(resolveImageUrl(url) ?? "");
      if (!answer.ok) throw new Error(String(answer.status));
      openAdjuster(await answer.blob(), place);
    } catch {
      setError("No se pudo abrir la imagen guardada. Puedes subirla otra vez.");
    }
  };

  const save = async (another: boolean) => {
    setSaving(true);
    setError("");
    setNotice("");
    const files: MyItemFiles = { image: picked?.blob ?? null, options: [] };
    const options = draft.options.map((option) => {
      const image = optionImage(option);
      const cut = image && cuts[image.url];
      return cut ? imageOption(image.alt, `nueva:${files.options.push(cut.blob) - 1}`) : option;
    });
    const question = {
      course_id: draft.courseId,
      topic: draft.topic,
      content: draft.content,
      options,
      correct_index: draft.correct,
      difficulty: draft.difficulty,
      image_url: picked ? null : draft.imageUrl,
      image_alt: draft.imageAlt,
      image_size: draft.imageSize,
      undrawn: [draft.content, ...draft.options.filter((o) => !optionImage(o))].some(
        (text) => formulaProblem(text) !== null,
      ),
    };
    try {
      const kept = editing
        ? await myItemsApi.update(editing.id, question, files)
        : await myItemsApi.create(question, files);
      onSaved(kept);
      const stored = fromItem(kept);
      setPicked(null);
      setCuts({});
      setDraft(stored);
      setSaved(JSON.stringify(stored));
      if (kept.draft) {
        // Se queda aquí, ya con su propia dirección, para completarla.
        if (editing?.id !== kept.id) onReopen(kept.id);
      } else if (!another) {
        onClose();
      } else {
        const next = blank(kept.course_id, kept.topic, kept.difficulty);
        setDraft(next);
        setSaved(JSON.stringify(next));
        setNotice("Guardada. Escribe la siguiente.");
        fields.current.content?.focus();
        if (editing || copy) onReopen("nueva");
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.detail : "No se pudo guardar la pregunta.");
    } finally {
      setSaving(false);
    }
  };

  const leave = () => {
    if (!dirty || confirm("Tienes cambios sin guardar en la pregunta. ¿Descartarlos?")) onClose();
  };

  const remove = async () => {
    if (!editing || !confirm("¿Borrar esta pregunta de tu banco?")) return;
    try {
      await myItemsApi.remove(editing.id);
      onRemoved(editing.id);
    } catch (e) {
      setError(e instanceof ApiError ? e.detail : "No se pudo borrar la pregunta.");
    }
  };

  return (
    <div className="mie" onPaste={paste}>
      <button type="button" className="mi-link mie-back" onClick={leave}>
        <Icon name="back" size={18} /> Mis preguntas
      </button>
      <div className="tc-head mie-head">
        <div className="ttl">
          <h1>{editing ? "Editar pregunta" : copy ? "Copiar pregunta" : "Crear pregunta"}</h1>
        </div>
        <div className="head-side">
          <button type="button" className="btn-soft" disabled={saving} onClick={() => save(true)}>
            Guardar y crear otra
          </button>
          <button type="button" className="btn-pri" disabled={saving} onClick={() => save(false)}>
            {saving ? "Guardando…" : "Guardar"}
          </button>
        </div>
      </div>

      <div className="mi-seg mie-views" role="group" aria-label="Vista">
        <button type="button" className={view === "write" ? "on" : ""} aria-pressed={view === "write"} onClick={() => setView("write")}>
          Escribir
        </button>
        <button type="button" className={view === "see" ? "on" : ""} aria-pressed={view === "see"} onClick={() => setView("see")}>
          Ver
        </button>
      </div>

      {error && <p className="mie-msg error" role="alert">{error}</p>}
      {notice && <p className="mie-msg ok" role="status">{notice}</p>}
      {editing?.draft && (
        <p className="mie-msg warn" role="status">
          <Icon name="alert" size={18} />
          <span>
            <b>Es un borrador: {editing.missing.join(", ")}.</b> No sale en los exámenes hasta que la
            completes y la guardes.
          </span>
        </p>
      )}

      <div className={`mie-cols ${view}`}>
        <div
          className={"mie-write" + (over ? " over" : "")}
          onDragOver={(e) => {
            if (!e.dataTransfer.types.includes("Files")) return;
            e.preventDefault();
            setOver(true);
          }}
          onDragLeave={(e) => {
            if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setOver(false);
          }}
          onDrop={dropped}
        >
          <div className="mie-pair">
            <label>
              <span className="mi-label">Materia</span>
              <select
                className="mi-input"
                value={draft.courseId}
                onChange={(e) => change({ courseId: e.target.value, topic: "" })}
              >
                {courses.map((c) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </label>
            <label>
              <span className="mi-label">Tema</span>
              <select className="mi-input" value={draft.topic} onChange={(e) => change({ topic: e.target.value })}>
                <option value="">Elige un tema</option>
                {course?.topics.map((topic) => (
                  <option key={topic} value={topic}>{topic}</option>
                ))}
              </select>
            </label>
          </div>

          <span className="mi-label" aria-hidden="true">Enunciado</span>
          <div className="mie-keys" role="group" aria-label="Fórmulas">
            {LATEX_KEYS.map((key) => (
              <button
                key={key.name}
                type="button"
                aria-label={key.name}
                title={key.name}
                // El campo conserva el cursor: la tecla escribe donde se estaba escribiendo.
                onMouseDown={(e) => e.preventDefault()}
                onClick={() => press(key)}
              >
                <MathFormula math={key.face} />
              </button>
            ))}
          </div>
          <LatexField
            id="mie-content"
            label="Enunciado"
            value={draft.content}
            maxLength={4000}
            placeholder="Escribe el enunciado. Las fórmulas van entre $ y $."
            fieldRef={(node) => {
              fields.current.content = node;
            }}
            onFocus={() => {
              focused.current = "content";
            }}
            onChange={(content) => change({ content })}
          />

          <input
            ref={file}
            type="file"
            accept={ACCEPT}
            className="sr-only"
            tabIndex={-1}
            aria-label="Imagen de la pregunta"
            onChange={(e) => {
              take(e.target.files?.[0], wanted.current);
              wanted.current = "content";
              e.target.value = "";
            }}
          />
          {shownImage ? (
            <div className="mie-image">
              <img src={shownImage} alt={draft.imageAlt || "Imagen de la pregunta"} />
              <button type="button" className="mi-link" onClick={() => adjust("content")}>
                <Icon name="crop" size={18} /> Ajustar
              </button>
              <button
                type="button"
                className="mi-link"
                onClick={() => {
                  setPicked(null);
                  change({ imageUrl: null, imageAlt: "" });
                }}
              >
                <Icon name="x" size={18} /> Quitar
              </button>
            </div>
          ) : (
            <button type="button" className="mie-image empty" onClick={() => choose("content")}>
              <Icon name="image" size={20} />
              <span>
                <b>Poner una imagen</b> También puedes pegarla o arrastrarla aquí.
              </span>
            </button>
          )}

          <fieldset className="mie-options">
            <legend className="mi-label">Opciones: marca la correcta</legend>
            {draft.options.map((option, i) => {
              const image = optionImage(option);
              return (
                <div key={i} className="mie-option" data-option={i}>
                  <button
                    type="button"
                    className={"mie-key" + (draft.correct === i ? " on" : "")}
                    aria-pressed={draft.correct === i}
                    aria-label={draft.correct === i ? `${LETTERS[i]} es la correcta` : `Marcar ${LETTERS[i]} como la correcta`}
                    onClick={() => change({ correct: i })}
                  >
                    {draft.correct === i ? <Icon name="check" size={22} /> : LETTERS[i]}
                  </button>
                  {image ? (
                    <div className="mie-image">
                      <img src={resolveImageUrl(image.url)} alt={image.alt || `Imagen de la opción ${LETTERS[i]}`} />
                      <div>
                        <button type="button" className="mi-link" aria-label={`Ajustar la imagen de la opción ${LETTERS[i]}`} onClick={() => adjust(i)}>
                          <Icon name="crop" size={18} /> Ajustar
                        </button>
                        <button type="button" className="mi-link" aria-label={`Quitar la imagen de la opción ${LETTERS[i]}`} onClick={() => setOption(i, "")}>
                          <Icon name="x" size={18} /> Quitar
                        </button>
                      </div>
                    </div>
                  ) : (
                    <LatexField
                      id={`mie-option-${i}`}
                      label={`Opción ${LETTERS[i]}`}
                      single
                      value={option}
                      maxLength={600}
                      fieldRef={(node) => {
                        fields.current[i] = node;
                      }}
                      onFocus={() => {
                        focused.current = String(i);
                      }}
                      onChange={(value) => setOption(i, value)}
                    />
                  )}
                  {!image && (
                    <button
                      type="button"
                      className="mie-drop"
                      aria-label={`Poner una imagen en la opción ${LETTERS[i]}`}
                      title="Poner una imagen"
                      onClick={() => choose(i)}
                    >
                      <Icon name="image" size={18} />
                    </button>
                  )}
                  {draft.options.length > 2 && (
                    <button
                      type="button"
                      className="mie-drop"
                      aria-label={`Quitar la opción ${LETTERS[i]}`}
                      title="Quitar"
                      onClick={() =>
                        change({
                          options: draft.options.filter((_, k) => k !== i),
                          correct:
                            draft.correct === null || draft.correct === i
                              ? null
                              : draft.correct - (draft.correct > i ? 1 : 0),
                        })
                      }
                    >
                      <Icon name="x" size={18} />
                    </button>
                  )}
                </div>
              );
            })}
            {draft.options.length < MAX_OPTIONS && (
              <button type="button" className="mi-link" onClick={() => change({ options: [...draft.options, ""] })}>
                <Icon name="plus" size={18} /> Agregar opción
              </button>
            )}
          </fieldset>

          <div className="mie-level">
            <span className="mi-label" id="mie-level">Dificultad</span>
            <div className="mi-seg" role="group" aria-labelledby="mie-level">
              {DIFFICULTIES.map((d) => {
                const on = difficultyName(draft.difficulty) === d.name;
                return (
                  <button
                    key={d.value}
                    type="button"
                    className={on ? "on" : ""}
                    aria-pressed={on}
                    onClick={() => change({ difficulty: d.value })}
                  >
                    {d.name}
                  </button>
                );
              })}
            </div>
          </div>

          {editing && (
            <button type="button" className="mi-link danger" onClick={remove}>
              Borrar pregunta
            </button>
          )}
        </div>

        <section className="panel mie-see" aria-label="Así la ve el estudiante">
          <h2 className="mi-label">Así la ve el estudiante</h2>
          {draft.content.trim() || shownImage || draft.options.some((o) => o.trim()) ? (
            <>
              <ExamQuestion
                content={draft.content}
                options={draft.options.filter((o) => o.trim())}
                imageUrl={shownImage}
                imageAlt={draft.imageAlt}
                imageSize={draft.imageSize}
              />
              <p className="mi-note">En el examen, el orden de las opciones cambia para cada estudiante.</p>
            </>
          ) : (
            <p className="mi-note">Aquí aparece la pregunta a medida que la escribes.</p>
          )}
        </section>
      </div>

      {adjusting && (
        <ImageAdjuster
          key={adjusting.url}
          url={adjusting.url}
          size={adjusting.place === "content" ? draft.imageSize : undefined}
          alt={adjusting.place === "content" ? draft.imageAlt : (optionImage(draft.options[adjusting.place])?.alt ?? "")}
          onUse={({ blob, size, alt }) => {
            const url = URL.createObjectURL(blob);
            const cut = { blob, original: adjusting.blob };
            if (adjusting.place === "content") {
              setPicked({ ...cut, url });
              change({ imageSize: size ?? "medium", imageAlt: alt });
            } else {
              optionUrls.current.push(url);
              setCuts((c) => ({ ...c, [url]: cut }));
              setOption(adjusting.place, imageOption(alt, url));
            }
            closeAdjuster();
          }}
          onAnother={() => {
            closeAdjuster();
            choose(adjusting.place);
          }}
          onCancel={closeAdjuster}
        />
      )}
    </div>
  );
}
