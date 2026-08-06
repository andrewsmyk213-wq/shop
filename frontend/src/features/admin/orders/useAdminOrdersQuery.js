import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchAdminOrders } from "../../../api/adminOrders.js";

export function useAdminOrdersQuery({ status, limit, offset }) {
  return useQuery({
    queryKey: ["admin", "orders", "list", { status, limit, offset }],
    queryFn: () => fetchAdminOrders({ status, limit, offset }),
    placeholderData: keepPreviousData,
  });
}
