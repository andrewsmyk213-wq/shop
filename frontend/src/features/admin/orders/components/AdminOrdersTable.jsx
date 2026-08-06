import { Link } from "react-router-dom";
import OrderStatusBadge from "../../../orders/components/OrderStatusBadge.jsx";

function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function formatDate(isoString) {
  return new Date(isoString).toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
}

function AdminOrdersTable({ orders }) {
  return (
    <div className="overflow-x-auto rounded border border-gray-200">
      <table className="min-w-full divide-y divide-gray-200 text-sm">
        <thead className="bg-gray-50 text-left text-xs font-medium uppercase text-gray-500">
          <tr>
            <th className="px-4 py-2">Order</th>
            <th className="px-4 py-2">Customer</th>
            <th className="px-4 py-2">Date</th>
            <th className="px-4 py-2">Status</th>
            <th className="px-4 py-2">Total</th>
            <th className="px-4 py-2" />
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {orders.map((order) => (
            <tr key={order.id} className="transition-colors duration-150 hover:bg-gray-50">
              <td className="px-4 py-2 font-medium">#{order.id}</td>
              <td className="px-4 py-2 text-gray-600">{order.user_email}</td>
              <td className="px-4 py-2 text-gray-600">{formatDate(order.created_at)}</td>
              <td className="px-4 py-2">
                <OrderStatusBadge status={order.status} />
              </td>
              <td className="px-4 py-2">{formatPrice(order.total_cents, order.currency)}</td>
              <td className="px-4 py-2 text-right">
                <Link to={`/admin/orders/${order.id}`} className="text-sm font-medium underline">
                  View
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default AdminOrdersTable;
