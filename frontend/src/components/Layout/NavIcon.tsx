/**
 * components/Layout/NavIcon.tsx — Íconos de la navegación (spec 008 FR-152; consola docente, spec 006 FR-144)
 * =====================================================================================
 * Un solo juego de íconos de línea (trazo de 1,8 sobre 24) en lugar de emojis, que cada teléfono
 * dibuja distinto y que no toman el color del texto. Heredan `currentColor`, así el ícono de la
 * sección actual va en el violeta de la marca y los demás en el gris del menú.
 */

export type NavIconName =
  | "practice" | "courses" | "progress" | "league" | "exams" | "katia" | "map"
  | "dashboard" | "groups" | "procedures" | "export";

const PATHS: Record<NavIconName, string[]> = {
  practice: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z", "M12 12h.01"],
  courses: ["M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5Z", "M13 4h5.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H13Z"],
  progress: ["M4 20V10", "M10 20V4", "M16 20v-7", "M3 20h18"],
  league: ["M8 4h8v5a4 4 0 0 1-8 0Z", "M8 6H5a3 3 0 0 0 3 4", "M16 6h3a3 3 0 0 1-3 4", "M12 13v4", "M8 20h8"],
  exams: ["M9 4h6v3H9Z", "M7 5.5H6A1.5 1.5 0 0 0 4.5 7v12A1.5 1.5 0 0 0 6 20.5h12a1.5 1.5 0 0 0 1.5-1.5V7A1.5 1.5 0 0 0 18 5.5h-1", "M8.5 12.5l2 2 4-4"],
  katia: ["M5 6.5A2.5 2.5 0 0 1 7.5 4h9A2.5 2.5 0 0 1 19 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4 4v-4h0A2 2 0 0 1 5 14Z"],
  map: ["M9 4 4 6v14l5-2 6 2 5-2V4l-5 2Z", "M9 4v14", "M15 6v14"],
  dashboard: ["M4 4h7v7H4Z", "M13 4h7v4h-7Z", "M13 10h7v10h-7Z", "M4 13h7v7H4Z"],
  groups: ["M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Z", "M3 20a6 6 0 0 1 12 0", "M16 4.5a3.5 3.5 0 0 1 0 6.5", "M18 14a6 6 0 0 1 3 6"],
  procedures: ["M14 4H7a1.5 1.5 0 0 0-1.5 1.5v13A1.5 1.5 0 0 0 7 20h10a1.5 1.5 0 0 0 1.5-1.5V8.5Z", "M14 4v4.5h4.5", "M9 13h6", "M9 16.5h4"],
  export: ["M12 4v11", "M7.5 10.5 12 15l4.5-4.5", "M5 19.5h14"],
};

export function NavIcon({ name }: { name: NavIconName }) {
  return (
    <svg
      className="nav-svg"
      viewBox="0 0 24 24"
      width="20"
      height="20"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {PATHS[name].map((d) => (
        <path key={d} d={d} />
      ))}
    </svg>
  );
}
