import { Link, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchCategories } from "../api/categories.js";
import { useCurrentUser } from "../features/auth/useCurrentUser.js";
import { useLogoutMutation } from "../features/auth/useLogoutMutation.js";
import { useCart } from "../features/cart/useCart.js";
import { useCartUiStore } from "../store/cartUiStore.js";

function Header() {
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });
  const { data: user } = useCurrentUser();
  const logoutMutation = useLogoutMutation();
  const navigate = useNavigate();
  const { itemCount } = useCart();
  const openCart = useCartUiStore((state) => state.open);

  function handleLogout() {
    logoutMutation.mutate(undefined, { onSuccess: () => navigate("/") });
  }

  return (
    <header className="border-b border-gray-200">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-4">
        <Link to="/" className="flex items-center gap-2 text-xl font-bold tracking-tight">
          <span className="flex h-7 w-7 items-center justify-center rounded bg-black text-sm text-white">S</span>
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

        <div className="flex flex-wrap items-center justify-end gap-x-3 gap-y-1 text-sm">
          {user ? (
            <>
              {user.is_admin && (
                <Link to="/admin" className="text-gray-700 hover:text-black">
                  Admin
                </Link>
              )}
              <Link to="/orders" className="text-gray-700 hover:text-black">
                Orders
              </Link>
              <span className="hidden text-gray-700 sm:inline">{user.full_name}</span>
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
            onClick={openCart}
            aria-label="Cart"
            className="relative text-xl leading-none hover:opacity-70"
          >
            🛒
            {itemCount > 0 && (
              <span className="absolute -right-2 -top-2 flex h-4 min-w-4 items-center justify-center rounded-full bg-black px-1 text-[10px] font-medium text-white">
                {itemCount}
              </span>
            )}
          </button>
        </div>
      </div>
    </header>
  );
}

export default Header;
