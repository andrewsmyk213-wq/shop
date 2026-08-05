import { useQuery } from "@tanstack/react-query";
import { fetchProductBySlug } from "../../api/products.js";

export function useProductQuery(slug) {
  return useQuery({
    queryKey: ["product", slug],
    queryFn: () => fetchProductBySlug(slug),
    retry: (failureCount, error) => error?.status !== 404 && failureCount < 1,
  });
}
