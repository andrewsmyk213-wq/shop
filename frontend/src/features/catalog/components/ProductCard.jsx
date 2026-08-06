import { Link } from "react-router-dom";

function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function ProductCard({ product, index = 0 }) {
  const delayMs = Math.min(index, 8) * 40;

  return (
    <Link
      to={`/product/${product.slug}`}
      className="group block animate-fade-slide-up"
      style={{ animationDelay: `${delayMs}ms` }}
    >
      <div className="relative aspect-square overflow-hidden rounded-lg bg-gray-100 shadow-sm transition-shadow duration-300 group-hover:shadow-elevated">
        {product.primary_image ? (
          <img
            src={product.primary_image}
            alt={product.name}
            loading="lazy"
            className="h-full w-full object-cover transition-transform duration-500 ease-out group-hover:scale-110"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-sm text-gray-400">No image</div>
        )}
        {!product.in_stock && (
          <span className="absolute left-2 top-2 rounded bg-black/80 px-2 py-1 text-xs text-white">
            Out of stock
          </span>
        )}
      </div>
      <div className="mt-2">
        <p className="text-sm text-gray-500">{product.brand}</p>
        <h3 className="text-sm font-medium transition-colors group-hover:text-gray-600">{product.name}</h3>
        <p className="mt-1 text-sm font-semibold">{formatPrice(product.price_cents, product.currency)}</p>
      </div>
    </Link>
  );
}

export default ProductCard;
