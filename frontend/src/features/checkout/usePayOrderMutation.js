import { useMutation } from "@tanstack/react-query";
import { payOrder } from "../../api/orders.js";

export function usePayOrderMutation() {
  return useMutation({
    mutationFn: ({ orderId, card }) => payOrder(orderId, card),
  });
}
