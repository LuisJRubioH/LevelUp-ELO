/**
 * pages/Teacher/ImageAdjuster.tsx — Ajustar la imagen de una pregunta (spec 008 FR-173, FR-176)
 * ====================================================================================
 * Recorta en el navegador, sobre blanco (una figura de líneas negras con fondo transparente se
 * perdería en la tarjeta oscura), y elige el ancho en la pregunta y su descripción. La imagen de
 * una opción no elige ancho: todas caben igual. Entrega un archivo ya recortado: el servidor nunca
 * recibe la foto entera.
 */
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import type { ImageSize } from "../../components/Question/QuestionImage";
import { Icon } from "../../components/ui/Icon";

export interface AdjustedImage {
  blob: Blob;
  size?: ImageSize;
  alt: string;
}

const SIZES: { id: ImageSize; name: string; width: number }[] = [
  { id: "small", name: "Pequeña", width: 220 },
  { id: "medium", name: "Mediana", width: 380 },
  { id: "wide", name: "Ancha", width: 600 },
];
const MAX_SIDE = 1600;
const MIN_CROP = 0.08;

/** El recorte, en fracciones del ancho y el alto de la imagen. */
interface Crop { left: number; top: number; right: number; bottom: number }
type Grip = "move" | "lt" | "rt" | "lb" | "rb";

const clamp = (v: number, low: number, high: number) => Math.min(high, Math.max(low, v));

function moved(crop: Crop, grip: Grip, dx: number, dy: number): Crop {
  if (grip === "move") {
    const x = clamp(dx, -crop.left, 1 - crop.right);
    const y = clamp(dy, -crop.top, 1 - crop.bottom);
    return { left: crop.left + x, right: crop.right + x, top: crop.top + y, bottom: crop.bottom + y };
  }
  const next = { ...crop };
  if (grip[0] === "l") next.left = clamp(crop.left + dx, 0, crop.right - MIN_CROP);
  else next.right = clamp(crop.right + dx, crop.left + MIN_CROP, 1);
  if (grip[1] === "t") next.top = clamp(crop.top + dy, 0, crop.bottom - MIN_CROP);
  else next.bottom = clamp(crop.bottom + dy, crop.top + MIN_CROP, 1);
  return next;
}

