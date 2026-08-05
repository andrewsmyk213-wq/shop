import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { addCartItem, fetchCart, removeCartItem, updateCartItem } from "../../api/cart.js";
import { useCartStore } from "../../store/cartStore.js";
import { useCurrentUser } from "../auth/useCurrentUser.js";

export const CART_QUERY_KEY = ["cart"];

function emptyCart() {
  return { items: [], subtotal_cents: 0, currency: "USD" };
}

function normalizeServerItem(item) {
  return {
    itemId: item.id,
    variantId: item.variant_id,
    productSlug: item.product_slug,
    productName: item.product_name,
    imageUrl: item.image_url,
    size: item.size,
    color: item.color,
    quantity: item.quantity,
    unitPriceCents: item.unit_price_cents,
    lineTotalCents: item.line_total_cents,
    currency: item.currency,
    stockQuantity: item.stock_quantity,
  };
}

function normalizeGuestItem(item) {
  return {
    itemId: null,
    variantId: item.variantId,
    productSlug: item.productSlug,
    productName: item.productName,
    imageUrl: item.imageUrl,
    size: item.size,
    color: item.color,
    quantity: item.quantity,
    unitPriceCents: item.unitPriceCents,
    lineTotalCents: item.unitPriceCents * item.quantity,
    currency: item.currency,
    stockQuantity: item.stockQuantity,
  };
}

function recomputeSubtotal(items) {
  return items.reduce((sum, item) => sum + item.line_total_cents, 0);
}

function applyOptimisticAdd(cart, optimisticLine, quantity) {
  const base = cart ?? emptyCart();
  const existingIndex = base.items.findIndex((item) => item.variant_id === optimisticLine.variant_id);

  let items;
  if (existingIndex >= 0) {
    items = base.items.map((item, index) => {
      if (index !== existingIndex) return item;
      const nextQuantity = item.quantity + quantity;
      return { ...item, quantity: nextQuantity, line_total_cents: item.unit_price_cents * nextQuantity };
    });
  } else {
    items = [
      ...base.items,
      { ...optimisticLine, quantity, line_total_cents: optimisticLine.unit_price_cents * quantity },
    ];
  }

  return {
    ...base,
    items,
    subtotal_cents: recomputeSubtotal(items),
    currency: items[0]?.currency ?? base.currency,
  };
}

function applyOptimisticQuantity(cart, itemId, quantity) {
  if (!cart) return cart;
  const items = cart.items.map((item) =>
    item.id === itemId ? { ...item, quantity, line_total_cents: item.unit_price_cents * quantity } : item
  );
  return { ...cart, items, subtotal_cents: recomputeSubtotal(items) };
}

function applyOptimisticRemove(cart, itemId) {
  if (!cart) return cart;
  const items = cart.items.filter((item) => item.id !== itemId);
  return { ...cart, items, subtotal_cents: recomputeSubtotal(items) };
}

