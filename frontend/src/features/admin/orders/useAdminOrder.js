import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchAdminOrder, updateOrderStatus } from "../../../api/adminOrders.js";

function orderQueryKey(orderId) {
  return ["admin", "orders", "detail", orderId];
}

export function useAdminOrderQuery(orderId) {
  return useQuery({
    queryKey: orderQueryKey(orderId),
    queryFn: () => fetchAdminOrder(orderId),
    enabled: Boolean(orderId),
  });
}

export function useUpdateOrderStatusMutation(orderId) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (status) => updateOrderStatus(orderId, status),
    onSuccess: (order) => {
      queryClient.setQueryData(orderQueryKey(orderId), order);
      queryClient.invalidateQueries({ queryKey: ["admin", "orders", "list"] });
    },
  });
}
