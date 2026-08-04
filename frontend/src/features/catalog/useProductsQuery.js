import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchProducts } from "../../api/products.js";
import { PAGE_SIZE } from "./useCatalogFilters.js";

// Backend filters are currently single-value; take the first selected
// option per array filter. Only this mapping changes if/when the
// backend grows multi-select support.
export function useProductsQuery(filters, page) {
  const params = {
    category: filters.category[0] ?? "",
    size: filters.size[0] ?? "",
    color: filters.color[0] ?? "",
    min_price: filters.min_price,
    max_price: filters.max_price,
    sort: filters.sort,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  };

  return useQuery({
    queryKey: ["products", params],
    queryFn: () => fetchProducts(params),
    placeholderData: keepPreviousData,
  });
}