export function useCart() {
  const { data: user } = useCurrentUser();
  const isAuthenticated = Boolean(user);
  const queryClient = useQueryClient();

  const guestItems = useCartStore((state) => state.items);
  const guestAddItem = useCartStore((state) => state.addItem);
  const guestUpdateQuantity = useCartStore((state) => state.updateQuantity);
  const guestRemoveItem = useCartStore((state) => state.removeItem);

  const cartQuery = useQuery({
    queryKey: CART_QUERY_KEY,
    queryFn: fetchCart,
    enabled: isAuthenticated,
  });

  const addMutation = useMutation({
    mutationFn: ({ variantId, quantity }) => addCartItem({ variantId, quantity }),
    onMutate: async ({ variantId, quantity, product, variant }) => {
      await queryClient.cancelQueries({ queryKey: CART_QUERY_KEY });
      const previous = queryClient.getQueryData(CART_QUERY_KEY);
      const optimisticLine = {
        id: -Date.now(),
        variant_id: variantId,
        product_id: product.id,
        product_name: product.name,
        product_slug: product.slug,
        image_url: product.imageUrl,
        size: variant.size,
        color: variant.color,
        unit_price_cents: product.priceCents,
        currency: product.currency,
        stock_quantity: variant.stockQuantity,
      };
      queryClient.setQueryData(CART_QUERY_KEY, (old) => applyOptimisticAdd(old, optimisticLine, quantity));
      return { previous };
    },
    onError: (_error, _variables, context) => {
      if (context) queryClient.setQueryData(CART_QUERY_KEY, context.previous);
    },
    onSuccess: (cart) => {
      queryClient.setQueryData(CART_QUERY_KEY, cart);
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ itemId, quantity }) => updateCartItem(itemId, quantity),
    onMutate: async ({ itemId, quantity }) => {
      await queryClient.cancelQueries({ queryKey: CART_QUERY_KEY });
      const previous = queryClient.getQueryData(CART_QUERY_KEY);
      queryClient.setQueryData(CART_QUERY_KEY, (old) => applyOptimisticQuantity(old, itemId, quantity));
      return { previous };
    },
    onError: (_error, _variables, context) => {
      if (context) queryClient.setQueryData(CART_QUERY_KEY, context.previous);
    },
    onSuccess: (cart) => {
      queryClient.setQueryData(CART_QUERY_KEY, cart);
    },
  });

  const removeMutation = useMutation({
    mutationFn: ({ itemId }) => removeCartItem(itemId),
    onMutate: async ({ itemId }) => {
      await queryClient.cancelQueries({ queryKey: CART_QUERY_KEY });
      const previous = queryClient.getQueryData(CART_QUERY_KEY);
      queryClient.setQueryData(CART_QUERY_KEY, (old) => applyOptimisticRemove(old, itemId));
      return { previous };
    },
    onError: (_error, _variables, context) => {
      if (context) queryClient.setQueryData(CART_QUERY_KEY, context.previous);
    },
    onSuccess: (cart) => {
      queryClient.setQueryData(CART_QUERY_KEY, cart);
    },
  });

  const items = isAuthenticated
    ? (cartQuery.data?.items ?? []).map(normalizeServerItem)
    : guestItems.map(normalizeGuestItem);

  const subtotalCents = items.reduce((sum, item) => sum + item.lineTotalCents, 0);
  const currency = items[0]?.currency ?? "USD";
  const itemCount = items.reduce((sum, item) => sum + item.quantity, 0);

  function addItem({ variantId, quantity, product, variant }, callbacks = {}) {
    if (isAuthenticated) {
      addMutation.mutate({ variantId, quantity, product, variant }, callbacks);
      return;
    }

    guestAddItem(
      {
        variantId,
        productId: product.id,
        productSlug: product.slug,
        productName: product.name,
        imageUrl: product.imageUrl,
        size: variant.size,
        color: variant.color,
        unitPriceCents: product.priceCents,
        currency: product.currency,
        stockQuantity: variant.stockQuantity,
      },
      quantity
    );
    callbacks.onSuccess?.();
  }

  function updateQuantity(line, quantity, callbacks = {}) {
    if (isAuthenticated) {
      updateMutation.mutate({ itemId: line.itemId, quantity }, callbacks);
      return;
    }

    guestUpdateQuantity(line.variantId, quantity);
    callbacks.onSuccess?.();
  }

  function removeItem(line, callbacks = {}) {
    if (isAuthenticated) {
      removeMutation.mutate({ itemId: line.itemId }, callbacks);
      return;
    }

    guestRemoveItem(line.variantId);
    callbacks.onSuccess?.();
  }

  return {
    items,
    subtotalCents,
    currency,
    itemCount,
    isLoading: isAuthenticated && cartQuery.isLoading,
    isError: isAuthenticated && cartQuery.isError,
    refetch: cartQuery.refetch,
    addItem,
    updateQuantity,
    removeItem,
  };
}
