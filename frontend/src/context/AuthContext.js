/**
 * context/AuthContext.js
 *
 * Global auth state, accessible anywhere via useContext(AuthContext) -
 * no prop drilling. Stores the current user's id, name, email, role and
 * tokens. ProtectedRoute reads `role` to decide whether to render a page
 * or redirect; the Navbar reads `user.full_name`; the Axios instance
 * reads the access token for the Authorization header.
 */
import React, { createContext, useContext, useEffect, useState, useCallback } from "react";
import api, { setTokens, clearTokens, registerAuthFailureHandler } from "../api/axios";

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null); // { id, full_name, email, role, ... }
  const [loading, setLoading] = useState(true);

  const logout = useCallback(() => {
    clearTokens();
    setUser(null);
  }, []);

  // If silent refresh ultimately fails, log the user out.
  useEffect(() => {
    registerAuthFailureHandler(logout);
  }, [logout]);

  const login = async (email, password) => {
    const { data } = await api.post("/auth/login/", { email, password });
    setTokens({ access: data.access, refresh: data.refresh });
    setUser(data.user);
    return data.user;
  };

  const register = async (payload) => {
    const { data } = await api.post("/auth/register/", payload);
    return data;
  };

  const refreshProfile = useCallback(async () => {
    try {
      const { data } = await api.get("/auth/profile/");
      setUser((prev) => ({ ...prev, ...data }));
    } catch {
      // ignore - handled by interceptor
    }
  }, []);

  // On first load there's nothing to restore since tokens are in-memory
  // only (see api/axios.js comment on httpOnly cookies for production).
  useEffect(() => {
    setLoading(false);
  }, []);

  const value = {
    user,
    role: user?.role || null,
    isAuthenticated: !!user,
    loading,
    login,
    logout,
    register,
    refreshProfile,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => useContext(AuthContext);
export default AuthContext;
