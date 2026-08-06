import { useState } from "react";
import { Link } from "react-router-dom";
import EmptyState from "../../components/EmptyState.jsx";
import ErrorState from "../../components/ErrorState.jsx";
import LoadingState from "../../components/LoadingState.jsx";
import { useAdminProductsQuery } from "../../features/admin/products/useAdminProductsQuery.js";
import AdminProductsTable from "../../features/admin/products/components/AdminProductsTable.jsx";
import Pagination from "../../features/catalog/components/Pagination.jsx";
import { usePageMeta } from "../../hooks/usePageMeta.js";

const PAGE_SIZE = 20;

function AdminProductsPage() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);

  const { data, isLoading, isError, refetch } = useAdminProductsQuery({
    search: search || undefined,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  });

  usePageMeta("Admin · Products", "Manage products, variants, stock, and images.");

  function handleSearchChange(event) {
    setSearch(event.target.value);
    setPage(1);
  }

  return (
    <div>
      <div className="mb-4 flex items-center justify-between gap-4">
        <input
          type="search"
          value={search}
          onChange={handleSearchChange}
          placeholder="Search by name, slug, or brand…"
          className="w-full max-w-sm rounded border border-gray-300 px-3 py-2 text-sm"
        />
        <Link
          to="/admin/products/new"
          className="whitespace-nowrap rounded bg-black px-4 py-2.5 text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98]"
        >
          New product
        </Link>
      </div>

      {isLoading && <LoadingState message="Loading products…" />}

      {isError && <ErrorState message="Couldn't load products." onRetry={refetch} />}

      {!isLoading && !isError && data.items.length === 0 && (
        <EmptyState title="No products match" message="Try a different search, or add a new product." />
      )}

      {!isLoading && !isError && data.items.length > 0 && (
        <>
          <AdminProductsTable products={data.items} />
          <Pagination page={page} pageSize={PAGE_SIZE} total={data.total} onPageChange={setPage} />
        </>
      )}
    </div>
  );
}

export default AdminProductsPage;
