import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchCategories } from "../api/categories.js";

function Header() {
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });

  return (
    <header className="border-b border-gray-200">
      <div className="mx-auto max-w-7xl px-4 py-4 flex items-center justify-between gap-6">
        <Link to="/" className="text-xl font-bold tracking-tight">
          SHOP
        </Link>

        <nav className="hidden sm:flex items-center gap-6 text-sm font-medium">
          {(categories ?? []).map((category) => (
            <Link
              key={category.slug}
              to={`/?category=${category.slug}`}
              className="text-gray-700 hover:text-black"
            >
              {category.name}
            </Link>
          ))}
        </nav>

        <button
          type="button"
          disabled
          aria-label="Cart"
          className="text-xl leading-none cursor-default opacity-70"
        >
          🛒
        </button>
      </div>
    </header>
  );
}

export default Header;
