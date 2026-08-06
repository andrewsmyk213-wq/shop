const BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api/v1";

function buildUrl(path, params) {
  const url = new URL(BASE_URL + path, window.location.origin);
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value === undefined || value === null || value === "") return;
      url.searchParams.set(key, value);
    });
  }
  return url;
}

function errorMessage(body, status) {
  if (typeof body?.detail === "string") return body.detail;
  return `Request failed with status ${status}`;
}

async function handleResponse(response) {
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const error = new Error(errorMessage(body, response.status));
    error.status = response.status;
    throw error;
  }
  if (response.status === 204) return null;
  return response.json();
}

async function get(path, params) {
  const response = await fetch(buildUrl(path, params), { credentials: "include" });
  return handleResponse(response);
}

async function post(path, body) {
  const response = await fetch(buildUrl(path), {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  return handleResponse(response);
}

async function patch(path, body) {
  const response = await fetch(buildUrl(path), {
    method: "PATCH",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  return handleResponse(response);
}

async function put(path, body) {
  const response = await fetch(buildUrl(path), {
    method: "PUT",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  return handleResponse(response);
}

async function del(path) {
  const response = await fetch(buildUrl(path), {
    method: "DELETE",
    credentials: "include",
  });
  return handleResponse(response);
}

export const apiClient = { get, post, patch, put, del };
