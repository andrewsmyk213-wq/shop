import { apiClient } from "./client.js";

export function fetchCategories() {
  return apiClient.get("/categories");
}
