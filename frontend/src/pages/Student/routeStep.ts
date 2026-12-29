/**
 * pages/Student/routeStep.ts — el paso de la ruta que practica la sesión (spec 008 FR-135)
 * Comparte la queryKey ["course-map", courseId] con el mapa y el cajón del curso.
 */

import { useQuery } from "@tanstack/react-query";
import { studentApi, type RouteStep } from "../../api/student";

/** Cursos con ruta (api/ruta.py ROUTE_COURSES): 10.° y 11.°. */
const ROUTE_COURSES = new Set(["trigonometria", "precalculo_calculo", "estadistica_10", "estadistica_11"]);
export const isRouteCourse = (courseId: string) => ROUTE_COURSES.has(courseId);

/** El paso de la ruta que practica la sesión: el subtema de su tema. */
export function findRouteStep(
  route: RouteStep[] | undefined,
  topic: string | null,
  subtopic: string | null,
): RouteStep | null {
  if (!route || !subtopic) return null;
  return (
    route.find((s) => s.kind === "subtopic" && s.subtopic === subtopic && (!topic || s.topic === topic)) ??
    null
  );
}

/** El siguiente paso que se puede abrir después de `step`, en el orden de la ruta. */
export function nextOpenStep(route: RouteStep[], step: RouteStep): RouteStep | null {
  const i = route.findIndex((s) => s.step_id === step.step_id);
  if (i < 0) return null;
  return route.slice(i + 1).find((s) => s.state !== "completed" && s.state !== "blocked") ?? null;
}

export function useRouteStep(courseId: string | null, topic: string | null, subtopic: string | null) {
  const { data } = useQuery({
    queryKey: ["course-map", courseId],
    queryFn: () => studentApi.courseMap(courseId ?? ""),
    enabled: !!courseId && !!subtopic,
  });
  const route = data?.route ?? [];
  return { route, step: findRouteStep(route, topic, subtopic) };
}
