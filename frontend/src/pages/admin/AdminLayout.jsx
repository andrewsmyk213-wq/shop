import { NavLink, Outlet } from "react-router-dom";

function tabClassName({ isActive }) {
  return `border-b-2 px-1 py-3 text-sm font-medium ${
    isActive ? "border-black text-black" : "border-transparent text-gray-500 hover:text-black"
  }`;
}

function AdminLayout() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10 animate-fade-in">
      <h1 className="text-xl font-semibold">Admin</h1>

      <nav className="mt-4 flex gap-6 border-b border-gray-200">
        <NavLink to="/admin/products" className={tabClassName}>
          Products
        </NavLink>
        <NavLink to="/admin/orders" className={tabClassName}>
          Orders
        </NavLink>
      </nav>

      <div className="mt-6">
        <Outlet />
      </div>
    </div>
  );
}

export default AdminLayout;
