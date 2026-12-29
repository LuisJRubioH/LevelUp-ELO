/**
 * api/myItems.ts — El banco propio del docente (spec 008, entrega MB; FR-170 … FR-175).
 */
import { api } from "./client";
import type { ImageSize } from "../components/Question/QuestionImage";

export interface MyItem {
  id: string;
  course_id: string;
  topic: string;
  content: string;
  options: string[];
  correct_index: number | null;
  difficulty: number;
  image_url: string | null;
  image_alt: string | null;
  image_size: ImageSize | null;
  /** Le falta algo (`missing` dice qué) y ningún examen la lleva. */
  draft: boolean;
  missing: string[];
  /** Los exámenes sin archivar que la llevan. */
  exams: string[];
  /** Un estudiante ya la vio en un examen: no cambia, se copia. */
  used: boolean;
}

export interface MyItemCourse {
  id: string;
  name: string;
  topics: string[];
}

export interface MyItemInput {
  course_id: string;
  topic: string;
  content: string;
  options: string[];
  correct_index: number | null;
  difficulty: number;
  /** Conserva una imagen que ya está en el banco; una nueva va como archivo. */
  image_url: string | null;
  image_alt: string;
  image_size: ImageSize;
  /** El navegador no pudo dibujar una de sus fórmulas. */
  undrawn: boolean;
}

const form = (question: MyItemInput, image: Blob | null) => {
  const data = new FormData();
  data.append("question", JSON.stringify(question));
  if (image) data.append("image", image, "imagen");
  return data;
};

const URL = "/api/teacher/my-items";

export const myItemsApi = {
  list: () => api.get<{ courses: MyItemCourse[]; items: MyItem[] }>(URL),
  create: (question: MyItemInput, image: Blob | null) => api.postForm<MyItem>(URL, form(question, image)),
  update: (id: string, question: MyItemInput, image: Blob | null) =>
    api.putForm<MyItem>(`${URL}/${encodeURIComponent(id)}`, form(question, image)),
  remove: (id: string) => api.delete<void>(`${URL}/${encodeURIComponent(id)}`),
};