async function cut(image: HTMLImageElement, crop: Crop): Promise<Blob | null> {
  const width = Math.max(1, Math.round((crop.right - crop.left) * image.naturalWidth));
  const height = Math.max(1, Math.round((crop.bottom - crop.top) * image.naturalHeight));
  const scale = Math.min(1, MAX_SIDE / Math.max(width, height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(width * scale));
  canvas.height = Math.max(1, Math.round(height * scale));
  const pen = canvas.getContext("2d");
  if (!pen) return null;
  pen.fillStyle = "#fff";
  pen.fillRect(0, 0, canvas.width, canvas.height);
  pen.imageSmoothingQuality = "high";
  pen.drawImage(
    image,
    crop.left * image.naturalWidth,
    crop.top * image.naturalHeight,
    width,
    height,
    0,
    0,
    canvas.width,
    canvas.height,
  );
  const as = (type: string, quality?: number) =>
    new Promise<Blob | null>((done) => canvas.toBlob(done, type, quality));
  // PNG no daña las líneas; una foto pesada va en JPEG para no pasar de los 5 MB.
  const png = await as("image/png");
  return png && png.size <= 3 * 1024 * 1024 ? png : as("image/jpeg", 0.92);
}

const GRIPS: { id: Exclude<Grip, "move">; name: string }[] = [
  { id: "lt", name: "Esquina superior izquierda" },
  { id: "rt", name: "Esquina superior derecha" },
  { id: "lb", name: "Esquina inferior izquierda" },
  { id: "rb", name: "Esquina inferior derecha" },
];

interface ImageAdjusterProps {
  /** La imagen completa, como URL que crea y libera quien abre el diálogo. */
  url: string;
  /** Sin él es la imagen de una opción. */
  size?: ImageSize;
  alt: string;
  onUse: (image: AdjustedImage) => void;
  onAnother: () => void;
  onCancel: () => void;
}

export function ImageAdjuster({ url, size, alt, onUse, onAnother, onCancel }: ImageAdjusterProps) {
  const dialog = useRef<HTMLDialogElement>(null);
  const picture = useRef<HTMLImageElement>(null);
  const [natural, setNatural] = useState<{ width: number; height: number } | null>(null);
  const [failed, setFailed] = useState(false);
  const [crop, setCrop] = useState<Crop>({ left: 0, top: 0, right: 1, bottom: 1 });
  const [chosenSize, setChosenSize] = useState(size);
  const [text, setText] = useState(alt);
  const [busy, setBusy] = useState(false);
  const [drag, setDrag] = useState<{ grip: Grip; x: number; y: number; crop: Crop } | null>(null);

  useEffect(() => {
    const box = dialog.current;
    if (box && !box.open) box.showModal();
  }, []);

  const start = (grip: Grip) => (e: PointerEvent) => {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.setPointerCapture(e.pointerId);
    setDrag({ grip, x: e.clientX, y: e.clientY, crop });
  };
  const move = (e: PointerEvent) => {
    const box = picture.current?.getBoundingClientRect();
    if (!drag || !box) return;
    setCrop(moved(drag.crop, drag.grip, (e.clientX - drag.x) / box.width, (e.clientY - drag.y) / box.height));
  };
  const drop = () => setDrag(null);
  const nudge = (grip: Grip) => (e: KeyboardEvent) => {
    const step = e.shiftKey ? 0.1 : 0.02;
    const by = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[e.key];
    if (!by) return;
    e.preventDefault();
    setCrop((c) => moved(c, grip, by[0], by[1]));
  };

  const wanted = SIZES.find((s) => s.id === chosenSize) ?? SIZES[0];
  const blurry = natural !== null && (crop.right - crop.left) * natural.width < wanted.width * 0.75;

  const use = async () => {
    if (!picture.current) return;
    setBusy(true);
    const blob = await cut(picture.current, crop);
    setBusy(false);
    if (blob) onUse({ blob, size: chosenSize, alt: text.trim() });
    else setFailed(true);
  };

  const pct = (v: number) => `${v * 100}%`;
  return (
    <dialog
      ref={dialog}
      className="ia"
      aria-label="Ajustar la imagen"
      onCancel={(e) => {
        e.preventDefault();
        onCancel();
      }}
    >
      <h2>Ajustar la imagen</h2>
      {failed ? (
        <p className="ia-note" role="alert">
          <Icon name="alert" size={18} /> No pudimos leer esa imagen. Prueba con un PNG, JPG o WebP.
        </p>
      ) : (
        <>
          <div className="ia-stage">
            <div className="ia-frame">
              <img
                ref={picture}
                src={url}
                alt="Tu imagen, completa"
                draggable={false}
                onLoad={(e) =>
                  setNatural({ width: e.currentTarget.naturalWidth, height: e.currentTarget.naturalHeight })
                }
                onError={() => setFailed(true)}
              />
              {natural && (
                <div
                  className="ia-crop"
                  style={{
                    left: pct(crop.left),
                    top: pct(crop.top),
                    width: pct(crop.right - crop.left),
                    height: pct(crop.bottom - crop.top),
                  }}
                  onPointerDown={start("move")}
                  onPointerMove={move}
                  onPointerUp={drop}
                  onPointerCancel={drop}
                >
                  {GRIPS.map((g) => (
                    <button
                      key={g.id}
                      type="button"
                      className={`ia-grip ${g.id}`}
                      aria-label={`${g.name}: muévela con las flechas`}
                      onPointerDown={start(g.id)}
                      onPointerMove={move}
                      onPointerUp={drop}
                      onPointerCancel={drop}
                      onKeyDown={nudge(g.id)}
                    />
                  ))}
                </div>
              )}
            </div>
          </div>
          {blurry && (
            <p className="ia-note" role="status">
              <Icon name="alert" size={18} />
              <span>
                <b>La imagen se verá borrosa.</b> Es muy pequeña y en pantalla se estira.{" "}
                <button type="button" onClick={onAnother}>Cambiar la imagen</button>
              </span>
            </p>
          )}
          {size && (
            <>
              <span className="mi-label" id="ia-size">Tamaño en la pregunta</span>
              <div className="mi-seg" role="group" aria-labelledby="ia-size">
                {SIZES.map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    className={s.id === chosenSize ? "on" : ""}
                    aria-pressed={s.id === chosenSize}
                    onClick={() => setChosenSize(s.id)}
                  >
                    {s.name}
                  </button>
                ))}
              </div>
            </>
          )}
          <label className="mi-label" htmlFor="ia-alt">Descríbela para quien no puede verla</label>
          <input
            id="ia-alt"
            className="mi-input"
            maxLength={300}
            value={text}
            placeholder="Triángulo rectángulo de catetos 6 m y 8 m"
            onChange={(e) => setText(e.target.value)}
          />
        </>
      )}
      <div className="ia-foot">
        {failed ? (
          <button type="button" className="btn-pri" onClick={onAnother}>Elegir otra</button>
        ) : (
          <button type="button" className="btn-pri" disabled={!natural || busy} onClick={use}>
            Usar esta imagen
          </button>
        )}
        <button type="button" className="mi-link" onClick={onCancel}>Cancelar</button>
      </div>
    </dialog>
  );
}
