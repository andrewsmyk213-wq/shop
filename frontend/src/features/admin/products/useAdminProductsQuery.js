import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchAdminProducts } from "../../../api/adminProducts.js";

export function useAdminProductsQuery({ search, limit, offset }) {
  return useQuery({
    queryKey: ["admin", "products", "list", { search, limit, offset }],
    queryFn: () => fetchAdminProducts({ search, limit, offset }),
    placeholderData: keepPreviousData,
  });
}
