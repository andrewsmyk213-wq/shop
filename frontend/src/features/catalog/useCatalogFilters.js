import { useSearchParams } from "react-router-dom";

export const PAGE_SIZE = 12;
export const DEFAULT_SORT = "newest";

// category/size/color are stored as arrays so switching the UI to
// multi-select later only requires a backend change, not a state rewrite.
const ARRAY_FILTER_KEYS = ["category", "size", "color"];

function parseArrayParam(searchParams, key) {
  const raw = searchParams.get(key);
  return raw ? raw.split(",").filter(Boolean) : [];
}

export function useCatalogFilters() {
  const [searchParams, setSearchParams] = useSearchParams();

  const filters = {
    category: parseArrayParam(searchParams, "category"),
    size: parseArrayParam(searchParams, "size"),
    color: parseArrayParam(searchParams, "color"),
    min_price: searchParams.get("min_price") || "",
    max_price: searchParams.get("max_price") || "",
    sort: searchParams.get("sort") || DEFAULT_SORT,
  };
  const page = Number(searchParams.get("page")) || 1;

  function setFilter(key, value) {
    const next = new URLSearchParams(searchParams);

    if (ARRAY_FILTER_KEYS.includes(key)) {
      const values = Array.isArray(value) ? value : [value].filter(Boolean);
      if (values.length > 0) {
        next.set(key, values.join(","));
      } else {
        next.delete(key);
      }
    } else if (value) {
      next.set(key, value);
    } else {
      next.delete(key);
    }

    next.delete("page");
    setSearchParams(next);
  }

  function resetFilters() {
    setSearchParams({});
  }

  function setPage(nextPage) {
    const next = new URLSearchParams(searchParams);
    if (nextPage > 1) {
      next.set("page", String(nextPage));
    } else {
      next.delete("page");
    }
    setSearchParams(next);
  }

  return { filters, page, setFilter, resetFilters, setPage };
}
