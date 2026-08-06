const SHIPPING_CENTS = 599;

function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function OrderSummary({ items, subtotalCents, currency }) {
  const totalCents = subtotalCents + SHIPPING_CENTS;

  return (
    <div className="rounded-lg border border-gray-200 p-4">
      <h2 className="text-sm font-semibold">Order summary</h2>

      <ul className="mt-3 divide-y divide-gray-100">
        {items.map((item) => (
          <li key={item.itemId ?? item.variantId} className="flex items-center justify-between py-2 text-sm">
            <div>
              <p className="font-medium">{item.productName}</p>
              <p className="text-xs text-gray-500">
                {item.size} / {item.color} · Qty {item.quantity}
              </p>
            </div>
            <p>{formatPrice(item.lineTotalCents, item.currency)}</p>
          </li>
        ))}
      </ul>

      <div className="mt-3 space-y-1 border-t border-gray-200 pt-3 text-sm">
        <div className="flex justify-between">
          <span className="text-gray-600">Subtotal</span>
          <span>{formatPrice(subtotalCents, currency)}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-600">Shipping</span>
          <span>{formatPrice(SHIPPING_CENTS, currency)}</span>
        </div>
        <div className="flex justify-between text-base font-semibold">
          <span>Total</span>
          <span>{formatPrice(totalCents, currency)}</span>
        </div>
      </div>
    </div>
  );
}

export default OrderSummary;
