function formatPrice(cents, currency) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD" }).format(cents / 100);
}

function ProductInfo({ product }) {
  return (
    <div>
      {product.brand && <p className="text-sm text-gray-500">{product.brand}</p>}
      <h1 className="text-2xl font-semibold">{product.name}</h1>
      <p className="mt-2 text-xl font-semibold">{formatPrice(product.price_cents, product.currency)}</p>
      {product.description && (
        <p className="mt-4 text-sm leading-relaxed text-gray-600">{product.description}</p>
      )}
    </div>
  );
}

export default ProductInfo;
