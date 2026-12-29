/**
 * components/Question/optionText.ts — Una opción que es una imagen (spec 008 FR-176)
 * =================================================================================
 * Las opciones viajan, se marcan y se califican como texto. La que es una imagen es el texto
 * `![descripción](dirección)`, y solo cuentan las direcciones de las imágenes de Oulad (o la de un
 * recorte todavía sin guardar): cualquier otra se muestra como texto y no carga nada de otro sitio.
 */
const OPTION_IMAGE = /^\s*!\[([^[\]\n]*)\]\((api\/item-images\/[0-9a-f]{32}|blob:[^()\s]+)\)\s*$/;

export interface OptionImageParts {
  alt: string;
  url: string;
}

export function optionImage(option: string): OptionImageParts | null {
  const match = OPTION_IMAGE.exec(option);
  return match ? { alt: match[1], url: match[2] } : null;
}

export const imageOption = (alt: string, url: string) =>
  `![${alt.replace(/[[\]\s]+/g, " ").trim()}](${url})`;
