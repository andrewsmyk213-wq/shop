import { Navigate, Outlet } from "react-router-dom";
import { useCurrentUser } from "../features/auth/useCurrentUser.js";

function AdminRoute() {
  const { data: user, isLoading } = useCurrentUser();

  if (isLoading) {
    return <div className="px-4 py-16 text-center text-sm text-gray-500">Loading…</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (!user.is_admin) {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
}

export default AdminRoute;
