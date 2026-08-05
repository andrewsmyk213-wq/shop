import { Link } from "react-router-dom";

function Breadcrumb({ trail, productName }) {
  return (
    <nav className="flex flex-wrap items-center gap-1 text-sm text-gray-500">
      <Link to="/" className="hover:underline">
        Home
      </Link>
      {trail.map((node) => (
        <span key={node.slug} className="flex items-center gap-1">
          <span>/</span>
          <Link to={`/?category=${node.slug}`} className="hover:underline">
            {node.name}
          </Link>
        </span>
      ))}
      <span>/</span>
      <span className="text-gray-700">{productName}</span>
    </nav>
  );
}

export default Breadcrumb;
