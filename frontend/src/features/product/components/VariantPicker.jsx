import { useMemo, useState } from "react";
import ColorSwatches from "./ColorSwatches.jsx";
import SizeSelector from "./SizeSelector.jsx";

const LOW_STOCK_THRESHOLD = 5;

function VariantPicker({ variants }) {
  const [selectedColor, setSelectedColor] = useState(null);
  const [selectedSize, setSelectedSize] = useState(null);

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
    console.log("Add to cart - variant id:", selectedVariant.id);
  }

  const lowStock =
    selectedVariant && selectedVariant.stock_quantity > 0 && selectedVariant.stock_quantity <= LOW_STOCK_THRESHOLD;

  return (
    <div className="mt-6 space-y-6">
      <ColorSwatches colors={colors} selected={selectedColor} onSelect={handleSelectColor} />
      <SizeSelector sizes={sizes} selected={selectedSize} getState={sizeState} onSelect={setSelectedSize} />

      {lowStock && <p className="text-sm text-amber-600">Only {selectedVariant.stock_quantity} left</p>}

      <button
        type="button"
        disabled={!selectedColor || !selectedSize}
        onClick={handleAddToCart}
        className="w-full rounded bg-black py-3 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-40"
      >
        Add to cart
      </button>
    </div>
  );
}

export default VariantPicker;
