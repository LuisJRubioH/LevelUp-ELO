/**
 * pages/Admin/Records.tsx
 * =======================
 * Spec 006 AC (FR-102): the admin's records («actas»). Every test not archived, with its teacher;
 * each record comes as a PDF to sign or an Excel sheet, and — unlike the teacher's — carries each
 * student's identification beside the name (spec 009 FR-013: only the admin sees it).
 */

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { adminApi } from "../../api/teacher";
import type { RecordFormat } from "../../api/teacher";
import { Button } from "../../components/ui/Button";

export function AdminRecords() {
  const [filter, setFilter] = useState("");
  const [error, setError] = useState<string | null>(null);
  const { data, isLoading } = useQuery({
    queryKey: ["admin-exam-templates"],
    queryFn: adminApi.examTemplates,
  });

  const needle = filter.trim().toLowerCase();
  const templates = (data?.templates ?? []).filter(
    (t) =>
      !needle ||
      t.title.toLowerCase().includes(needle) ||
      (t.teacher ?? "").toLowerCase().includes(needle) ||
      t.course_id.toLowerCase().includes(needle),
  );

  const download = (id: number, format: RecordFormat) => {
    setError(null);
    adminApi
      .downloadRecord(id, format)
      .catch((e) => setError(e instanceof Error ? e.message : "No se pudo descargar el acta."));
  };

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-5">
      <header className="space-y-1">
        <h2 className="text-xl font-bold text-slate-100">Actas</h2>
        <p className="text-xs text-slate-400">
          El acta de cada prueba, por institución y grado, con la identificación de cada estudiante.
          Si alguna clasificación sigue provisional, el acta sale marcada como borrador.
        </p>
      </header>
      <input
        type="search"
        aria-label="Buscar prueba"
        placeholder="Buscar por prueba, docente o curso"
        value={filter}
        onChange={(e) => setFilter(e.target.value)}
        className="bg-slate-800 border border-slate-600 rounded-lg px-3 py-1.5 text-sm text-slate-200 w-full sm:w-80"
      />
      {error && (
        <p role="alert" className="text-xs text-red-400">
          {error}
        </p>
      )}
      {isLoading ? (
        <p className="text-slate-400 animate-pulse">Cargando…</p>
      ) : templates.length === 0 ? (
        <p className="text-sm text-slate-400">No hay pruebas.</p>
      ) : (
        <ul className="divide-y divide-slate-800" aria-label="Pruebas">
          {templates.map((t, i) => (
            <motion.li
              key={t.id}
              initial={{ opacity: 0, x: -6 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: Math.min(i, 10) * 0.02 }}
              className="flex flex-wrap items-center gap-3 py-3"
            >
              <div className="min-w-0 flex-1">
                <div className="text-sm font-medium text-slate-100">{t.title}</div>
                <div className="text-xs text-slate-500">
                  {t.course_id} · {t.teacher ?? "—"} · {String(t.created_at).slice(0, 10)}
                </div>
              </div>
              <Button size="sm" variant="secondary" onClick={() => download(t.id, "pdf")}>
                Acta PDF
              </Button>
              <Button size="sm" variant="secondary" onClick={() => download(t.id, "xlsx")}>
                Acta Excel
              </Button>
            </motion.li>
          ))}
        </ul>
      )}
    </div>
  );
}
