/**
 * pages/Admin/Items.tsx
 * =====================
 * Spec 008 IM (FR-050 … FR-055): the olympiad's unseen questions. The admin picks the committee's
 * JSON file and the images it names, reviews each question's result — new, already imported, or
 * the error to fix in the file — and imports only a file with no error. Every question goes to the
 * olympiad course of its grade, reserved: only a teacher's test shows it. Below, the imported
 * questions, each one retirable if it carries a mistake.
 */

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { adminApi, type ItemImportResult } from "../../api/teacher";
import { resolveImageUrl } from "../../api/client";
import { MathText } from "../../components/Math/MathContent";
import { Button } from "../../components/ui/Button";

const EXAMPLE = `{
  "items": [
    {
      "grade": 8,
      "topic": "Ecuaciones lineales",
      "subtopic": "Despeje",
      "content": "Si $2x + 3 = 11$, ¿cuánto vale $x$?",
      "options": ["3", "4", "5", "7"],
      "correct_option": "4",
      "difficulty": 1250,
      "image": "figura-8-01.png"
    }
  ]
}`;

const RESULT_LABEL = { create: "Nueva", exists: "Ya importada", error: "Error" } as const;
const RESULT_CLASS = {
  create: "text-emerald-400",
  exists: "text-slate-400",
  error: "text-red-400",
} as const;

