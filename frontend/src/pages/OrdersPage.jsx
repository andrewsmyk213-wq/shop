import { Link } from "react-router-dom";
import EmptyState from "../components/EmptyState.jsx";
import ErrorState from "../components/ErrorState.jsx";
import LoadingState from "../components/LoadingState.jsx";
import { useOrdersQuery } from "../features/orders/useOrdersQuery.js";
import OrderListItem from "../features/orders/components/OrderListItem.jsx";
import { usePageMeta } from "../hooks/usePageMeta.js";

function OrdersPage() {
  const { data, isLoading, isError, refetch } = useOrdersQuery();

  usePageMeta("Order history", "View your past orders and their status.");

  return (
    <div className="mx-auto max-w-3xl px-4 py-10 animate-fade-in">
      <h1 className="text-xl font-semibold">Order history</h1>

      {isLoading && <LoadingState message="Loading orders…" />}

      {isError && (
        <div className="mt-6">
          <ErrorState message="Couldn't load your orders." onRetry={refetch} />
        </div>
      )}

      {!isLoading && !isError && data.items.length === 0 && (
        <div className="mt-6">
          <EmptyState
            title="You haven't placed any orders yet"
            action={
              <Link
                to="/"
                className="mt-4 rounded border border-gray-300 px-4 py-2.5 text-sm font-medium transition-all duration-200 hover:-translate-y-0.5 hover:bg-gray-50 active:translate-y-0"
              >
                Start shopping
              </Link>
            }
          />
        </div>
      )}

      {!isLoading && !isError && data.items.length > 0 && (
        <div className="mt-6 space-y-3">
          {data.items.map((order) => (
            <OrderListItem key={order.id} order={order} />
          ))}
        </div>
      )}
    </div>
  );
}

export default OrdersPage;
