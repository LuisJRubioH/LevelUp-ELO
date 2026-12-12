/**
 * Draws the lesson diagrams: each `Implementacion/esquemas/<name>.svg` becomes
 * `frontend/public/leccion/<folder>/<name>.webp` at twice its size (spec 008 FR-111).
 *
 *   node scripts/render_esquemas.js <folder> [name ...]     e.g. node scripts/render_esquemas.js 08-trig10
 *
 * With no names it draws every SVG of the folder Implementacion/esquemas/.
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "Implementacion", "esquemas");
const [folder, ...names] = process.argv.slice(2);
if (!folder) {
  console.error("uso: node scripts/render_esquemas.js <carpeta> [nombre ...]");
  process.exit(2);
}
const list = names.length ? names : fs.readdirSync(SRC).filter((f) => f.endsWith(".svg")).map((f) => f.slice(0, -4));
const out = path.join(ROOT, "frontend", "public", "leccion", folder);
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const name of list) {
    const svg = fs.readFileSync(path.join(SRC, `${name}.svg`), "utf8");
    const data = await page.evaluate(async (text) => {
      const img = new Image();
      img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(text);
      await img.decode();
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth * 2;
      canvas.height = img.naturalHeight * 2;
      canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
      return canvas.toDataURL("image/webp", 0.9);
    }, svg);
    fs.writeFileSync(path.join(out, `${name}.webp`), Buffer.from(data.split(",")[1], "base64"));
    console.log(`${folder}/${name}.webp`);
  }
  await browser.close();
})();
