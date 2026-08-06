import { Link } from "react-router-dom";
import OrderStatusBadge from "./OrderStatusBadge.jsx";

function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function formatDate(isoString) {
  return new Date(isoString).toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
}

function OrderListItem({ order }) {
  return (
    <Link
      to={`/orders/${order.id}`}
      className="flex items-center justify-between rounded-lg border border-gray-200 px-4 py-4 shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:border-gray-300 hover:shadow-elevated"
    >
      <div>
        <p className="text-sm font-medium">Order #{order.id}</p>
        <p className="mt-0.5 text-xs text-gray-500">
          {formatDate(order.created_at)} · {order.item_count} item{order.item_count === 1 ? "" : "s"}
        </p>
      </div>

      <div className="flex items-center gap-4">
        <OrderStatusBadge status={order.status} />
        <p className="w-20 text-right text-sm font-medium">{formatPrice(order.total_cents, order.currency)}</p>
      </div>
    </Link>
  );
}

export default OrderListItem;
