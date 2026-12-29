/**
 * pages/Student/Courses.tsx
 * ==========================
 * Catálogo de cursos: explorar + practicar, gestionar matrículas, acceso por código.
 *
 * Spec 008 FR-160 (entrega VA, boceto aprobado por la docente): una materia con ruta (10.° y 11.°)
 * tiene un solo botón principal, «Continuar mi ruta» («Empezar mi ruta» antes del diagnóstico), y
 * «Practicar libre» como enlace al lado; la pantalla se llama «Materias» y sus pestañas, «Mis
 * materias», «Explorar» y «Código».
 */

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { studentApi, type Course } from "../../api/student";
import { Button } from "../../components/ui/Button";
import { CoursesSkeleton } from "../../components/ui/Skeleton";
import { CourseBanner } from "../../components/CourseCard/CourseBanner";
import { PageHeader } from "../../components/ui/PageHeader";
import { useAuthStore } from "../../stores/authStore";
import "./StudentContent.css";
import { Icon } from "../../components/ui/Icon";
import { usePracticeStore } from "../../stores/practiceStore";
import { isRouteCourse } from "./routeStep";

// «Álgebra» junto a «Aritmética», no al final, y «6°» antes de «10°» (QA 11 dic, estudiante con
// los 51 cursos): el servidor ordena por el texto tal cual.
const collator = new Intl.Collator("es", { numeric: true, sensitivity: "base" });
const byBlockThenName = (a: Course, b: Course) =>
  collator.compare(a.block, b.block) || collator.compare(a.name, b.name);

