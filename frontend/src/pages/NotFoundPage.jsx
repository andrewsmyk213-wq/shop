import { Link } from "react-router-dom";
import { usePageMeta } from "../hooks/usePageMeta.js";

function NotFoundPage() {
  usePageMeta("Page not found", "The page you're looking for doesn't exist.");

  return (
    <div className="mx-auto max-w-xl animate-fade-slide-up px-4 py-24 text-center">
      <p className="text-sm font-medium text-gray-500">404</p>
      <p className="mt-2 text-lg font-medium text-gray-700">Page not found</p>
      <p className="mt-1 text-sm text-gray-500">The page you're looking for doesn't exist or was moved.</p>
      <Link
        to="/"
        className="mt-6 inline-block rounded border border-gray-300 px-4 py-2.5 text-sm font-medium transition-all duration-200 hover:-translate-y-0.5 hover:bg-gray-50 active:translate-y-0"
      >
        Back to shop
      </Link>
    </div>
  );
}

export default NotFoundPage;
