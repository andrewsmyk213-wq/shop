import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createOrder } from "../../api/orders.js";
import { CART_QUERY_KEY } from "../cart/useCart.js";

export function useCreateOrderMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createOrder,
    onSuccess: () => {
      queryClient.setQueryData(CART_QUERY_KEY, { items: [], subtotal_cents: 0, currency: "USD" });
    },
  });
}
