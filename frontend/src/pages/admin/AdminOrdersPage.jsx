import { useState } from "react";
import { useAdminOrdersQuery } from "../../features/admin/orders/useAdminOrdersQuery.js";
import AdminOrdersTable from "../../features/admin/orders/components/AdminOrdersTable.jsx";
import Pagination from "../../features/catalog/components/Pagination.jsx";

const PAGE_SIZE = 20;

const STATUS_OPTIONS = [
  { value: "", label: "All statuses" },
  { value: "pending_payment", label: "Pending payment" },
  { value: "paid", label: "Paid" },
  { value: "processing", label: "Processing" },
  { value: "shipped", label: "Shipped" },
  { value: "delivered", label: "Delivered" },
  { value: "cancelled", label: "Cancelled" },
  { value: "payment_failed", label: "Payment failed" },
];

function AdminOrdersPage() {
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);

  const { data, isLoading, isError, refetch } = useAdminOrdersQuery({
    status: status || undefined,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  });

  function handleStatusChange(event) {
    setStatus(event.target.value);
    setPage(1);
  }

  return (
    <div>
      <div className="mb-4">
        <select value={status} onChange={handleStatusChange} className="rounded border px-3 py-2 text-sm">
          {STATUS_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </div>

      {isLoading && <p className="py-8 text-center text-sm text-gray-500">Loading orders…</p>}

      {isError && (
        <div className="py-8 text-center">
          <p className="text-sm text-gray-500">Couldn't load orders.</p>
          <button type="button" onClick={() => refetch()} className="mt-2 text-sm underline">
            Try again
          </button>
        </div>
      )}

      {!isLoading && !isError && data.items.length === 0 && (
        <p className="py-8 text-center text-sm text-gray-500">No orders match.</p>
      )}

      {!isLoading && !isError && data.items.length > 0 && (
        <>
          <AdminOrdersTable orders={data.items} />
          <Pagination page={page} pageSize={PAGE_SIZE} total={data.total} onPageChange={setPage} />
        </>
      )}
    </div>
  );
}

export default AdminOrdersPage;
