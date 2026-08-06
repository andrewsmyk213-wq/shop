import { apiClient } from "./client.js";

export function fetchAdminProducts({ search, limit = 20, offset = 0 } = {}) {
  return apiClient.get("/admin/products", { search, limit, offset });
}

export function fetchAdminProduct(productId) {
  return apiClient.get(`/admin/products/${productId}`);
}

export function createAdminProduct(payload) {
  return apiClient.post("/admin/products", payload);
}

export function updateAdminProduct(productId, payload) {
  return apiClient.patch(`/admin/products/${productId}`, payload);
}

export function deleteAdminProduct(productId) {
  return apiClient.del(`/admin/products/${productId}`);
}

export function createVariant(productId, payload) {
  return apiClient.post(`/admin/products/${productId}/variants`, payload);
}

export function updateVariant(productId, variantId, payload) {
  return apiClient.patch(`/admin/products/${productId}/variants/${variantId}`, payload);
}

export function deleteVariant(productId, variantId) {
  return apiClient.del(`/admin/products/${productId}/variants/${variantId}`);
}

export function addImage(productId, payload) {
  return apiClient.post(`/admin/products/${productId}/images`, payload);
}

export function removeImage(productId, imageId) {
  return apiClient.del(`/admin/products/${productId}/images/${imageId}`);
}

export function reorderImages(productId, imageIds) {
  return apiClient.put(`/admin/products/${productId}/images/order`, { image_ids: imageIds });
}
