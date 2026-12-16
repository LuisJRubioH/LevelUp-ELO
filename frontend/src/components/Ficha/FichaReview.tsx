/**
 * components/Ficha/FichaReview.tsx — «Repasa la ficha» tras una respuesta fallada
 * (spec 008 FR-088)
 * ===========================================================================
 * Se abre en línea, dentro de la práctica, para no perder la sesión. El botón que la abre lo
 * pone la práctica, junto a la ayuda de KatIA; aquí va solo la ficha abierta.
 */

import { useQuery } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi, type FichaRef } from "../../api/student";
import { FichaView } from "./FichaView";

export function FichaReview({ courseId, ficha }: { courseId: string; ficha: FichaRef }) {
  const { t } = useTranslation();
  const { data, isLoading, isError } = useQuery({
    queryKey: ["ficha", courseId, ficha.id],
    queryFn: () => studentApi.ficha(courseId, ficha.id),
    staleTime: Infinity,
  });
  if (isLoading) return <p className="text-sm text-slate-400">{t("ficha.loading")}</p>;
  if (isError || !data) return <p className="text-sm text-slate-400">{t("ficha.errorTitle")}</p>;
  return <FichaView ficha={data} compact />;
}
