import { mergeCart } from "../../api/cart.js";
import { useCartStore } from "../../store/cartStore.js";
import { CART_QUERY_KEY } from "./useCart.js";

export async function mergeGuestCartOnAuth(queryClient) {
  const guestItems = useCartStore.getState().items;

  if (guestItems.length === 0) {
    queryClient.invalidateQueries({ queryKey: CART_QUERY_KEY });
    return;
  }

  try {
    const cart = await mergeCart(
      guestItems.map((item) => ({ variant_id: item.variantId, quantity: item.quantity }))
    );
    queryClient.setQueryData(CART_QUERY_KEY, cart);
    useCartStore.getState().clear();
  } catch {
    queryClient.invalidateQueries({ queryKey: CART_QUERY_KEY });
  }
}
