function LoadingState({ message = "Loading…" }) {
  return <p className="animate-fade-in py-16 text-center text-sm text-gray-500">{message}</p>;
}

export default LoadingState;
