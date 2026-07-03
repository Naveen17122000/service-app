/**
 * components/Navbar.js
 *
 * Top navigation bar. Links shown depend on the logged-in user's role
 * (admin / developer / client). Includes the NotificationBell and a
 * logout button.
 */
import React from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import NotificationBell from "./NotificationBell";

const NAV_LINKS = {
  admin: [
    { to: "/admin", label: "Dashboard" },
    { to: "/admin/projects", label: "Projects" },
  ],
  developer: [
    { to: "/developer", label: "My Tasks" },
  ],
  client: [
    { to: "/client", label: "My Requests" },
    { to: "/client/projects", label: "My Projects" },
  ],
};

const Navbar = () => {
  const { user, role, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  if (!user) return null;

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <Link to={`/${role}`} aria-label="Service Portal home">
          <span className="brand-mark">SP</span>
          <span className="brand-copy">
            <span className="brand-title">Service Portal</span>
            <span className="brand-subtitle">Request Operations</span>
          </span>
        </Link>
      </div>

      <div className="navbar-links">
        {(NAV_LINKS[role] || []).map((link) => (
          <NavLink key={link.to} to={link.to} className={({ isActive }) => `navbar-link${isActive ? " active" : ""}`}>
            {link.label}
          </NavLink>
        ))}
      </div>

      <div className="navbar-actions">
        <NotificationBell />
        <span className="navbar-user">
          {user.full_name} <span className="role-tag">{role}</span>
        </span>
        <button className="btn btn-secondary" onClick={handleLogout}>
          Logout
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
