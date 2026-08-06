import { useState } from "react";
import { useAddImageMutation, useRemoveImageMutation, useReorderImagesMutation } from "../useAdminProduct.js";

const EMPTY_IMAGE = { url: "", alt_text: "", variant_id: "" };

function ImageEditor({ productId, images, variants }) {
  const [newImage, setNewImage] = useState(EMPTY_IMAGE);
  const [error, setError] = useState(null);
  const addMutation = useAddImageMutation(productId);
  const removeMutation = useRemoveImageMutation(productId);
  const reorderMutation = useReorderImagesMutation(productId);

  const sorted = [...images].sort((a, b) => a.position - b.position);

  function set(field) {
    return (event) => setNewImage({ ...newImage, [field]: event.target.value });
  }

  function handleAdd(event) {
    event.preventDefault();
    setError(null);

    if (!newImage.url.trim()) {
      setError("Image URL is required");
      return;
    }

    addMutation.mutate(
      {
        url: newImage.url,
        alt_text: newImage.alt_text || null,
        variant_id: newImage.variant_id ? Number(newImage.variant_id) : null,
      },
      {
        onSuccess: () => setNewImage(EMPTY_IMAGE),
        onError: (err) => setError(err.message),
      }
    );
  }

  function move(index, direction) {
    const targetIndex = index + direction;
    if (targetIndex < 0 || targetIndex >= sorted.length) return;

    const reordered = [...sorted];
    [reordered[index], reordered[targetIndex]] = [reordered[targetIndex], reordered[index]];
    reorderMutation.mutate(reordered.map((image) => image.id));
  }

  return (
    <div>
      <ul className="divide-y divide-gray-100 rounded border border-gray-200">
        {sorted.map((image, index) => (
          <li key={image.id} className="flex items-center gap-3 px-4 py-3">
            <img src={image.url} alt={image.alt_text ?? ""} className="h-16 w-16 rounded object-cover" />
            <div className="flex-1 text-sm">
              <p className="break-all text-gray-700">{image.url}</p>
              {image.variant_id && <p className="text-xs text-gray-500">Variant #{image.variant_id}</p>}
            </div>
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => move(index, -1)}
                disabled={index === 0 || reorderMutation.isPending}
                aria-label="Move up"
                className="h-6 w-6 rounded border border-gray-300 text-xs hover:bg-gray-50 disabled:opacity-30 disabled:hover:bg-transparent"
              >
                ↑
              </button>
              <button
                type="button"
                onClick={() => move(index, 1)}
                disabled={index === sorted.length - 1 || reorderMutation.isPending}
                aria-label="Move down"
                className="h-6 w-6 rounded border border-gray-300 text-xs hover:bg-gray-50 disabled:opacity-30 disabled:hover:bg-transparent"
              >
                ↓
              </button>
              <button
                type="button"
                onClick={() => removeMutation.mutate(image.id)}
                disabled={removeMutation.isPending}
                className="ml-2 text-xs text-red-600 hover:underline disabled:opacity-50"
              >
                Remove
              </button>
            </div>
          </li>
        ))}
        {sorted.length === 0 && (
          <li className="px-4 py-4 text-center text-sm text-gray-500">No images yet.</li>
        )}
      </ul>

      <form onSubmit={handleAdd} className="mt-3 flex flex-wrap items-end gap-2">
        <div className="flex-1">
          <label className="block text-xs font-medium text-gray-600">Image URL</label>
          <input
            value={newImage.url}
            onChange={set("url")}
            placeholder="https://…"
            className="w-full rounded border border-gray-300 px-2 py-1 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600">Alt text</label>
          <input value={newImage.alt_text} onChange={set("alt_text")} className="w-40 rounded border border-gray-300 px-2 py-1 text-sm" />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600">Variant (optional)</label>
          <select value={newImage.variant_id} onChange={set("variant_id")} className="rounded border border-gray-300 px-2 py-1 text-sm">
            <option value="">None</option>
            {variants.map((variant) => (
              <option key={variant.id} value={variant.id}>
                {variant.size} / {variant.color}
              </option>
            ))}
          </select>
        </div>
        <button
          type="submit"
          disabled={addMutation.isPending}
          className="rounded border border-gray-300 px-3 py-1.5 text-sm font-medium hover:bg-gray-50 disabled:opacity-50"
        >
          Add image
        </button>
      </form>
      {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
    </div>
  );
}

export default ImageEditor;
