import { apiClient } from "./client.js";

export function fetchAdminOrders({ status, limit = 20, offset = 0 } = {}) {
  return apiClient.get("/admin/orders", { status, limit, offset });
}

export function fetchAdminOrder(orderId) {
  return apiClient.get(`/admin/orders/${orderId}`);
}

export function updateOrderStatus(orderId, status) {
  return apiClient.patch(`/admin/orders/${orderId}`, { status });
}
