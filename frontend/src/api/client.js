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

async function get(path, params) {
  const response = await fetch(buildUrl(path, params));
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const error = new Error(body?.detail || `Request failed with status ${response.status}`);
    error.status = response.status;
    throw error;
  }
  return response.json();
}

export const apiClient = { get };
