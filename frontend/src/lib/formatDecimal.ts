import i18n from "../i18n";

/**
 * A decimal in the reader's language: "17,4" in Spanish, "17.4" in English.
 * `toFixed` always writes a point, which reads as a thousands separator in Colombia.
 */
export function formatDecimal(value: number, digits = 1): string {
  const locale = i18n.language?.startsWith("en") ? "en-US" : "es-CO";
  return value.toLocaleString(locale, {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}
