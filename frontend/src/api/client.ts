/**
 * api/client.ts
 * =============
 * Cliente HTTP base para comunicarse con la API FastAPI.
 * Maneja automáticamente el Bearer token del authStore.
 */

const API_BASE = import.meta.env.VITE_API_URL ?? "";

export class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

/**
 * Error de red. Se lanza cuando `fetch` falla por TypeError (sin conexión,
 * DNS, CORS o servidor caído) tras agotar los reintentos. Usa `status = 0`
 * para diferenciar de errores HTTP. El mensaje ya está en español y es
 * apto para mostrar al usuario.
 */
export class NetworkError extends ApiError {
  constructor(detail = "No pudimos conectar con el servidor. Puede estar iniciando — inténtalo de nuevo en unos segundos.") {
    super(0, detail);
    this.name = "NetworkError";
  }
}

export function isNetworkError(err: unknown): err is NetworkError {
  return err instanceof NetworkError;
}

/** The API's refusal while a temporary password is pending (api/dependencies.py). */
export const PASSWORD_CHANGE_REQUIRED = "Debes cambiar tu contraseña temporal antes de continuar.";

/** Spec 004 P7: the API's refusal once an account's last day of access is over. */
export const ACCESS_EXPIRED =
  "El período de acceso de tu cuenta terminó. Tu progreso está guardado. Contacta al administrador si necesitas ampliar el acceso.";

/** Close code of a socket whose account expired (api/websocket/connections.py). */
export const ACCESS_EXPIRED_CLOSE_CODE = 4403;

const ACCESS_NOTICE_KEY = "levelup_access_expired";

/** An open session ended because the account expired: the login screen says why (FR-047). */
export function rememberAccessExpired(): void {
  try {
    sessionStorage.setItem(ACCESS_NOTICE_KEY, "1");
  } catch {
    /* storage unavailable: the login screen just shows no notice */
  }
}

/** The notice left by `rememberAccessExpired`, once. */
export function takeAccessNotice(): string | null {
  try {
    if (sessionStorage.getItem(ACCESS_NOTICE_KEY)) {
      sessionStorage.removeItem(ACCESS_NOTICE_KEY);
      return ACCESS_EXPIRED;
    }
  } catch {
    /* storage unavailable */
  }
  return null;
}

let refreshPromise: Promise<string | null> | null = null;

