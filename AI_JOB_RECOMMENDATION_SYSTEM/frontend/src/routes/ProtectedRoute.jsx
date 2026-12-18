import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function getDefaultRouteForRole(role) {
  if (role === "employer") return "/employer";
  if (role === "admin") return "/admin";
  return "/applicant";
}

export default function ProtectedRoute({ allowedRoles, children }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-slate-600">
        Loading workspace...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to={getDefaultRouteForRole(user.role)} replace />;
  }

  return children;
}
