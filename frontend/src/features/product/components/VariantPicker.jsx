import { useMemo, useState } from "react";
import { useCart } from "../../cart/useCart.js";
import ColorSwatches from "./ColorSwatches.jsx";
import SizeSelector from "./SizeSelector.jsx";

const LOW_STOCK_THRESHOLD = 5;

function primaryImageUrl(images) {
  if (!images || images.length === 0) return null;
  return [...images].sort((a, b) => a.position - b.position)[0].url;
}

function VariantPicker({ product, variants }) {
  const { addItem } = useCart();
  const [selectedColor, setSelectedColor] = useState(null);
  const [selectedSize, setSelectedSize] = useState(null);
  const [status, setStatus] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);

  const colors = useMemo(() => {
    const seen = new Map();
    for (const variant of variants) {
      if (!seen.has(variant.color)) seen.set(variant.color, variant.color_hex);
    }
    return Array.from(seen, ([name, hex]) => ({ name, hex }));
  }, [variants]);

  const sizes = useMemo(() => Array.from(new Set(variants.map((v) => v.size))), [variants]);

  const selectedVariant = useMemo(() => {
    if (!selectedColor || !selectedSize) return null;
    return variants.find((v) => v.color === selectedColor && v.size === selectedSize) ?? null;
  }, [variants, selectedColor, selectedSize]);

  function handleSelectColor(color) {
    setSelectedColor(color);
    if (selectedSize) {
      const stillValid = variants.some(
        (v) => v.color === color && v.size === selectedSize && v.stock_quantity > 0
      );
      if (!stillValid) setSelectedSize(null);
    }
  }

  function sizeState(size) {
    if (!selectedColor) return "enabled";
    const variant = variants.find((v) => v.color === selectedColor && v.size === size);
    if (!variant) return "unavailable";
    if (variant.stock_quantity === 0) return "out-of-stock";
    return "enabled";
  }

  function handleAddToCart() {
    if (!selectedVariant) return;
    setStatus("pending");
    setErrorMessage(null);

    addItem(
      {
        variantId: selectedVariant.id,
        quantity: 1,
        product: {
          id: product.id,
          slug: product.slug,
          name: product.name,
          priceCents: product.price_cents,
          currency: product.currency,
          imageUrl: primaryImageUrl(product.images),
        },
        variant: {
          size: selectedVariant.size,
          color: selectedVariant.color,
          stockQuantity: selectedVariant.stock_quantity,
        },
      },
      {
        onSuccess: () => {
          setStatus("added");
          window.setTimeout(() => setStatus(null), 2000);
        },
        onError: (error) => {
          setStatus("error");
          setErrorMessage(error?.message || "Could not add to cart");
        },
      }
    );
  }

  const lowStock =
    selectedVariant && selectedVariant.stock_quantity > 0 && selectedVariant.stock_quantity <= LOW_STOCK_THRESHOLD;

  return (
    <div className="mt-6 space-y-6">
      <ColorSwatches colors={colors} selected={selectedColor} onSelect={handleSelectColor} />
      <SizeSelector sizes={sizes} selected={selectedSize} getState={sizeState} onSelect={setSelectedSize} />

      {lowStock && (
        <p className="animate-fade-in text-sm text-amber-600">Only {selectedVariant.stock_quantity} left</p>
      )}

      <button
        type="button"
        disabled={!selectedColor || !selectedSize || status === "pending"}
        onClick={handleAddToCart}
        className={`w-full rounded bg-black px-4 py-2.5 text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-50 ${
          status === "added" ? "animate-scale-in" : ""
        }`}
      >
        {status === "pending" ? "Adding…" : status === "added" ? "Added ✓" : "Add to cart"}
      </button>

      {status === "error" && <p className="animate-fade-in text-sm text-red-600">{errorMessage}</p>}
    </div>
  );
}

export default VariantPicker;
