/**
 * components/Layout/NavIcon.tsx — Íconos de la navegación (spec 008 FR-152)
 * =========================================================================
 * El ícono de cada sección del menú, del juego de íconos de línea de Oulad (components/ui/Icon).
 */
import { Icon } from "../ui/Icon";

export type NavIconName = "practice" | "courses" | "progress" | "league" | "exams" | "katia" | "map";

export function NavIcon({ name }: { name: NavIconName }) {
  return <Icon name={name} className="nav-svg" />;
}
