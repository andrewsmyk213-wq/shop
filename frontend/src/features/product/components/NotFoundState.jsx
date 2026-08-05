import { Link } from "react-router-dom";

function NotFoundState() {
  return (
    <div className="mx-auto max-w-xl px-4 py-24 text-center">
      <p className="text-lg font-medium text-gray-700">Product not found</p>
      <p className="mt-1 text-sm text-gray-500">It may have been removed, or the link is incorrect.</p>
      <Link to="/" className="mt-6 inline-block rounded border px-4 py-2 text-sm hover:bg-gray-50">
        Back to catalog
      </Link>
    </div>
  );
}

export default NotFoundState;
