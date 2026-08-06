import { useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchCategories } from "../api/categories.js";
import ErrorState from "../components/ErrorState.jsx";
import { useProductQuery } from "../features/product/useProductQuery.js";
import { buildBreadcrumb } from "../features/product/buildBreadcrumb.js";
import Breadcrumb from "../features/product/components/Breadcrumb.jsx";
import ImageGallery from "../features/product/components/ImageGallery.jsx";
import ProductInfo from "../features/product/components/ProductInfo.jsx";
import VariantPicker from "../features/product/components/VariantPicker.jsx";
import ProductDetailSkeleton from "../features/product/components/ProductDetailSkeleton.jsx";
import NotFoundState from "../features/product/components/NotFoundState.jsx";
import { usePageMeta } from "../hooks/usePageMeta.js";

function ProductPage() {
  const { slug } = useParams();
  const { data: product, isLoading, isError, error, refetch } = useProductQuery(slug);
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });

  usePageMeta(
    product?.name,
    product ? `${product.name}${product.brand ? ` by ${product.brand}` : ""} — shop sizes, colors, and pricing.` : undefined
  );

  if (isLoading) return <ProductDetailSkeleton />;

  if (isError) {
    if (error?.status === 404) return <NotFoundState />;
    return (
      <div className="mx-auto max-w-xl px-4 py-10 animate-fade-in">
        <ErrorState message={error?.message || "Failed to load this product."} onRetry={refetch} />
      </div>
    );
  }

  const breadcrumbTrail = buildBreadcrumb(categories, product.category_id);

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 animate-fade-in">
      <Breadcrumb trail={breadcrumbTrail} productName={product.name} />

      <div className="mt-6 grid grid-cols-1 gap-10 lg:grid-cols-2">
        <ImageGallery images={product.images} productName={product.name} />
        <div>
          <ProductInfo product={product} />
          <VariantPicker product={product} variants={product.variants} />
        </div>
      </div>
    </div>
  );
}

export default ProductPage;
