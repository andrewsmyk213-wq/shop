import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useNavigate, useParams } from "react-router-dom";
import { fetchCategories } from "../../api/categories.js";
import ErrorState from "../../components/ErrorState.jsx";
import LoadingState from "../../components/LoadingState.jsx";
import {
  useAdminProductQuery,
  useCreateProductMutation,
  useDeleteProductMutation,
  useUpdateProductMutation,
} from "../../features/admin/products/useAdminProduct.js";
import VariantEditor from "../../features/admin/products/components/VariantEditor.jsx";
import ImageEditor from "../../features/admin/products/components/ImageEditor.jsx";
import { usePageMeta } from "../../hooks/usePageMeta.js";

const EMPTY_FORM = {
  name: "",
  slug: "",
  description: "",
  brand: "",
  price_cents: "",
  currency: "USD",
  category_id: "",
  is_active: true,
};

function flattenCategories(nodes, depth = 0) {
  return nodes.flatMap((node) => [
    { id: node.id, label: `${"— ".repeat(depth)}${node.name}` },
    ...flattenCategories(node.children ?? [], depth + 1),
  ]);
}

function productToForm(product) {
  return {
    name: product.name,
    slug: product.slug,
    description: product.description ?? "",
    brand: product.brand ?? "",
    price_cents: String(product.price_cents),
    currency: product.currency,
    category_id: String(product.category_id),
    is_active: product.is_active,
  };
}

function AdminProductFormPage() {
  const { id } = useParams();
  const isNew = id === undefined;
  const navigate = useNavigate();

  const categoriesQuery = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });
  const productQuery = useAdminProductQuery(isNew ? null : id);
  const createMutation = useCreateProductMutation();
  const updateMutation = useUpdateProductMutation(id);
  const deleteMutation = useDeleteProductMutation(id);

  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState(null);

  usePageMeta(isNew ? "Admin · New product" : "Admin · Edit product", "Manage product details, variants, and images.");

  useEffect(() => {
    if (productQuery.data) setForm(productToForm(productQuery.data));
  }, [productQuery.data]);

  function set(field) {
    return (event) => {
      const value = event.target.type === "checkbox" ? event.target.checked : event.target.value;
      setForm({ ...form, [field]: value });
    };
  }

  function handleSubmit(event) {
    event.preventDefault();
    setError(null);

    const payload = {
      name: form.name,
      slug: form.slug,
      description: form.description || null,
      brand: form.brand || null,
      price_cents: Math.round(Number(form.price_cents)),
      currency: form.currency,
      category_id: Number(form.category_id),
      is_active: form.is_active,
    };

    if (!payload.name.trim() || !payload.slug.trim() || !payload.category_id || Number.isNaN(payload.price_cents)) {
      setError("Name, slug, category, and a valid price are required");
      return;
    }

    if (isNew) {
      createMutation.mutate(payload, {
        onSuccess: (product) => navigate(`/admin/products/${product.id}`),
        onError: (err) => setError(err.message),
      });
    } else {
      updateMutation.mutate(payload, { onError: (err) => setError(err.message) });
    }
  }

  function handleDelete() {
    deleteMutation.mutate(undefined, { onError: (err) => setError(err.message) });
  }

  if (!isNew && productQuery.isLoading) {
    return <LoadingState message="Loading product…" />;
  }

  if (!isNew && productQuery.isError) {
    return <ErrorState message="Couldn't load this product." onRetry={() => productQuery.refetch()} />;
  }

  const categoryOptions = categoriesQuery.data ? flattenCategories(categoriesQuery.data) : [];
  const product = productQuery.data;

  return (
    <div>
      <h1 className="text-lg font-semibold">{isNew ? "New product" : `Edit: ${product?.name ?? ""}`}</h1>

      <form onSubmit={handleSubmit} className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label className="block text-sm font-medium">Name</label>
          <input value={form.name} onChange={set("name")} className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium">Slug</label>
          <input value={form.slug} onChange={set("slug")} className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium">Brand</label>
          <input value={form.brand} onChange={set("brand")} className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="block text-sm font-medium">Category</label>
          <select
            value={form.category_id}
            onChange={set("category_id")}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          >
            <option value="">Select a category</option>
            {categoryOptions.map((option) => (
              <option key={option.id} value={option.id}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium">Price (cents)</label>
          <input
            type="number"
            min="0"
            value={form.price_cents}
            onChange={set("price_cents")}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium">Currency</label>
          <input
            value={form.currency}
            onChange={set("currency")}
            maxLength={3}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm uppercase"
          />
        </div>
        <div className="sm:col-span-2">
          <label className="block text-sm font-medium">Description</label>
          <textarea
            value={form.description}
            onChange={set("description")}
            rows={4}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
        </div>
        <div className="flex items-center gap-2">
          <input id="is_active" type="checkbox" checked={form.is_active} onChange={set("is_active")} />
          <label htmlFor="is_active" className="text-sm font-medium">
            Active (visible in the store)
          </label>
        </div>

        {error && <p className="sm:col-span-2 text-sm text-red-600">{error}</p>}

        <div className="flex items-center gap-3 sm:col-span-2">
          <button
            type="submit"
            disabled={createMutation.isPending || updateMutation.isPending}
            className="rounded bg-black px-4 py-2.5 text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98] disabled:opacity-50"
          >
            {isNew ? "Create product" : "Save changes"}
          </button>
          {!isNew && product?.is_active && (
            <button
              type="button"
              onClick={handleDelete}
              disabled={deleteMutation.isPending}
              className="text-sm text-red-600 hover:underline disabled:opacity-50"
            >
              Deactivate product
            </button>
          )}
        </div>
      </form>

      {!isNew && product && (
        <div className="mt-10 space-y-10">
          <section>
            <h2 className="text-sm font-semibold">Variants</h2>
            <div className="mt-3">
              <VariantEditor productId={product.id} variants={product.variants} />
            </div>
          </section>

          <section>
            <h2 className="text-sm font-semibold">Images</h2>
            <div className="mt-3">
              <ImageEditor productId={product.id} images={product.images} variants={product.variants} />
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

export default AdminProductFormPage;
