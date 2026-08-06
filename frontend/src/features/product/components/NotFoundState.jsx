import { Link } from "react-router-dom";

function NotFoundState() {
  return (
    <div className="mx-auto max-w-xl animate-fade-slide-up px-4 py-24 text-center">
      <p className="text-lg font-medium text-gray-700">Product not found</p>
      <p className="mt-1 text-sm text-gray-500">It may have been removed, or the link is incorrect.</p>
      <Link
        to="/"
        className="mt-6 inline-block rounded border border-gray-300 px-4 py-2.5 text-sm font-medium transition-all duration-200 hover:-translate-y-0.5 hover:bg-gray-50 active:translate-y-0"
      >
        Back to catalog
      </Link>
    </div>
  );
}

export default NotFoundState;
