/**
 * components/Ficha/FichaReview.tsx — «Repasa la ficha» tras una respuesta fallada
 * (spec 008 FR-088)
 * ===========================================================================
 * Se abre en línea, dentro de la práctica, para no perder la sesión. Con `key` = id del ítem
 * se cierra sola al pasar a la siguiente pregunta.
 */

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi, type FichaRef } from "../../api/student";
import { Button } from "../ui/Button";
import { FichaView } from "./FichaView";

export function FichaReview({ courseId, ficha }: { courseId: string; ficha: FichaRef }) {
  const { t } = useTranslation();
  const [open, setOpen] = useState(false);
  const { data, isLoading, isError } = useQuery({
    queryKey: ["ficha", courseId, ficha.id],
    queryFn: () => studentApi.ficha(courseId, ficha.id),
    enabled: open,
    staleTime: Infinity,
  });
  return (
    <div className="space-y-3">
      <Button
        variant="secondary"
        size="sm"
        className="w-full whitespace-normal text-center"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
      >
        {open ? t("ficha.hide") : t("ficha.review", { title: ficha.title })}
      </Button>
      {open && isLoading && <p className="text-sm text-slate-400">{t("ficha.loading")}</p>}
      {open && isError && <p className="text-sm text-slate-400">{t("ficha.errorTitle")}</p>}
      {open && data && <FichaView ficha={data} compact />}
    </div>
  );
}
