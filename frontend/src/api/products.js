import { apiClient } from "./client.js";

export function fetchProducts(params) {
  return apiClient.get("/products", params);
}

export function fetchProductBySlug(slug) {
  return apiClient.get(`/products/${slug}`);
}

export function fetchProductFacets(params) {
  return apiClient.get("/products/facets", params);
}
