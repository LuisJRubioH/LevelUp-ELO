/**
 * components/KatIA/KatIAIcon.tsx — El ícono del botón para hablar con KatIA (spec 008 FR-149)
 * ========================================================================================
 * La gata simplificada del tablero «Ícono de KatIA» de la docente del equipo (Claude Design,
 * 2026-12-26): la O blanca con dos orejas y un ojo azul sobre el cuadrado violeta de la marca.
 * No es el logo de Oulad: va solo en el botón que abre el chat de KatIA.
 */

export function KatIAIcon({ size = 40, title }: { size?: number; title?: string }) {
  return (
    <svg
      className="katia-icon"
      viewBox="0 0 100 100"
      width={size}
      height={size}
      role={title ? "img" : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
      focusable="false"
    >
      <rect width="100" height="100" rx="22" fill="#6C63FF" />
      <polygon points="25,43 29,20 45,31" fill="#FFFFFF" stroke="#FFFFFF" strokeWidth="4" strokeLinejoin="round" />
      <polygon points="55,31 71,20 75,43" fill="#FFFFFF" stroke="#FFFFFF" strokeWidth="4" strokeLinejoin="round" />
      <circle cx="50" cy="57" r="24.5" fill="none" stroke="#FFFFFF" strokeWidth="11" />
      <circle cx="42.5" cy="57" r="4.6" fill="#38BDF8" />
      <circle cx="57.5" cy="57" r="3.4" fill="#FFFFFF" />
    </svg>
  );
}
