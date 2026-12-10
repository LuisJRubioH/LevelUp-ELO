/** Las respuestas que una lección ya tenía: solo las acertadas vuelven a la pantalla. */
export type AnswerMap = Record<string, string>;
export type FeedbackMap = Record<string, string>;

type RestoredResponse = {
  is_expected: boolean | null;
  selected_option: string;
};

export function restoredAnswers(responses: Record<string, RestoredResponse>): AnswerMap {
  return Object.fromEntries(
    Object.entries(responses)
      .filter(([, response]) => response.is_expected)
      .map(([id, response]) => [id, response.selected_option]),
  );
}
