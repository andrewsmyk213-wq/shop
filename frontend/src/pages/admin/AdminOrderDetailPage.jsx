import { Link, useParams } from "react-router-dom";
import ErrorState from "../../components/ErrorState.jsx";
import LoadingState from "../../components/LoadingState.jsx";
import { useAdminOrderQuery } from "../../features/admin/orders/useAdminOrder.js";
import OrderStatusBadge from "../../features/orders/components/OrderStatusBadge.jsx";
import OrderStatusSelect from "../../features/admin/orders/components/OrderStatusSelect.jsx";
import { usePageMeta } from "../../hooks/usePageMeta.js";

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

function AdminOrderDetailPage() {
  const { id } = useParams();
  const { data: order, isLoading, isError, refetch } = useAdminOrderQuery(id);

  usePageMeta(order ? `Admin · Order #${order.id}` : "Admin · Order", "Manage a customer's order and status.");

  if (isLoading) {
    return <LoadingState message="Loading order…" />;
  }

  if (isError) {
    return <ErrorState message="Couldn't load this order." onRetry={refetch} />;
  }

  return (
    <div>
      <Link to="/admin/orders" className="text-sm font-medium underline">
        ← All orders
      </Link>

      <div className="mt-4 flex items-start justify-between">
        <div>
          <h1 className="text-lg font-semibold">Order #{order.id}</h1>
          <p className="mt-1 text-sm text-gray-500">
            {order.user_email} · Placed {formatDate(order.created_at)}
          </p>
        </div>
        <OrderStatusBadge status={order.status} />
      </div>

      <div className="mt-6">
        <h2 className="text-sm font-semibold">Change status</h2>
        <div className="mt-2">
          <OrderStatusSelect orderId={order.id} currentStatus={order.status} />
        </div>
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
              <p>{formatPrice(item.line_total_cents, order.currency)}</p>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

export default AdminOrderDetailPage;
