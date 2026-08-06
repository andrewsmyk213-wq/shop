import { Component } from "react";

class ErrorBoundary extends Component {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error, info) {
    console.error("Unhandled error in app:", error, info);
  }

  render() {
    if (!this.state.hasError) return this.props.children;

    return (
      <div className="mx-auto flex min-h-screen max-w-xl flex-col items-center justify-center px-4 text-center">
        <p className="text-lg font-medium text-gray-900">Something went wrong</p>
        <p className="mt-1 text-sm text-gray-500">
          An unexpected error occurred. Try reloading the page.
        </p>
        <button
          type="button"
          onClick={() => window.location.assign("/")}
          className="mt-6 rounded bg-black px-4 py-2.5 text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98]"
        >
          Back to home
        </button>
      </div>
    );
  }
}

export default ErrorBoundary;
