function ProductDetailSkeleton() {
  return (
    <div className="mx-auto max-w-6xl animate-pulse px-4 py-10">
      <div className="h-4 w-48 rounded bg-gray-200" />
      <div className="mt-6 grid grid-cols-1 gap-10 lg:grid-cols-2">
        <div>
          <div className="aspect-square rounded-lg bg-gray-200" />
          <div className="mt-3 flex gap-2">
            {Array.from({ length: 3 }).map((_, index) => (
              <div key={index} className="h-16 w-16 rounded bg-gray-200" />
            ))}
          </div>
        </div>
        <div>
          <div className="h-3 w-20 rounded bg-gray-200" />
          <div className="mt-2 h-7 w-2/3 rounded bg-gray-200" />
          <div className="mt-3 h-5 w-24 rounded bg-gray-200" />
          <div className="mt-4 space-y-2">
            <div className="h-3 w-full rounded bg-gray-200" />
            <div className="h-3 w-5/6 rounded bg-gray-200" />
          </div>
          <div className="mt-6 h-4 w-16 rounded bg-gray-200" />
          <div className="mt-2 flex gap-2">
            {Array.from({ length: 4 }).map((_, index) => (
              <div key={index} className="h-8 w-8 rounded-full bg-gray-200" />
            ))}
          </div>
          <div className="mt-6 h-4 w-16 rounded bg-gray-200" />
          <div className="mt-2 flex gap-2">
            {Array.from({ length: 5 }).map((_, index) => (
              <div key={index} className="h-9 w-10 rounded bg-gray-200" />
            ))}
          </div>
          <div className="mt-6 h-12 w-full rounded bg-gray-200" />
        </div>
      </div>
    </div>
  );
}

export default ProductDetailSkeleton;
