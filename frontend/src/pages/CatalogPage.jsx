import { useState } from "react";
import Drawer from "../components/Drawer.jsx";
import FilterSidebar from "../features/catalog/components/FilterSidebar.jsx";
import ProductGrid from "../features/catalog/components/ProductGrid.jsx";
import SortDropdown from "../features/catalog/components/SortDropdown.jsx";
import Pagination from "../features/catalog/components/Pagination.jsx";
import { useCatalogFilters, PAGE_SIZE } from "../features/catalog/useCatalogFilters.js";
import { useProductsQuery } from "../features/catalog/useProductsQuery.js";
import { usePageMeta } from "../hooks/usePageMeta.js";

function CatalogPage() {
  const { filters, page, setFilter, resetFilters, setPage } = useCatalogFilters();
  const { data, isLoading, isError, error, refetch } = useProductsQuery(filters, page);
  const [isFilterDrawerOpen, setFilterDrawerOpen] = useState(false);

  usePageMeta(undefined, "Browse clothing and footwear across men's, women's, and kids' collections.");

  function handleChange(key, value) {
    setFilter(key, value);
  }

  return (
    <div className="mx-auto grid max-w-7xl animate-fade-in grid-cols-1 gap-8 px-4 py-10 md:grid-cols-[240px_1fr]">
      <div className="hidden md:block">
        <FilterSidebar filters={filters} onChange={handleChange} onReset={resetFilters} />
      </div>

      <div>
        <div className="mb-4 flex items-center justify-between gap-3">
          <h1 className="text-xl font-semibold">Products</h1>
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setFilterDrawerOpen(true)}
              className="rounded border border-gray-300 px-3 py-1.5 text-sm font-medium hover:bg-gray-50 md:hidden"
            >
              Filters
            </button>
            <SortDropdown value={filters.sort} onChange={(value) => setFilter("sort", value)} />
          </div>
        </div>

        <ProductGrid data={data} isLoading={isLoading} isError={isError} error={error} onRetry={refetch} />

        {data && data.total > 0 && (
          <Pagination page={page} pageSize={PAGE_SIZE} total={data.total} onPageChange={setPage} />
        )}
      </div>

      <Drawer isOpen={isFilterDrawerOpen} onClose={() => setFilterDrawerOpen(false)} title="Filters">
        <div className="flex-1 overflow-y-auto px-4 py-4">
          <FilterSidebar filters={filters} onChange={handleChange} onReset={resetFilters} />
        </div>
      </Drawer>
    </div>
  );
}

export default CatalogPage;
