import { useState } from "react";
import EmptyState from "../../components/EmptyState.jsx";
import ErrorState from "../../components/ErrorState.jsx";
import LoadingState from "../../components/LoadingState.jsx";
import { useAdminOrdersQuery } from "../../features/admin/orders/useAdminOrdersQuery.js";
import AdminOrdersTable from "../../features/admin/orders/components/AdminOrdersTable.jsx";
import Pagination from "../../features/catalog/components/Pagination.jsx";
import { usePageMeta } from "../../hooks/usePageMeta.js";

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

  usePageMeta("Admin · Orders", "View and manage all customer orders.");

  function handleStatusChange(event) {
    setStatus(event.target.value);
    setPage(1);
  }

  return (
    <div>
      <div className="mb-4">
        <select
          value={status}
          onChange={handleStatusChange}
          className="rounded border border-gray-300 px-3 py-2 text-sm"
        >
          {STATUS_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </div>

      {isLoading && <LoadingState message="Loading orders…" />}

      {isError && <ErrorState message="Couldn't load orders." onRetry={refetch} />}

      {!isLoading && !isError && data.items.length === 0 && (
        <EmptyState title="No orders match" message="Try a different status filter." />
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