function Review({ result }: { result: ItemImportResult }) {
  const [onlyErrors, setOnlyErrors] = useState(result.counts.error > 0);
  const rows = onlyErrors ? result.rows.filter((r) => r.result === "error") : result.rows;
  return (
    <section aria-label="Revisión" className="space-y-3">
      <div className="flex flex-wrap items-baseline gap-4 text-sm" role="status">
        <span className="text-emerald-400 font-semibold tabular-nums">
          {result.counts.create} nuevas
        </span>
        <span className="text-slate-400 tabular-nums">{result.counts.exists} ya importadas</span>
        <span className="text-red-400 font-semibold tabular-nums">
          {result.counts.error} con error
        </span>
        {result.counts.error > 0 && (
          <label className="text-xs text-slate-400 flex items-center gap-1.5">
            <input
              type="checkbox"
              checked={onlyErrors}
              onChange={(e) => setOnlyErrors(e.target.checked)}
            />
            Solo los errores
          </label>
        )}
      </div>
      {result.unused_images.length > 0 && (
        <p className="text-xs text-amber-400">
          Imágenes que ninguna pregunta nombra: {result.unused_images.join(", ")}
        </p>
      )}
      <div className="max-h-96 overflow-y-auto border border-slate-800 rounded-lg">
        <table className="w-full text-xs">
          <thead className="text-slate-500 sticky top-0 bg-slate-900">
            <tr>
              <th className="text-left px-2 py-1.5">#</th>
              <th className="text-left px-2 py-1.5">Resultado</th>
              <th className="text-left px-2 py-1.5">Materia</th>
              <th className="text-left px-2 py-1.5">Tema</th>
              <th className="text-left px-2 py-1.5">Detalle</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.index} className="border-t border-slate-800 align-top">
                <td className="px-2 py-1.5 tabular-nums text-slate-500">{r.index}</td>
                <td className={`px-2 py-1.5 font-medium ${RESULT_CLASS[r.result]}`}>
                  {RESULT_LABEL[r.result]}
                </td>
                <td className="px-2 py-1.5 text-slate-300">{r.course ?? "—"}</td>
                <td className="px-2 py-1.5 text-slate-300">{r.topic ?? "—"}</td>
                <td className="px-2 py-1.5 text-slate-400">{r.message ?? r.id}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function Imported() {
  const queryClient = useQueryClient();
  const [course, setCourse] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["admin-imported-items"],
    queryFn: adminApi.importedItems,
  });
  const toggle = useMutation({
    mutationFn: ({ id, retired }: { id: string; retired: boolean }) =>
      adminApi.setImportedItemRetired(id, retired),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-imported-items"] }),
  });

  const items = data?.items ?? [];
  const courses = [...new Set(items.map((i) => i.course))].sort();
  const shown = course ? items.filter((i) => i.course === course) : items;

  return (
    <section aria-label="Preguntas importadas" className="space-y-3">
      <div className="flex flex-wrap items-center gap-3">
        <h3 className="text-sm font-semibold text-slate-200">Importadas ({items.length})</h3>
        {courses.length > 1 && (
          <select
            aria-label="Curso"
            value={course}
            onChange={(e) => setCourse(e.target.value)}
            className="bg-slate-800 border border-slate-600 rounded-lg px-2 py-1 text-xs text-slate-200"
          >
            <option value="">Todos los cursos</option>
            {courses.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        )}
      </div>
      {isLoading ? (
        <p className="text-slate-400 animate-pulse text-sm">Cargando…</p>
      ) : shown.length === 0 ? (
        <p className="text-sm text-slate-400">Todavía no hay preguntas importadas.</p>
      ) : (
        <ul className="divide-y divide-slate-800">
          {shown.map((item) => (
            <li
              key={item.id}
              className={`flex flex-wrap gap-3 py-3 ${item.retired ? "opacity-50" : ""}`}
            >
              <div className="min-w-0 flex-1 space-y-1">
                <div className="text-xs text-slate-500">
                  {item.course} · {item.topic} · dificultad {item.difficulty} ·{" "}
                  <span className="font-mono">{item.id}</span>
                  {item.retired && " · retirada"}
                </div>
                <div className="text-sm text-slate-200">
                  <MathText text={item.content} />
                </div>
              </div>
              {item.image_url && (
                <img
                  src={resolveImageUrl(item.image_url)}
                  alt=""
                  loading="lazy"
                  className="h-16 w-auto rounded border border-slate-700 bg-white"
                />
              )}
              <Button
                size="sm"
                variant="secondary"
                disabled={toggle.isPending}
                onClick={() => toggle.mutate({ id: item.id, retired: !item.retired })}
              >
                {item.retired ? "Volver a servir" : "Retirar"}
              </Button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function AdminItems() {
  const queryClient = useQueryClient();
  const [file, setFile] = useState<File | null>(null);
  const [images, setImages] = useState<File[]>([]);
  const [result, setResult] = useState<ItemImportResult | null>(null);
  const [stored, setStored] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const send = useMutation({
    mutationFn: (apply: boolean) => adminApi.importItems(file as File, images, apply),
    onMutate: () => {
      setError(null);
      setStored(null);
    },
    onSuccess: (body, apply) => {
      setResult(body);
      if (apply) {
        setStored(body.stored ?? 0);
        queryClient.invalidateQueries({ queryKey: ["admin-imported-items"] });
      }
    },
    onError: (e) => setError(e instanceof Error ? e.message : "No se pudo leer el archivo."),
  });

  const canImport = !!result && result.counts.error === 0 && result.counts.create > 0;

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-6">
      <header className="space-y-1">
        <h2 className="text-xl font-bold text-slate-100">Preguntas inéditas</h2>
        <p className="text-xs text-slate-400">
          Las preguntas del comité de la olimpiada, en un archivo JSON con sus imágenes. Cada una va
          al curso «Olimpiada» de su grado, reservada: solo la ve quien presenta una prueba que la
          incluya — nunca la práctica, el diagnóstico ni la Liga.
        </p>
      </header>

      <section aria-label="Archivo" className="space-y-3">
        <div className="flex flex-wrap gap-4">
          <label className="text-xs text-slate-300 space-y-1">
            <span className="block">Archivo de preguntas (.json)</span>
            <input
              type="file"
              accept=".json,application/json"
              onChange={(e) => {
                setFile(e.target.files?.[0] ?? null);
                setResult(null);
                setStored(null);
              }}
              className="text-xs text-slate-300"
            />
          </label>
          <label className="text-xs text-slate-300 space-y-1">
            <span className="block">Imágenes (opcional: PNG, JPG, WebP o GIF)</span>
            <input
              type="file"
              multiple
              accept="image/png,image/jpeg,image/webp,image/gif"
              onChange={(e) => {
                setImages(Array.from(e.target.files ?? []));
                setResult(null);
                setStored(null);
              }}
              className="text-xs text-slate-300"
            />
          </label>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button
            size="sm"
            variant="secondary"
            disabled={!file || send.isPending}
            onClick={() => send.mutate(false)}
          >
            Revisar
          </Button>
          <Button size="sm" disabled={!canImport || send.isPending} onClick={() => send.mutate(true)}>
            {result && result.counts.create > 0
              ? `Importar ${result.counts.create} ${result.counts.create === 1 ? "pregunta" : "preguntas"}`
              : "Importar"}
          </Button>
        </div>
        {result && result.counts.error > 0 && (
          <p className="text-xs text-amber-400">
            Corrige los errores en el archivo y vuelve a revisarlo: no se importa nada mientras haya
            alguno.
          </p>
        )}
        {error && (
          <p role="alert" className="text-xs text-red-400">
            {error}
          </p>
        )}
        {stored !== null && (
          <motion.p
            role="status"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="text-sm text-emerald-400 font-semibold"
          >
            {stored === 1 ? "Se importó 1 pregunta." : `Se importaron ${stored} preguntas.`}
          </motion.p>
        )}
      </section>

      {result && <Review key={JSON.stringify(result.counts)} result={result} />}

      <details className="text-xs text-slate-400">
        <summary className="cursor-pointer text-slate-300">Formato del archivo</summary>
        <div className="mt-2 space-y-2">
          <p>
            Una lista de preguntas, o un objeto con la lista en «items». Cada pregunta lleva su
            grado (6 a 11), tema, enunciado (las fórmulas entre $…$), de 2 a 6 opciones, la
            respuesta correcta escrita igual que una de ellas y la dificultad en la escala de la
            plataforma (un entero de 400 a 2000; como referencia, 800 es fácil, 1200 media y 1600 difícil). El subtema y
            la imagen son opcionales; la imagen se nombra por su archivo y se envía junto al JSON.
          </p>
          <pre className="bg-slate-900 border border-slate-800 rounded-lg p-3 overflow-x-auto text-slate-300">
            {EXAMPLE}
          </pre>
        </div>
      </details>

      <Imported />
    </div>
  );
}
