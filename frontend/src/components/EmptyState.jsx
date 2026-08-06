function EmptyState({ title = "Nothing here yet", message, action }) {
  return (
    <div className="flex animate-fade-slide-up flex-col items-center justify-center rounded-lg border border-dashed border-gray-300 py-24 text-center">
      <p className="text-lg font-medium text-gray-700">{title}</p>
      {message && <p className="mt-1 text-sm text-gray-500">{message}</p>}
      {action}
    </div>
  );
}

export default EmptyState;
