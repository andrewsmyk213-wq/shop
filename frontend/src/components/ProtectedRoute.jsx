import { Navigate, Outlet } from "react-router-dom";
import { useCurrentUser } from "../features/auth/useCurrentUser.js";

// Not wired into any route yet — ready for /orders once that page exists.
function ProtectedRoute() {
  const { data: user, isLoading } = useCurrentUser();

  if (isLoading) {
    return <div className="px-4 py-16 text-center text-sm text-gray-500">Loading…</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}

export default ProtectedRoute;
