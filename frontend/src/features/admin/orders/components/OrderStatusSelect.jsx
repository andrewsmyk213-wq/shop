import { useState } from "react";
import { useUpdateOrderStatusMutation } from "../useAdminOrder.js";

// Mirrors ALLOWED_TRANSITIONS in backend app/services/admin_orders.py — for UX only,
// the backend is the source of truth and re-validates on submit.
const ALLOWED_TRANSITIONS = {
  pending_payment: ["paid", "payment_failed", "cancelled"],
  paid: ["processing", "cancelled"],
  processing: ["shipped", "cancelled"],
  shipped: ["delivered"],
  delivered: [],
  cancelled: [],
  payment_failed: [],
};

const STATUS_LABELS = {
  pending_payment: "Pending payment",
  paid: "Paid",
  processing: "Processing",
  shipped: "Shipped",
  delivered: "Delivered",
  cancelled: "Cancelled",
  payment_failed: "Payment failed",
};

function OrderStatusSelect({ orderId, currentStatus }) {
  const options = ALLOWED_TRANSITIONS[currentStatus] ?? [];
  const [selected, setSelected] = useState(options[0] ?? "");
  const [error, setError] = useState(null);
  const mutation = useUpdateOrderStatusMutation(orderId);

  function handleSubmit(event) {
    event.preventDefault();
    setError(null);
    mutation.mutate(selected, { onError: (err) => setError(err.message) });
  }

  if (options.length === 0) {
    return <p className="text-sm text-gray-500">No further status changes are available for this order.</p>;
  }

  return (
    <form onSubmit={handleSubmit} className="flex items-center gap-2">
      <select
        value={selected}
        onChange={(e) => setSelected(e.target.value)}
        className="rounded border border-gray-300 px-2 py-1.5 text-sm"
      >
        {options.map((status) => (
          <option key={status} value={status}>
            {STATUS_LABELS[status]}
          </option>
        ))}
      </select>
      <button
        type="submit"
        disabled={mutation.isPending}
        className="rounded bg-black px-3 py-1.5 text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98] disabled:opacity-50"
      >
        Update status
      </button>
      {error && <p className="text-sm text-red-600">{error}</p>}
    </form>
  );
}

export default OrderStatusSelect;
