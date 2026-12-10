/** Un nodo se pinta con ElevenBlockLesson si su contenido lo declara. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function isElevenBlock(content: any): boolean {
  return content?.kind === "eleven_block_node";
}