export function Courses() {
  const { t } = useTranslation();
  const qc = useQueryClient();
  const navigate = useNavigate();
  // Spec 001 FR-028y: con matrículas, la pantalla abre en «Mis matrículas» (allí están las materias
  // de su grupo); sin ninguna, en «Explorar». Una pestaña elegida a mano manda.
  const [chosenTab, setTab] = useState<"explore" | "enrolled" | "code" | null>(null);
  const [inviteCode, setInviteCode] = useState("");
  const [codeMsg, setCodeMsg] = useState("");
  const [codeOk, setCodeOk] = useState(false);
  const [confirmLeave, setConfirmLeave] = useState<string | null>(null);
  // Spec 001 FR-028o: a semillero student without a grade has no catalogue. No grade is ever
  // assigned here; their enrolments stay listed.
  const user = useAuthStore((s) => s.user);
  const needsGrade = user?.education_level === "semillero" && !user?.grade;

  const { data: courses = [], isLoading } = useQuery({
    queryKey: ["courses"],
    queryFn: () => studentApi.courses(),
  });

  // Spec 001 FR-028w: a refused enrolment says why, with the server's message.
  const [enrollError, setEnrollError] = useState<string | null>(null);
  const enrollMutation = useMutation({
    mutationFn: (courseId: string) => studentApi.enroll(courseId),
    onMutate: () => setEnrollError(null),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["courses"] }),
    onError: (err: Error) => setEnrollError(err.message),
  });

  const unenrollMutation = useMutation({
    mutationFn: (courseId: string) => studentApi.unenroll(courseId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["courses"] }),
  });

  const codeMutation = useMutation({
    mutationFn: (code: string) => studentApi.enrollByCode(code),
    onSuccess: (data) => {
      // Spec 001 FR-053: the course by its name, not its code.
      const name = courses.find((c) => c.id === data.course_id)?.name ?? data.course_id;
      setCodeMsg(t("courses.codeActivated", { course: name }));
      setCodeOk(true);
      qc.invalidateQueries({ queryKey: ["courses"] });
      setInviteCode("");
    },
    onError: (err: Error) => {
      setCodeMsg(err.message);
      setCodeOk(false);
    },
  });

  const handlePractice = (courseId: string) => {
    // Entrar a la materia: gating de diagnóstico → bifurcación Practicar/Mapa.
    navigate(`/student/course/${courseId}`);
  };
  // Spec 008 FR-160: la ruta se abre por la entrada de la materia, que pide el diagnóstico si falta
  // y, hecho, abre la ruta (FR-138).
  const startSession = usePracticeStore((s) => s.startSession);
  const openRoute = (c: Course) => handlePractice(c.id);
  const practiceFree = (courseId: string) => {
    startSession(courseId);
    navigate("/student");
  };
  /** El botón principal de una materia matriculada y, en una con ruta, «Practicar libre». */
  const enrolledActions = (c: Course) =>
    isRouteCourse(c.id) ? (
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
        <Button size="sm" onClick={() => openRoute(c)}>
          {c.diagnostic_done ? t("courses.continueRoute") : t("courses.startRoute")}
        </Button>
        {c.diagnostic_done && (
          <button
            type="button"
            className="min-h-11 px-1 text-sm font-semibold"
            style={{ color: "var(--accent-2)" }}
            onClick={() => practiceFree(c.id)}
          >
            {t("courses.practiceFree")}
          </button>
        )}
      </div>
    ) : (
      <div className="flex items-center gap-2">
        <Button size="sm" onClick={() => handlePractice(c.id)}>
          {t("courses.practice")}
        </Button>
        {c.diagnostic_done && c.block !== "Concursos" && (
          <Button variant="ghost" size="sm" onClick={() => navigate(`/student/course/${c.id}/map`)}>
            <Icon name="map" size={18} />
            Mapa
          </Button>
        )}
      </div>
    );

  const tabs = [
    { id: "enrolled" as const, label: t("courses.tabEnrolled") },
    { id: "explore" as const, label: t("courses.tabExplore") },
    { id: "code" as const, label: t("courses.tabCode") },
  ];

  const enrolled = courses.filter((c) => c.enrolled);
  const tab = chosenTab ?? (enrolled.length > 0 ? "enrolled" : "explore");
  // Explorar offers the catalogue only; an invited course lives under Mis matrículas (FR-028l).
  const catalogue = courses.filter((c) => c.in_catalogue !== false);
  const displayed: Course[] = [...(tab === "enrolled" ? enrolled : catalogue)].sort(
    byBlockThenName,
  );

  return (
    <div className="sp-page-wide">
      <PageHeader
        eyebrow={t("courses.eyebrow")}
        title={t("courses.title")}
        subtitle={enrolled.some((c) => isRouteCourse(c.id)) ? t("courses.introRoute") : t("courses.intro")}
      />

      {/* Tabs */}
      <div className="view-tabs">
        {tabs.map((t) => (
          <button
            key={t.id}
            onClick={() => { setTab(t.id); setCodeMsg(""); }}
            className={tab === t.id ? "on" : ""}
          >
            {t.label}
            {t.id === "enrolled" && enrolled.length > 0 && (
              <span className="ml-1.5 text-xs opacity-70 hidden sm:inline">({enrolled.length})</span>
            )}
          </button>
        ))}
      </div>

      {needsGrade && (
        <p
          role="status"
          className="sp-card text-sm mb-4"
          style={{ borderLeft: "3px solid var(--color-partial)", color: "var(--text)" }}
        >
          {t("courses.gradeRequired")}
        </p>
      )}

      {/* Código de acceso */}
      {tab === "code" && (
        <div className="sp-card space-y-4">
          <p className="sp-dim text-sm">{t("courses.codeIntro")}</p>
          <div className="flex gap-3">
            {/* Spec 001 FR-028q: with or without the hyphen; the API ignores case, spaces and
                hyphens and answers each refusal with its own message (FR-028r). */}
            <input
              type="text"
              value={inviteCode}
              onChange={(e) => setInviteCode(e.target.value.trim().toUpperCase())}
              placeholder={t("courses.codePlaceholder")}
              aria-label={t("courses.enrollByCode")}
              autoComplete="off"
              autoCapitalize="characters"
              spellCheck={false}
              className="flex-1 bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-slate-100 focus:outline-none focus:border-violet-500"
            />
            <Button
              onClick={() => codeMutation.mutate(inviteCode)}
              loading={codeMutation.isPending}
              disabled={!inviteCode}
            >
              {t("courses.accessButton")}
            </Button>
          </div>
          {codeMsg && (
            <p className={`flex items-center gap-2 text-sm ${codeOk ? "text-green-400" : "text-red-400"}`}>
              <Icon name={codeOk ? "check" : "x"} size={18} />
              {codeMsg}
            </p>
          )}
        </div>
      )}

      {/* Lista de cursos */}
      {tab !== "code" && (
        <>
          {tab === "explore" && (
            <p className="sp-dim text-sm mb-4">{t("courses.exploreIntro")}</p>
          )}
          {tab === "explore" && enrollError && (
            <p role="alert" className="text-sm mb-4" style={{ color: "var(--color-wrong)" }}>
              {enrollError}
            </p>
          )}

          {isLoading ? (
            <CoursesSkeleton />
          ) : displayed.length === 0 ? (
            needsGrade && tab === "explore" ? null : (
              <div className="sp-card sp-empty-text text-center py-12">
                {tab === "enrolled" ? t("courses.noEnrolled") : t("courses.noAvailable")}
              </div>
            )
          ) : (
            <div className="grid gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
              {displayed.map((c) => (
                <article
                  key={c.id}
                  className="sp-card group flex flex-col overflow-hidden transition-transform duration-200 hover:-translate-y-0.5"
                  style={{ padding: 0 }}
                >
                  <CourseBanner courseName={c.name} />
                  <div className="flex flex-col gap-3 px-4 pt-3 pb-4">
                    <div>
                      <h3
                        className="leading-snug"
                        style={{ color: "var(--text)", margin: 0, fontSize: 16, fontWeight: 600 }}
                      >
                        {c.name}
                      </h3>
                      <p className="sp-mute text-xs mt-1">
                        {c.block}
                      </p>
                      {c.in_catalogue === false && (
                        <p className="text-xs mt-1" style={{ color: "var(--color-partial)" }}>
                          {t("courses.byInvitation")}
                        </p>
                      )}
                    </div>

                    {tab === "explore" && (
                      <div className="flex items-center justify-between gap-2 pt-1">
                        {c.enrolled ? (
                          isRouteCourse(c.id) ? (
                            enrolledActions(c)
                          ) : (
                            <Button
                              size="sm"
                              onClick={() => handlePractice(c.id)}
                              className="w-full"
                            >
                              {t("courses.practice")}
                            </Button>
                          )
                        ) : c.enrollable ? (
                          <Button
                            size="sm"
                            onClick={() => enrollMutation.mutate(c.id)}
                            // Spec 001 FR-053: only the button pressed waits.
                            loading={enrollMutation.isPending && enrollMutation.variables === c.id}
                            className="w-full"
                          >
                            {t("courses.enroll")}
                          </Button>
                        ) : (
                          // Spec 001 FR-028v/w: no teacher of the student's group reviews it.
                          <div className="flex w-full items-center justify-between gap-2">
                            <span className="text-xs" style={{ color: "var(--color-partial)" }}>
                              {t("courses.needsInvitation")}
                            </span>
                            <Button variant="ghost" size="sm" onClick={() => setTab("code")}>
                              {t("courses.useCode")}
                            </Button>
                          </div>
                        )}
                      </div>
                    )}

                    {tab === "enrolled" && (
                      <div className="flex items-center justify-between gap-2 pt-1">
                        {enrolledActions(c)}
                        {/* Spec 001 FR-028z: la materia de su grupo no se deja desde aquí (la
                            quitaría del grupo del docente); otra se deja tras confirmarlo. */}
                        {!c.group_id && confirmLeave !== c.id && (
                          <Button variant="ghost" size="sm" onClick={() => setConfirmLeave(c.id)}>
                            {t("courses.unenroll")}
                          </Button>
                        )}
                      </div>
                    )}
                    {tab === "enrolled" && !c.group_id && confirmLeave === c.id && (
                      <div className="flex flex-col gap-2" role="group" aria-label={t("courses.unenrollAsk", { course: c.name })}>
                        <p className="text-xs" style={{ color: "var(--color-partial)" }}>
                          {t("courses.unenrollAsk", { course: c.name })}
                        </p>
                        <div className="flex gap-2">
                          <Button
                            variant="secondary"
                            size="sm"
                            onClick={() =>
                              unenrollMutation.mutate(c.id, { onSettled: () => setConfirmLeave(null) })
                            }
                            loading={unenrollMutation.isPending && unenrollMutation.variables === c.id}
                          >
                            {t("courses.unenrollYes")}
                          </Button>
                          <Button variant="ghost" size="sm" onClick={() => setConfirmLeave(null)}>
                            {t("courses.unenrollNo")}
                          </Button>
                        </div>
                      </div>
                    )}
                  </div>
                </article>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
