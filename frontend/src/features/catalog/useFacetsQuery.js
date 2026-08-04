import { useQuery } from "@tanstack/react-query";
import { fetchProductFacets } from "../../api/products.js";

export function useFacetsQuery(categorySlug) {
  return useQuery({
    queryKey: ["product-facets", categorySlug ?? null],
    queryFn: () => fetchProductFacets(categorySlug ? { category: categorySlug } : undefined),
  });
}
