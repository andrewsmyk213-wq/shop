import ProductCard from "./ProductCard.jsx";
import ProductGridSkeleton from "./ProductGridSkeleton.jsx";
import EmptyState from "./EmptyState.jsx";
import ErrorState from "./ErrorState.jsx";

function ProductGrid({ data, isLoading, isError, error, onRetry }) {
  if (isLoading) return <ProductGridSkeleton />;
  if (isError) return <ErrorState message={error?.message} onRetry={onRetry} />;
  if (!data || data.items.length === 0) return <EmptyState />;

  return (
    <div className="grid grid-cols-2 gap-6 sm:grid-cols-3 lg:grid-cols-4">
      {data.items.map((product) => (
        <ProductCard key={product.id} product={product} />
      ))}
    </div>
  );
}

export default ProductGrid;
