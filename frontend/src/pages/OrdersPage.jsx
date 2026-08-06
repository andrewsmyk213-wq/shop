import { Link } from "react-router-dom";
import { useOrdersQuery } from "../features/orders/useOrdersQuery.js";
import OrderListItem from "../features/orders/components/OrderListItem.jsx";

function OrdersPage() {
  const { data, isLoading, isError, refetch } = useOrdersQuery();

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-xl font-semibold">Order history</h1>

      {isLoading && <p className="mt-8 text-center text-sm text-gray-500">Loading orders…</p>}

      {isError && (
        <div className="mt-8 text-center">
          <p className="text-sm text-gray-500">Couldn't load your orders.</p>
          <button type="button" onClick={() => refetch()} className="mt-2 text-sm underline">
            Try again
          </button>
        </div>
      )}

      {!isLoading && !isError && data.items.length === 0 && (
        <div className="mt-8 text-center">
          <p className="text-sm text-gray-500">You haven't placed any orders yet.</p>
          <Link to="/" className="mt-2 inline-block text-sm font-medium underline">
            Start shopping
          </Link>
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
