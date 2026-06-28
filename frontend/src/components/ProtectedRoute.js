/**
 * components/ProtectedRoute.js
 *
 * Wraps a route element. Redirects to /login if the user is not
 * authenticated, or to their own dashboard if they ARE authenticated
 * but their role isn't in `allowedRoles` (e.g. a client trying to
 * open /admin directly via URL).
 */
import React from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const roleHome = {
  admin: "/admin",
  developer: "/developer",
  client: "/client",
};

const ProtectedRoute = ({ children, allowedRoles }) => {
  const { isAuthenticated, role, loading } = useAuth();

  if (loading) return <div className="page-loading">Loading...</div>;

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(role)) {
    return <Navigate to={roleHome[role] || "/login"} replace />;
  }

  return children;
};

export default ProtectedRoute;
