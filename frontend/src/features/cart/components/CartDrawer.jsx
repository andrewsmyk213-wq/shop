import { Link } from "react-router-dom";
import Drawer from "../../../components/Drawer.jsx";
import EmptyState from "../../../components/EmptyState.jsx";
import ErrorState from "../../../components/ErrorState.jsx";
import LoadingState from "../../../components/LoadingState.jsx";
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

  return (
    <Drawer isOpen={isOpen} onClose={close} title="Your Cart">
      <div className="flex-1 overflow-y-auto px-4">
        {isLoading && <LoadingState message="Loading cart…" />}

        {isError && <ErrorState message="Couldn't load your cart." onRetry={refetch} />}

        {!isLoading && !isError && items.length === 0 && <EmptyState title="Your cart is empty" />}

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
            className="mt-3 block w-full rounded bg-black py-2.5 text-center text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98]"
          >
            Checkout
          </Link>
        </div>
      )}
    </Drawer>
  );
}

export default CartDrawer;
