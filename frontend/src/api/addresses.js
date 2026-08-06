import { apiClient } from "./client.js";

export function fetchAddresses() {
  return apiClient.get("/addresses");
}

export function createAddress(address) {
  return apiClient.post("/addresses", address);
}

export function updateAddress(addressId, address) {
  return apiClient.patch(`/addresses/${addressId}`, address);
}

export function deleteAddress(addressId) {
  return apiClient.del(`/addresses/${addressId}`);
}
