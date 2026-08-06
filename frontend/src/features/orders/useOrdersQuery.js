import { useQuery } from "@tanstack/react-query";
import { fetchOrders } from "../../api/orders.js";

export function useOrdersQuery() {
  return useQuery({
    queryKey: ["orders"],
    queryFn: () => fetchOrders(),
  });
}
