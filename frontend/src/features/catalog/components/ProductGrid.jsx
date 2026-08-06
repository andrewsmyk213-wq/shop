import EmptyState from "../../../components/EmptyState.jsx";
import ErrorState from "../../../components/ErrorState.jsx";
import ProductCard from "./ProductCard.jsx";
import ProductGridSkeleton from "./ProductGridSkeleton.jsx";

function ProductGrid({ data, isLoading, isError, error, onRetry }) {
  if (isLoading) return <ProductGridSkeleton />;
  if (isError) return <ErrorState message={error?.message || "Failed to load products."} onRetry={onRetry} />;
  if (!data || data.items.length === 0) {
    return <EmptyState title="No products match" message="Try adjusting or clearing your filters." />;
  }

  return (
    <div className="grid grid-cols-2 gap-6 sm:grid-cols-3 lg:grid-cols-4">
      {data.items.map((product, index) => (
        <ProductCard key={product.id} product={product} index={index} />
      ))}
    </div>
  );
}

export default ProductGrid;
