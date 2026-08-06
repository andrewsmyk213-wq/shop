import { Link } from "react-router-dom";
import { useCartUiStore } from "../../../store/cartUiStore.js";
import { useCart } from "../useCart.js";
import CartLineItem from "./CartLineItem.jsx";

function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function CartDrawer() {
  const isOpen = useCartUiStore((state) => state.isOpen);
  const close = useCartUiStore((state) => state.close);
  const { items, subtotalCents, currency, isLoading, isError, refetch, updateQuantity, removeItem } = useCart();

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div className="absolute inset-0 bg-black/40" onClick={close} aria-hidden="true" />

      <div className="relative flex h-full w-full max-w-md flex-col bg-white shadow-xl">
        <div className="flex items-center justify-between border-b border-gray-200 px-4 py-4">
          <h2 className="text-lg font-semibold">Your Cart</h2>
          <button type="button" onClick={close} aria-label="Close cart" className="text-2xl leading-none">
            &times;
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-4">
          {isLoading && <p className="py-8 text-center text-sm text-gray-500">Loading cart…</p>}

          {isError && (
            <div className="py-8 text-center">
              <p className="text-sm text-gray-500">Couldn't load your cart.</p>
              <button type="button" onClick={() => refetch()} className="mt-2 text-sm underline">
                Try again
              </button>
            </div>
          )}

          {!isLoading && !isError && items.length === 0 && (
            <p className="py-8 text-center text-sm text-gray-500">Your cart is empty.</p>
          )}

          {!isLoading && !isError && items.length > 0 && (
            <ul className="divide-y divide-gray-100">
              {items.map((line) => (
                <CartLineItem
                  key={line.itemId ?? `guest-${line.variantId}`}
                  line={line}
                  onUpdateQuantity={updateQuantity}
                  onRemove={removeItem}
                />
              ))}
            </ul>
          )}
        </div>

        {!isLoading && !isError && items.length > 0 && (
          <div className="border-t border-gray-200 px-4 py-4">
            <div className="flex items-center justify-between text-sm font-medium">
              <span>Subtotal</span>
              <span>{formatPrice(subtotalCents, currency)}</span>
            </div>
            <Link
              to="/checkout"
              onClick={close}
              className="mt-3 block w-full rounded bg-black py-2.5 text-center text-sm font-medium text-white"
            >
              Checkout
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}

export default CartDrawer;
