/**
 * components/ui/Icon.tsx — El juego de íconos de línea de Oulad (spec 008 FR-152, FR-157)
 * ===================================================================================
 * Un solo juego (trazo de 1,8 sobre 24) en lugar de emojis, que cada teléfono dibuja distinto y
 * que no toman el color del texto. Heredan `currentColor`. Decorativos por defecto (aria-hidden);
 * con `label` se anuncian como imagen.
 */

export type IconName =
  | "practice" | "courses" | "progress" | "league" | "exams" | "katia" | "map"
  | "dashboard" | "groups" | "procedures" | "export"
  | "sun" | "moon" | "globe" | "check" | "x" | "alert" | "search" | "flame" | "bolt"
  | "send" | "camera" | "image" | "refresh" | "sparkle" | "key" | "pen" | "compass"
  | "help" | "pause" | "handshake" | "medal" | "crown" | "student" | "file" | "chart"
  | "book" | "link" | "steps" | "trophy"
  | "lock" | "user" | "mail" | "badge" | "shield" | "target" | "sprout" | "back"
  | "bank" | "plus" | "crop" | "trash";

const P: Record<IconName, string[]> = {
  practice: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z", "M12 12h.01"],
  courses: ["M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5Z", "M13 4h5.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H13Z"],
  progress: ["M4 20V10", "M10 20V4", "M16 20v-7", "M3 20h18"],
  league: ["M8 4h8v5a4 4 0 0 1-8 0Z", "M8 6H5a3 3 0 0 0 3 4", "M16 6h3a3 3 0 0 1-3 4", "M12 13v4", "M8 20h8"],
  trophy: ["M8 4h8v5a4 4 0 0 1-8 0Z", "M8 6H5a3 3 0 0 0 3 4", "M16 6h3a3 3 0 0 1-3 4", "M12 13v4", "M8 20h8"],
  exams: ["M9 4h6v3H9Z", "M7 5.5H6A1.5 1.5 0 0 0 4.5 7v12A1.5 1.5 0 0 0 6 20.5h12a1.5 1.5 0 0 0 1.5-1.5V7A1.5 1.5 0 0 0 18 5.5h-1", "M8.5 12.5l2 2 4-4"],
  katia: ["M5 6.5A2.5 2.5 0 0 1 7.5 4h9A2.5 2.5 0 0 1 19 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4 4v-4h0A2 2 0 0 1 5 14Z"],
  map: ["M9 4 4 6v14l5-2 6 2 5-2V4l-5 2Z", "M9 4v14", "M15 6v14"],
  back: ["M15 6l-6 6 6 6"],
  dashboard: ["M4 4h7v7H4Z", "M13 4h7v4h-7Z", "M13 10h7v10h-7Z", "M4 13h7v7H4Z"],
  groups: ["M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Z", "M3 20a6 6 0 0 1 12 0", "M16 4.5a3.5 3.5 0 0 1 0 6.5", "M18 14a6 6 0 0 1 3 6"],
  procedures: ["M14 4H7a1.5 1.5 0 0 0-1.5 1.5v13A1.5 1.5 0 0 0 7 20h10a1.5 1.5 0 0 0 1.5-1.5V8.5Z", "M14 4v4.5h4.5", "M9 13h6", "M9 16.5h4"],
  file: ["M14 4H7a1.5 1.5 0 0 0-1.5 1.5v13A1.5 1.5 0 0 0 7 20h10a1.5 1.5 0 0 0 1.5-1.5V8.5Z", "M14 4v4.5h4.5"],
  export: ["M12 4v11", "M7.5 10.5 12 15l4.5-4.5", "M5 19.5h14"],
  sun: ["M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z", "M12 2.5v2", "M12 19.5v2", "M4.6 4.6l1.4 1.4", "M18 18l1.4 1.4", "M2.5 12h2", "M19.5 12h2", "M4.6 19.4 6 18", "M18 6l1.4-1.4"],
  moon: ["M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"],
  globe: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M3.5 9h17", "M3.5 15h17", "M12 3c2.5 2.5 3.8 5.5 3.8 9s-1.3 6.5-3.8 9c-2.5-2.5-3.8-5.5-3.8-9S9.5 5.5 12 3Z"],
  check: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M8 12.5l2.7 2.7L16 9.8"],
  x: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M9 9l6 6", "M15 9l-6 6"],
  alert: ["M12 4 2.8 19.5h18.4Z", "M12 10v4", "M12 17h.01"],
  search: ["M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13Z", "M15.5 15.5 20 20"],
  flame: ["M12 21a6 6 0 0 0 6-6c0-3.5-2.5-5.5-3.5-8.5-1.5 2-2 3-2 4.5-1-1-1.5-2.5-1.5-4C8 9 6 11.5 6 15a6 6 0 0 0 6 6Z"],
  bolt: ["M13 3 5 13.5h6L10 21l8-10.5h-6Z"],
  send: ["M4 12 20 4l-4 16-4.5-6.5Z", "M11.5 13.5 20 4"],
  camera: ["M4 8.5A1.5 1.5 0 0 1 5.5 7h2.2L9.3 5h5.4l1.6 2h2.2A1.5 1.5 0 0 1 20 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5Z", "M12 16a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z"],
  image: ["M4 6.5A1.5 1.5 0 0 1 5.5 5h13A1.5 1.5 0 0 1 20 6.5v11a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5Z", "M4 16l4.5-4.5L13 16", "M12 14l2.5-2.5L20 17", "M15.5 9h.01"],
  refresh: ["M19.5 12a7.5 7.5 0 1 1-2.2-5.3", "M19.5 4v4.5H15"],
  sparkle: ["M12 3.5l1.8 5.2 5.2 1.8-5.2 1.8L12 17.5l-1.8-5.2L5 10.5l5.2-1.8Z", "M18.5 16v4", "M16.5 18h4"],
  key: ["M8.5 15.5a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z", "M12 11.5h8", "M17 11.5v3", "M20 11.5v2"],
  trash: ["M5 7h14", "M9.5 7V4.5h5V7", "M7 7l.8 12.5h8.4L17 7", "M10.5 11v5", "M13.5 11v5"],
  pen: ["M15.5 5.5l3 3L8 19H5v-3Z", "M13.5 7.5l3 3"],
  compass: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M15.5 8.5l-2 5-5 2 2-5Z"],
  help: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6v.6", "M12 17h.01"],
  pause: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M10 9v6", "M14 9v6"],
  handshake: ["M3 11l4-4 4 2 3-2 4 1 3 3", "M7 7v6l4 4 2-1 2 2 3-3", "M11 13l2 2", "M3 11v3l3 3"],
  medal: ["M8 3h8l-2 5h-4Z", "M12 21a5.5 5.5 0 1 0 0-11 5.5 5.5 0 0 0 0 11Z"],
  crown: ["M4 18h16", "M4 16 3 7l5 4 4-6 4 6 5-4-1 9Z"],
  student: ["M2.5 9 12 4.5 21.5 9 12 13.5Z", "M6.5 11v4.5c1.5 1.5 3.5 2.5 5.5 2.5s4-1 5.5-2.5V11", "M21.5 9v5"],
  chart: ["M4 20V10", "M10 20V4", "M16 20v-7", "M3 20h18"],
  book: ["M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5Z", "M13 4h5.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H13Z"],
  link: ["M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1", "M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"],
  steps: ["M9 6h11", "M9 12h11", "M9 18h11", "M4 6h1", "M4 12h1", "M4 18h1"],
  lock: ["M6 11h12v9H6Z", "M8.5 11V8a3.5 3.5 0 0 1 7 0v3", "M12 15v2"],
  user: ["M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z", "M4.5 20.5a7.5 7.5 0 0 1 15 0"],
  mail: ["M4 6.5h16v11H4Z", "M4.5 7l7.5 6 7.5-6"],
  badge: ["M3.5 6h17v12h-17Z", "M9 13a2 2 0 1 0 0-4 2 2 0 0 0 0 4Z", "M6 16a3 3 0 0 1 6 0", "M14.5 10h3.5", "M14.5 13.5h3.5"],
  shield: ["M12 3.5 19 6v5.5c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6Z", "M9 12l2 2 4-4"],
  target: ["M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z", "M12 16.5a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9Z", "M12 12h.01"],
  bank: ["M12 9c4.1 0 7.5-1.2 7.5-2.75S16.1 3.5 12 3.5 4.5 4.7 4.5 6.25 7.9 9 12 9Z", "M4.5 6.25v11.5c0 1.5 3.4 2.75 7.5 2.75s7.5-1.25 7.5-2.75V6.25", "M4.5 12c0 1.5 3.4 2.75 7.5 2.75s7.5-1.25 7.5-2.75"],
  plus: ["M12 5v14", "M5 12h14"],
  crop: ["M7 2.5V17h14.5", "M2.5 7H17v14.5"],
  sprout: ["M12 20v-8", "M12 12c0-3.5-2.5-6-6.5-6 0 3.5 2.5 6 6.5 6Z", "M12 14.5c0-3 2-5 5.5-5 0 3-2 5-5.5 5Z", "M8 20h8"],
};

export function Icon({
  name,
  size = 20,
  label,
  className,
}: {
  name: IconName;
  size?: number;
  label?: string;
  className?: string;
}) {
  return (
    <svg
      className={"oi" + (className ? ` ${className}` : "")}
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      role={label ? "img" : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
      focusable="false"
    >
      {P[name].map((d) => (
        <path key={d} d={d} />
      ))}
    </svg>
  );
}