export async function refreshAccessToken(): Promise<string | null> {
  if (refreshPromise) return refreshPromise;
  refreshPromise = (async () => {
    const { useAuthStore } = await import("../stores/authStore");
    const res = await safeFetchWithRetry(`${API_BASE}/api/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
    });
    if (!res.ok) {
      const err = await res.json().catch(() => null);
      if (err?.detail === ACCESS_EXPIRED) rememberAccessExpired();
      useAuthStore.getState().clearAuth();
      return null;
    }
    const data = (await res.json()) as { access_token: string };
    useAuthStore.getState().updateAccessToken(data.access_token);
    return data.access_token;
  })().finally(() => {
    refreshPromise = null;
  });
  return refreshPromise;
}

/**
 * fetch con un único reintento ante cold start del backend (Render free tier).
 * Reintenta en errores de red (fetch lanza TypeError) y en 502/503/504.
 * Espera 3s entre intentos para darle tiempo al servidor de despertar.
 */
async function fetchWithRetry(url: string, opts: RequestInit, retries = 1): Promise<Response> {
  try {
    const res = await fetch(url, opts);
    if ((res.status === 502 || res.status === 503 || res.status === 504) && retries > 0) {
      await new Promise((r) => setTimeout(r, 3000));
      return fetchWithRetry(url, opts, retries - 1);
    }
    return res;
  } catch (err) {
    if (retries > 0) {
      await new Promise((r) => setTimeout(r, 3000));
      return fetchWithRetry(url, opts, retries - 1);
    }
    throw err;
  }
}

async function safeFetchWithRetry(
  url: string,
  opts: RequestInit,
  retries = 1,
): Promise<Response> {
  try {
    return await fetchWithRetry(url, opts, retries);
  } catch (err) {
    // fetchWithRetry agotó sus reintentos y volvió a lanzar la TypeError
    // original. La traducimos a un NetworkError con mensaje en español
    // que ya es apto para mostrar al usuario.
    if (err instanceof TypeError) {
      throw new NetworkError();
    }
    throw err;
  }
}

/**
 * fetch al API con el token de la sesión, que se renueva una vez ante un 401 como en `request`.
 * Para respuestas que se leen como stream (el SSE de KatIA): devuelve la Response tal cual.
 */
export async function authorizedFetch(path: string, init: RequestInit = {}): Promise<Response> {
  const { useAuthStore } = await import("../stores/authStore");
  const send = (token: string | null) => {
    const headers = new Headers(init.headers);
    if (token) headers.set("Authorization", `Bearer ${token}`);
    return safeFetchWithRetry(`${API_BASE}${path}`, { ...init, headers, credentials: "include" });
  };
  const token = useAuthStore.getState().accessToken;
  const res = await send(token);
  if (res.status === 401 && token) {
    const renewed = await refreshAccessToken();
    if (renewed) return send(renewed);
  }
  return res;
}

async function request<T>(
  method: string,
  path: string,
  body?: unknown,
  extraHeaders?: Record<string, string>,
  allowRefresh = true,
): Promise<T> {
  // Importación dinámica para evitar ciclos con el store
  const { useAuthStore } = await import("../stores/authStore");
  const token = useAuthStore.getState().accessToken;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...extraHeaders,
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await safeFetchWithRetry(`${API_BASE}${path}`, {
    method,
    headers,
    credentials: "include", // para la cookie de refresh
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && token && allowRefresh && !path.startsWith("/api/auth/")) {
    const renewed = await refreshAccessToken();
    if (renewed) return request<T>(method, path, body, extraHeaders, false);
  }

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = await res.json();
      detail = err.detail ?? detail;
    } catch {
      /* ignorar */
    }
    if (res.status === 403 && detail === PASSWORD_CHANGE_REQUIRED) {
      // Spec 004 FR-030: the route guards send the user to the password change.
      useAuthStore.getState().setMustChangePassword(true);
    }
    throw new ApiError(res.status, detail);
  }

  // 204 No Content
  if (res.status === 204) return undefined as T;

  return res.json() as Promise<T>;
}

async function requestForm<T>(
  path: string,
  formData: FormData,
  method: "POST" | "PUT" = "POST",
  allowRefresh = true,
): Promise<T> {
  const { useAuthStore } = await import("../stores/authStore");
  const token = useAuthStore.getState().accessToken;

  const headers: Record<string, string> = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  // No establecer Content-Type — el navegador lo hace automáticamente con el boundary

  const res = await safeFetchWithRetry(`${API_BASE}${path}`, {
    method,
    headers,
    credentials: "include",
    body: formData,
  });

  if (res.status === 401 && token && allowRefresh) {
    const renewed = await refreshAccessToken();
    if (renewed) return requestForm<T>(path, formData, method, false);
  }

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = await res.json();
      detail = err.detail ?? detail;
    } catch {
      /* ignorar */
    }
    if (res.status === 403 && detail === PASSWORD_CHANGE_REQUIRED) {
      // Spec 004 FR-030: the route guards send the user to the password change.
      useAuthStore.getState().setMustChangePassword(true);
    }
    throw new ApiError(res.status, detail);
  }

  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  get: <T>(path: string) => request<T>("GET", path),
  post: <T>(path: string, body?: unknown) => request<T>("POST", path, body),
  postWithHeaders: <T>(path: string, body: unknown, headers: Record<string, string>) =>
    request<T>("POST", path, body, headers),
  patch: <T>(path: string, body?: unknown) => request<T>("PATCH", path, body),
  put: <T>(path: string, body?: unknown) => request<T>("PUT", path, body),
  delete: <T>(path: string) => request<T>("DELETE", path),
  postForm: <T>(path: string, formData: FormData) => requestForm<T>(path, formData),
  putForm: <T>(path: string, formData: FormData) => requestForm<T>(path, formData, "PUT"),
};

// Alias para uso directo en componentes sin importar `api`
export const apiClient = api;

/**
 * Resuelve la URL de una imagen de item del banco.
 * - "" o null → undefined (sin imagen)
 * - "http://…" o "https://…" → tal cual (URL absoluta)
 * - "blob:…" → tal cual (una imagen elegida y todavía sin subir)
 * - "items/images/foo.png" → "${API_BASE}/items/images/foo.png"
 * - "/items/images/foo.png" → "${API_BASE}/items/images/foo.png"
 */
export function resolveImageUrl(url: string | null | undefined): string | undefined {
  if (!url) return undefined;
  const trimmed = url.trim();
  if (!trimmed) return undefined;
  if (/^(https?:\/\/|blob:)/i.test(trimmed)) return trimmed;
  const path = trimmed.startsWith("/") ? trimmed : `/${trimmed}`;
  return `${API_BASE}${path}`;
}
