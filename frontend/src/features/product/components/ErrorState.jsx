function ErrorState({ message, onRetry }) {
  return (
    <div className="mx-auto flex max-w-xl flex-col items-center justify-center rounded-lg border border-red-200 bg-red-50 px-4 py-24 text-center">
      <p className="text-lg font-medium text-red-700">Something went wrong</p>
      <p className="mt-1 text-sm text-red-600">{message || "Failed to load this product."}</p>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-4 rounded border border-red-300 px-4 py-1.5 text-sm text-red-700 hover:bg-red-100"
        >
          Retry
        </button>
      )}
    </div>
  );
}

export default ErrorState;
