import { Link, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchCategories } from "../api/categories.js";
import { useCurrentUser } from "../features/auth/useCurrentUser.js";
import { useLogoutMutation } from "../features/auth/useLogoutMutation.js";

function Header() {
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });
  const { data: user } = useCurrentUser();
  const logoutMutation = useLogoutMutation();
  const navigate = useNavigate();

  function handleLogout() {
    logoutMutation.mutate(undefined, { onSuccess: () => navigate("/") });
  }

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

        <div className="flex items-center gap-4 text-sm">
          {user ? (
            <>
              <span className="text-gray-700">{user.full_name}</span>
              <button
                type="button"
                onClick={handleLogout}
                disabled={logoutMutation.isPending}
                className="text-gray-500 hover:text-black disabled:opacity-50"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-gray-700 hover:text-black">
                Log in
              </Link>
              <Link to="/register" className="text-gray-700 hover:text-black">
                Register
              </Link>
            </>
          )}

          <button
            type="button"
            disabled
            aria-label="Cart"
            className="text-xl leading-none cursor-default opacity-70"
          >
            🛒
          </button>
        </div>
      </div>
    </header>
  );
}

export default Header;
