import { apiClient } from "./client.js";

export function createOrder({ shippingAddressId }) {
  return apiClient.post("/orders", { shipping_address_id: shippingAddressId });
}

export function payOrder(orderId, card) {
  return apiClient.post(`/orders/${orderId}/pay`, {
    card_number: card.cardNumber.replace(/\s+/g, ""),
    expiry: card.expiry,
    cvc: card.cvc,
    name_on_card: card.nameOnCard,
  });
}

export function fetchOrders({ limit = 20, offset = 0 } = {}) {
  return apiClient.get("/orders", { limit, offset });
}

export function fetchOrder(orderId) {
  return apiClient.get(`/orders/${orderId}`);
}
