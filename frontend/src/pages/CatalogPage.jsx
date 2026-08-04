import FilterSidebar from "../features/catalog/components/FilterSidebar.jsx";
import ProductGrid from "../features/catalog/components/ProductGrid.jsx";
import SortDropdown from "../features/catalog/components/SortDropdown.jsx";
import Pagination from "../features/catalog/components/Pagination.jsx";
import { useCatalogFilters, PAGE_SIZE } from "../features/catalog/useCatalogFilters.js";
import { useProductsQuery } from "../features/catalog/useProductsQuery.js";

function CatalogPage() {
  const { filters, page, setFilter, resetFilters, setPage } = useCatalogFilters();
  const { data, isLoading, isError, error, refetch } = useProductsQuery(filters, page);

  return (
    <div className="mx-auto grid max-w-7xl grid-cols-1 gap-8 px-4 py-8 md:grid-cols-[240px_1fr]">
      <FilterSidebar filters={filters} onChange={setFilter} onReset={resetFilters} />

      <div>
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-xl font-semibold">Products</h1>
          <SortDropdown value={filters.sort} onChange={(value) => setFilter("sort", value)} />
        </div>

        <ProductGrid data={data} isLoading={isLoading} isError={isError} error={error} onRetry={refetch} />

        {data && data.total > 0 && (
          <Pagination page={page} pageSize={PAGE_SIZE} total={data.total} onPageChange={setPage} />
        )}
      </div>
    </div>
  );
}

export default CatalogPage;
