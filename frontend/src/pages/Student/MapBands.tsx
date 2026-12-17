/**
 * pages/Student/MapBands.tsx — Franjas de fondo del mapa (una por unidad o nivel).
 * Las franjas las calcula mapBackgrounds.ts; la imagen de cada lugar está en mapBackgrounds.css.
 */

import type { MapBand } from "./mapBackgrounds";
import "./mapBackgrounds.css";

/** Franjas de fondo, debajo del sendero y los nodos dentro de `.lm-canvas`. */
export function MapBands({ bands }: { bands: MapBand[] }) {
  if (bands.length === 0) return null;
  return (
    <div className="lm-bands" aria-hidden="true">
      {bands.map((b, k) => (
        <div
          key={k}
          className={"lm-band" + (b.fadeTop ? " fade-top" : "") + (b.fadeBottom ? " fade-bottom" : "")}
          data-bg={b.bg}
          style={{ top: b.top, height: b.height }}
        />
      ))}
    </div>
  );
}
