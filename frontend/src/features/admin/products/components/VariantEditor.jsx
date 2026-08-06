import { useState } from "react";
import {
  useCreateVariantMutation,
  useDeleteVariantMutation,
  useUpdateVariantMutation,
} from "../useAdminProduct.js";

const EMPTY_VARIANT = { sku: "", size: "", color: "", color_hex: "", stock_quantity: "0" };

function VariantRow({ variant, productId }) {
  const [stock, setStock] = useState(String(variant.stock_quantity));
  const updateMutation = useUpdateVariantMutation(productId);
  const deleteMutation = useDeleteVariantMutation(productId);

  function handleStockBlur() {
    const parsed = Number(stock);
    if (Number.isNaN(parsed) || parsed === variant.stock_quantity) return;
    updateMutation.mutate({ variantId: variant.id, payload: { stock_quantity: parsed } });
  }

  return (
    <tr>
      <td className="px-4 py-2 font-mono text-xs">{variant.sku}</td>
      <td className="px-4 py-2">{variant.size}</td>
      <td className="px-4 py-2">{variant.color}</td>
      <td className="px-4 py-2">
        <input
          type="number"
          min="0"
          value={stock}
          onChange={(e) => setStock(e.target.value)}
          onBlur={handleStockBlur}
          className="w-20 rounded border border-gray-300 px-2 py-1 text-sm"
        />
      </td>
      <td className="px-4 py-2 text-right">
        <button
          type="button"
          onClick={() => deleteMutation.mutate(variant.id)}
          disabled={deleteMutation.isPending}
          className="text-xs text-red-600 hover:underline disabled:opacity-50"
        >
          Remove
        </button>
      </td>
    </tr>
  );
}

function VariantEditor({ productId, variants }) {
  const [newVariant, setNewVariant] = useState(EMPTY_VARIANT);
  const [error, setError] = useState(null);
  const createMutation = useCreateVariantMutation(productId);

  function set(field) {
    return (event) => setNewVariant({ ...newVariant, [field]: event.target.value });
  }

  function handleAdd(event) {
    event.preventDefault();
    setError(null);

    if (!newVariant.sku.trim() || !newVariant.size.trim() || !newVariant.color.trim()) {
      setError("SKU, size, and color are required");
      return;
    }

    createMutation.mutate(
      {
        sku: newVariant.sku,
        size: newVariant.size,
        color: newVariant.color,
        color_hex: newVariant.color_hex || null,
        stock_quantity: Number(newVariant.stock_quantity) || 0,
      },
      {
        onSuccess: () => setNewVariant(EMPTY_VARIANT),
        onError: (err) => setError(err.message),
      }
    );
  }

  return (
    <div>
      <div className="overflow-x-auto rounded border border-gray-200">
        <table className="min-w-full divide-y divide-gray-200 text-sm">
          <thead className="bg-gray-50 text-left text-xs font-medium uppercase text-gray-500">
            <tr>
              <th className="px-4 py-2">SKU</th>
              <th className="px-4 py-2">Size</th>
              <th className="px-4 py-2">Color</th>
              <th className="px-4 py-2">Stock</th>
              <th className="px-4 py-2" />
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {variants.map((variant) => (
              <VariantRow key={variant.id} variant={variant} productId={productId} />
            ))}
            {variants.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-4 text-center text-sm text-gray-500">
                  No variants yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <form onSubmit={handleAdd} className="mt-3 flex flex-wrap items-end gap-2">
        <div>
          <label className="block text-xs font-medium text-gray-600">SKU</label>
          <input value={newVariant.sku} onChange={set("sku")} className="w-32 rounded border border-gray-300 px-2 py-1 text-sm" />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600">Size</label>
          <input value={newVariant.size} onChange={set("size")} className="w-20 rounded border border-gray-300 px-2 py-1 text-sm" />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600">Color</label>
          <input value={newVariant.color} onChange={set("color")} className="w-28 rounded border border-gray-300 px-2 py-1 text-sm" />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600">Color hex</label>
          <input
            value={newVariant.color_hex}
            onChange={set("color_hex")}
            placeholder="#000000"
            className="w-24 rounded border border-gray-300 px-2 py-1 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600">Stock</label>
          <input
            type="number"
            min="0"
            value={newVariant.stock_quantity}
            onChange={set("stock_quantity")}
            className="w-20 rounded border border-gray-300 px-2 py-1 text-sm"
          />
        </div>
        <button
          type="submit"
          disabled={createMutation.isPending}
          className="rounded border border-gray-300 px-3 py-1.5 text-sm font-medium hover:bg-gray-50 disabled:opacity-50"
        >
          Add variant
        </button>
      </form>
      {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
    </div>
  );
}

export default VariantEditor;
