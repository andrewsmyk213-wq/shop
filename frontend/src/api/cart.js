import { apiClient } from "./client.js";

export function fetchCart() {
  return apiClient.get("/cart");
}

export function addCartItem({ variantId, quantity }) {
  return apiClient.post("/cart/items", { variant_id: variantId, quantity });
}

export function updateCartItem(itemId, quantity) {
  return apiClient.patch(`/cart/items/${itemId}`, { quantity });
}

export function removeCartItem(itemId) {
  return apiClient.del(`/cart/items/${itemId}`);
}

export function mergeCart(items) {
  return apiClient.post("/cart/merge", { items });
}
