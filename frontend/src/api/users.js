import { apiClient } from "./client.js";

export async function fetchCurrentUser() {
  try {
    return await apiClient.get("/users/me");
  } catch (error) {
    if (error.status === 401) return null;
    throw error;
  }
}
