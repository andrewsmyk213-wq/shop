import { useQuery } from "@tanstack/react-query";
import { fetchOrder } from "../../api/orders.js";

export function useOrderQuery(orderId) {
  return useQuery({
    queryKey: ["orders", orderId],
    queryFn: () => fetchOrder(orderId),
    enabled: Boolean(orderId),
  });
}
