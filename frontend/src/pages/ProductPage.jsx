import { useParams } from "react-router-dom";

function ProductPage() {
  const { slug } = useParams();

  return (
    <div className="mx-auto max-w-4xl px-4 py-24 text-center text-gray-500">
      Product detail page for “{slug}” — coming soon.
    </div>
  );
}

export default ProductPage;
