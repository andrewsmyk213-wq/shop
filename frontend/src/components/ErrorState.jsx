function ErrorState({ message, onRetry }) {
  return (
    <div className="flex animate-fade-slide-up flex-col items-center justify-center rounded-lg border border-red-200 bg-red-50 py-24 text-center">
      <p className="text-lg font-medium text-red-700">Something went wrong</p>
      <p className="mt-1 text-sm text-red-600">{message || "Please try again."}</p>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-4 rounded border border-red-300 px-3 py-1.5 text-sm font-medium text-red-700 transition-all duration-200 hover:-translate-y-0.5 hover:bg-red-100 active:translate-y-0"
        >
          Retry
        </button>
      )}
    </div>
  );
}

export default ErrorState;
