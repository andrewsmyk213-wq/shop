import { useState } from "react";
import { Link } from "react-router-dom";
import { useAdminProductsQuery } from "../../features/admin/products/useAdminProductsQuery.js";
import AdminProductsTable from "../../features/admin/products/components/AdminProductsTable.jsx";
import Pagination from "../../features/catalog/components/Pagination.jsx";

const PAGE_SIZE = 20;

function AdminProductsPage() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);

  const { data, isLoading, isError, refetch } = useAdminProductsQuery({
    search: search || undefined,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  });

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
          className="w-full max-w-sm rounded border px-3 py-2 text-sm"
        />
        <Link
          to="/admin/products/new"
          className="whitespace-nowrap rounded bg-black px-4 py-2 text-sm font-medium text-white"
        >
          New product
        </Link>
      </div>

      {isLoading && <p className="py-8 text-center text-sm text-gray-500">Loading products…</p>}

      {isError && (
        <div className="py-8 text-center">
          <p className="text-sm text-gray-500">Couldn't load products.</p>
          <button type="button" onClick={() => refetch()} className="mt-2 text-sm underline">
            Try again
          </button>
        </div>
      )}

      {!isLoading && !isError && data.items.length === 0 && (
        <p className="py-8 text-center text-sm text-gray-500">No products match.</p>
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
