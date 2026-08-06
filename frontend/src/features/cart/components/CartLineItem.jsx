function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function CartLineItem({ line, onUpdateQuantity, onRemove }) {
  const atMaxStock = line.quantity >= line.stockQuantity;

  return (
    <li className="flex animate-fade-slide-up gap-3 py-4">
      <div className="h-20 w-20 flex-shrink-0 overflow-hidden rounded bg-gray-100">
        {line.imageUrl ? (
          <img src={line.imageUrl} alt={line.productName} className="h-full w-full object-cover" />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-xs text-gray-400">No image</div>
        )}
      </div>

      <div className="flex flex-1 flex-col justify-between">
        <div>
          <p className="text-sm font-medium">{line.productName}</p>
          <p className="mt-0.5 text-xs text-gray-500">
            {line.size} / {line.color}
          </p>
        </div>

        <div className="mt-2 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => onUpdateQuantity(line, line.quantity - 1)}
              disabled={line.quantity <= 1}
              aria-label="Decrease quantity"
              className="h-6 w-6 rounded border border-gray-300 text-sm leading-none transition-all duration-150 hover:border-black hover:bg-gray-50 active:scale-90 disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:border-gray-300 disabled:hover:bg-transparent"
            >
              −
            </button>
            <span className="w-6 text-center text-sm">{line.quantity}</span>
            <button
              type="button"
              onClick={() => onUpdateQuantity(line, line.quantity + 1)}
              disabled={atMaxStock}
              aria-label="Increase quantity"
              title={atMaxStock ? "No more in stock" : undefined}
              className="h-6 w-6 rounded border border-gray-300 text-sm leading-none transition-all duration-150 hover:border-black hover:bg-gray-50 active:scale-90 disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:border-gray-300 disabled:hover:bg-transparent"
            >
              +
            </button>
          </div>

          <button
            type="button"
            onClick={() => onRemove(line)}
            className="text-xs text-gray-500 hover:text-black"
          >
            Remove
          </button>
        </div>
      </div>
    </li>
  );
}

export default CartLineItem;
