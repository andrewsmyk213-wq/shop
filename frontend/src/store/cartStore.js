import { create } from "zustand";
import { persist } from "zustand/middleware";

export const useCartStore = create(
  persist(
    (set) => ({
      items: [],

      addItem: (line, quantity) => {
        set((state) => {
          const existing = state.items.find((item) => item.variantId === line.variantId);

          if (existing) {
            const cappedQuantity = Math.min(existing.quantity + quantity, line.stockQuantity);
            return {
              items: state.items.map((item) =>
                item.variantId === line.variantId ? { ...item, quantity: cappedQuantity } : item
              ),
            };
          }

          const cappedQuantity = Math.min(Math.max(quantity, 1), line.stockQuantity);
          if (cappedQuantity <= 0) return state;
          return { items: [...state.items, { ...line, quantity: cappedQuantity }] };
        });
      },

      updateQuantity: (variantId, quantity) => {
        set((state) => ({
          items: state.items.map((item) =>
            item.variantId === variantId
              ? { ...item, quantity: Math.min(Math.max(quantity, 1), item.stockQuantity) }
              : item
          ),
        }));
      },

      removeItem: (variantId) => {
        set((state) => ({ items: state.items.filter((item) => item.variantId !== variantId) }));
      },

      clear: () => set({ items: [] }),
    }),
    { name: "shop-guest-cart" }
  )
);
