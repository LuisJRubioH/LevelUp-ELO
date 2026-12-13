import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import LanguageDetector from "i18next-browser-languagedetector";
import es from "./locales/es";
import en from "./locales/en";

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources: {
      es: { translation: es },
      en: { translation: en },
    },
    fallbackLng: "es",
    supportedLngs: ["es", "en"],
    interpolation: {
      escapeValue: false,
    },
    // Sin idioma guardado, español: el contenido (lecciones, fichas, preguntas) solo
    // existe en español, y un celular en inglés mostraba la barra inferior en inglés
    // sobre una lección en español. El botón ES/EN del menú sigue cambiándolo.
    detection: {
      order: ["localStorage"],
      caches: ["localStorage"],
      lookupLocalStorage: "levelup-lang",
    },
  });

export default i18n;
