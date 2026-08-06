import { Link, useParams } from "react-router-dom";
import ErrorState from "../components/ErrorState.jsx";
import LoadingState from "../components/LoadingState.jsx";
import { useOrderQuery } from "../features/orders/useOrderQuery.js";
import OrderStatusBadge from "../features/orders/components/OrderStatusBadge.jsx";
import { usePageMeta } from "../hooks/usePageMeta.js";

function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function formatDate(isoString) {
  return new Date(isoString).toLocaleString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

function OrderPage() {
  const { id } = useParams();
  const { data: order, isLoading, isError, refetch } = useOrderQuery(id);

  usePageMeta(order ? `Order #${order.id}` : "Order", "View your order details, shipping address, and status.");

  if (isLoading) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10 animate-fade-in">
        <LoadingState message="Loading order…" />
      </div>
    );
  }

  if (isError) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10 animate-fade-in">
        <ErrorState message="Couldn't load this order." onRetry={refetch} />
      </div>
    );
  }

  const isPaid = order.status === "paid";

  return (
    <div className="mx-auto max-w-3xl px-4 py-10 animate-fade-in">
      {isPaid && (
        <div className="mb-6 rounded border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">
          Thanks for your order! A confirmation has been recorded.
        </div>
      )}

      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-xl font-semibold">Order #{order.id}</h1>
          <p className="mt-1 text-sm text-gray-500">Placed {formatDate(order.created_at)}</p>
        </div>
        <OrderStatusBadge status={order.status} />
      </div>

      <div className="mt-8 grid grid-cols-1 gap-8 sm:grid-cols-2">
        <section>
          <h2 className="text-sm font-semibold">Shipping address</h2>
          <p className="mt-2 text-sm text-gray-600">
            {order.ship_full_name}
            <br />
            {order.ship_line1}
            {order.ship_line2 ? <> {order.ship_line2}</> : null}
            <br />
            {order.ship_city}
            {order.ship_state ? `, ${order.ship_state}` : ""} {order.ship_postal_code}
            <br />
            {order.ship_country}
          </p>
        </section>

        <section>
          <h2 className="text-sm font-semibold">Order total</h2>
          <div className="mt-2 space-y-1 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-600">Subtotal</span>
              <span>{formatPrice(order.subtotal_cents, order.currency)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Shipping</span>
              <span>{formatPrice(order.shipping_cents, order.currency)}</span>
            </div>
            <div className="flex justify-between font-semibold">
              <span>Total</span>
              <span>{formatPrice(order.total_cents, order.currency)}</span>
            </div>
          </div>
        </section>
      </div>

      <section className="mt-8">
        <h2 className="text-sm font-semibold">Items</h2>
        <ul className="mt-3 divide-y divide-gray-100 border-t border-gray-100">
          {order.items.map((item) => (
            <li key={item.id} className="flex items-center justify-between py-3 text-sm">
              <div>
                <p className="font-medium">{item.product_name}</p>
                <p className="text-xs text-gray-500">
                  {item.variant_size} / {item.variant_color} · Qty {item.quantity}
                </p>
              </div>
              <p>{formatPrice(item.line_total_cents, item.currency ?? order.currency)}</p>
            </li>
          ))}
        </ul>
      </section>

      <Link to="/orders" className="mt-8 inline-block text-sm font-medium underline">
        View order history
      </Link>
    </div>
  );
}

export default OrderPage;
