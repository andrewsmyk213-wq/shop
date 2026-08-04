function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-gray-300 py-24 text-center">
      <p className="text-lg font-medium text-gray-700">No products match</p>
      <p className="mt-1 text-sm text-gray-500">Try adjusting or clearing your filters.</p>
    </div>
  );
}

export default EmptyState;
