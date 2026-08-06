function ProductGridSkeleton({ count = 12 }) {
  return (
    <div className="grid grid-cols-2 gap-6 sm:grid-cols-3 lg:grid-cols-4">
      {Array.from({ length: count }).map((_, index) => (
        <div key={index}>
          <div className="shimmer-bg aspect-square animate-shimmer rounded-lg" />
          <div className="shimmer-bg mt-2 h-3 w-1/3 animate-shimmer rounded" />
          <div className="shimmer-bg mt-2 h-4 w-2/3 animate-shimmer rounded" />
          <div className="shimmer-bg mt-2 h-4 w-1/4 animate-shimmer rounded" />
        </div>
      ))}
    </div>
  );
}

export default ProductGridSkeleton;
