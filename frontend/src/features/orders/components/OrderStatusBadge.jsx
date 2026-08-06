const STATUS_STYLES = {
  pending_payment: { label: "Pending payment", className: "bg-yellow-50 text-yellow-700 border-yellow-200" },
  paid: { label: "Paid", className: "bg-green-50 text-green-700 border-green-200" },
  processing: { label: "Processing", className: "bg-blue-50 text-blue-700 border-blue-200" },
  shipped: { label: "Shipped", className: "bg-blue-50 text-blue-700 border-blue-200" },
  delivered: { label: "Delivered", className: "bg-green-50 text-green-700 border-green-200" },
  cancelled: { label: "Cancelled", className: "bg-gray-100 text-gray-600 border-gray-200" },
  payment_failed: { label: "Payment failed", className: "bg-red-50 text-red-700 border-red-200" },
};

function OrderStatusBadge({ status }) {
  const style = STATUS_STYLES[status] ?? { label: status, className: "bg-gray-100 text-gray-600 border-gray-200" };

  return (
    <span className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-medium ${style.className}`}>
      {style.label}
    </span>
  );
}

export default OrderStatusBadge;
