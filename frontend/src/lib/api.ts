const BASE = "/api";

export class ApiError extends Error {
  body: unknown;
  status: number;

  constructor(message: string, status: number, body?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.body = body;
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      ...(options.body instanceof FormData
        ? {}
        : { "Content-Type": "application/json" }),
      ...options.headers
    }
  });

  const text = await response.text();
  let body: unknown = null;

  try {
    body = text ? JSON.parse(text) : null;
  } catch {
    body = text;
  }

  if (!response.ok) {
    const message =
      typeof body === "object" && body && "detail" in body
        ? String(body.detail)
        : `Request failed (${response.status})`;

    throw new ApiError(message, response.status, body);
  }

  return body as T;
}

export function apiGet<T>(path: string) {
  return request<T>(path);
}

export function apiPost<T>(path: string, data?: unknown) {
  return request<T>(path, {
    method: "POST",
    body: data === undefined ? undefined : JSON.stringify(data)
  });
}

export function apiPut<T>(path: string, data: unknown) {
  return request<T>(path, {
    method: "PUT",
    body: JSON.stringify(data)
  });
}

export function apiPatch<T>(path: string, data: unknown) {
  return request<T>(path, {
    method: "PATCH",
    body: JSON.stringify(data)
  });
}

export function apiDelete<T>(path: string) {
  return request<T>(path, { method: "DELETE" });
}

export function apiUpload<T>(path: string, form: FormData) {
  return request<T>(path, {
    method: "POST",
    body: form
  });
}