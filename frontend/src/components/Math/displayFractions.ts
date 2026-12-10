/**
 * Fractions in an answer option drawn at display size (QA 2026-12-09 #14).
 *
 * An option is one short line, so an inline `\frac` shrinks numerator and denominator
 * to script size and the fraction is hard to read on a phone. `\dfrac` keeps them at
 * text size. `\dfrac` and `\tfrac` are left as written; the bank is not touched.
 */
export function displayFractions(text: string): string {
  return text.replace(/\\frac(?![a-zA-Z])/g, "\\dfrac");
}
