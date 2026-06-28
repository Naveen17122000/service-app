import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./context/AuthContext";

import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";

import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import AdminDashboard from "./pages/AdminDashboard";
import DeveloperDashboard from "./pages/DeveloperDashboard";
import ClientDashboard from "./pages/ClientDashboard";
import ProjectsPage from "./pages/ProjectsPage";
import RequestDetailPage from "./pages/RequestDetailPage";

const roleHome = {
  admin: "/admin",
  developer: "/developer",
  client: "/client",
};

const App = () => {
  const { isAuthenticated, role } = useAuth();

  return (
    <>
      <Navbar />
      <main className="app-main">
        <Routes>
          <Route path="/login" element={isAuthenticated ? <Navigate to={roleHome[role]} replace /> : <LoginPage />} />
          <Route path="/register" element={isAuthenticated ? <Navigate to={roleHome[role]} replace /> : <RegisterPage />} />

          <Route
            path="/admin"
            element={
              <ProtectedRoute allowedRoles={["admin"]}>
                <AdminDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/projects"
            element={
              <ProtectedRoute allowedRoles={["admin"]}>
                <ProjectsPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/developer"
            element={
              <ProtectedRoute allowedRoles={["developer"]}>
                <DeveloperDashboard />
              </ProtectedRoute>
            }
          />

          <Route
            path="/client"
            element={
              <ProtectedRoute allowedRoles={["client"]}>
                <ClientDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/client/projects"
            element={
              <ProtectedRoute allowedRoles={["client"]}>
                <ProjectsPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/requests/:id"
            element={
              <ProtectedRoute allowedRoles={["admin", "developer", "client"]}>
                <RequestDetailPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/"
            element={<Navigate to={isAuthenticated ? roleHome[role] : "/login"} replace />}
          />
          <Route path="*" element={<Navigate to={isAuthenticated ? roleHome[role] : "/login"} replace />} />
        </Routes>
      </main>
    </>
  );
};

export default App;
