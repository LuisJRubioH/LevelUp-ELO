/**
 * Motor de respuestas compartido por los bloques de la arquitectura de 11 bloques. Vive aparte de
 * LessonBlocks.tsx para que ese archivo solo exporte componentes (fast refresh).
 */
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { studentApi } from "../../../../api/student";
import type { GraphSpec } from "../../../../components/Graph/InteractiveGraph";

export type ItemOption = { id: string; text?: string; latex?: string };
export type LessonItem = {
  id: string;
  kind: "numeric" | "text_exact" | "single_select" | "multi_select" | "graph";
  prompt: string;
  expr?: string;
  options?: ItemOption[];
  hints?: { n1: string; n2: string; n3: string };
  tipo?: string;
  confidence?: string;
  /** Spec 003 G1: what is drawn and what moves; the server keeps the keys (FR-073). */
  graph?: GraphSpec;
};

type Restored = Record<string, { selected_option: string; is_expected: boolean | null }>;

export function useLessonItems(
  courseId: string,
  nodeId: string,
  restored: Restored,
  storedOutcome: "gain" | "flat" | null = null,
) {
  const [answers, setAnswers] = useState<Record<string, string>>(() =>
    Object.fromEntries(Object.entries(restored).map(([id, r]) => [id, r.selected_option])),
  );
  const [correct, setCorrect] = useState<Record<string, boolean>>(() =>
    Object.fromEntries(
      Object.entries(restored).map(([id, r]) => [id, Boolean(r.is_expected)]),
    ),
  );
  const [feedback, setFeedback] = useState<Record<string, string>>({});
  const [attempts, setAttempts] = useState<Record<string, number>>(() =>
    Object.fromEntries(Object.entries(restored).map(([id]) => [id, 1])),
  );
  const [hintLevel, setHintLevel] = useState<Record<string, number>>({});
  // Spec 003 L4: the post-diagnostic outcome is the server's, not computed here.
  const [outcome, setOutcome] = useState(storedOutcome);

  const mutation = useMutation({
    mutationFn: ({ id, option }: { id: string; option: string }) =>
      studentApi.lessonInteraction(courseId, nodeId, id, option),
    onSuccess: (r) => {
      setAnswers((c) => ({ ...c, [r.interaction_id]: r.selected_option }));
      setCorrect((c) => ({ ...c, [r.interaction_id]: Boolean(r.is_expected) }));
      setFeedback((c) => ({ ...c, [r.interaction_id]: r.feedback_key }));
      setAttempts((c) => ({ ...c, [r.interaction_id]: (c[r.interaction_id] ?? 0) + 1 }));
      if (r.outcome) setOutcome(r.outcome);
    },
  });

  const fullId = (itemId: string) => `${nodeId}-${itemId}`;

  return {
    fullId,
    pending: mutation.isPending,
    outcome,
    answerOf: (itemId: string) => answers[fullId(itemId)],
    isCorrect: (itemId: string) => Boolean(correct[fullId(itemId)]),
    feedbackKey: (itemId: string) => feedback[fullId(itemId)],
    attemptsOf: (itemId: string) => attempts[fullId(itemId)] ?? 0,
    answered: (itemId: string) => Boolean(answers[fullId(itemId)]),
    hintLevelOf: (itemId: string) => hintLevel[itemId] ?? 0,
    revealHint: (itemId: string) =>
      setHintLevel((c) => ({ ...c, [itemId]: Math.min(3, (c[itemId] ?? 0) + 1) })),
    submit: (itemId: string, option: string) =>
      mutation.mutate({ id: fullId(itemId), option }),
  };
}

export type ItemEngine = ReturnType<typeof useLessonItems>;
