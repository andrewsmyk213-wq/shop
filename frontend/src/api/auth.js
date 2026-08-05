import { apiClient } from "./client.js";

export function register({ email, password, fullName }) {
  return apiClient.post("/auth/register", { email, password, full_name: fullName });
}

export function login({ email, password }) {
  return apiClient.post("/auth/login", { email, password });
}

export function logout() {
  return apiClient.post("/auth/logout");
}

export function refresh() {
  return apiClient.post("/auth/refresh");
}
