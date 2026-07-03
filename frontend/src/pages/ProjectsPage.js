/**
 * pages/ProjectsPage.js
 *
 * - admin: sees all projects, can create a new project for any client
 *   (GET /users/clients/ powers the client dropdown)
 * - client: sees only their own projects (server-side scoped)
 */
import React, { useEffect, useState, useCallback } from "react";
import { useAuth } from "../context/AuthContext";
import api from "../api/axios";

const emptyForm = { name: "", description: "", client: "", status: "planning" };

const ProjectsPage = () => {
  const { role } = useAuth();
  const [projects, setProjects] = useState([]);
  const [clients, setClients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const fetchProjects = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/projects/");
      setProjects(data.results || data);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchClients = useCallback(async () => {
    if (role !== "admin") return;
    const { data } = await api.get("/users/clients/");
    setClients(data.results || data);
  }, [role]);

  useEffect(() => {
    fetchProjects();
    fetchClients();
  }, [fetchProjects, fetchClients]);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await api.post("/projects/", form);
      setForm(emptyForm);
      setShowForm(false);
      fetchProjects();
    } catch (err) {
      setError(err.response?.data?.message || "Could not create project.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1>{role === "admin" ? "All Projects" : "My Projects"}</h1>
        {role === "admin" && (
          <button className="btn btn-primary" onClick={() => setShowForm((s) => !s)}>
            {showForm ? "Cancel" : "+ New Project"}
          </button>
        )}
      </div>

      {showForm && (
        <form className="card form-card" onSubmit={handleSubmit}>
          {error && <div className="alert alert-error">{error}</div>}

          <label>Name</label>
          <input name="name" value={form.name} onChange={handleChange} required />

          <label>Description</label>
          <textarea name="description" value={form.description} onChange={handleChange} rows={3} />

          <div className="form-row">
            <div>
              <label>Client</label>
              <select name="client" value={form.client} onChange={handleChange} required>
                <option value="">-- Select client --</option>
                {clients.map((c) => (
                  <option key={c.id} value={c.id}>{c.full_name} ({c.company_name || c.email})</option>
                ))}
              </select>
            </div>
            <div>
              <label>Status</label>
              <select name="status" value={form.status} onChange={handleChange}>
                <option value="planning">Planning</option>
                <option value="active">Active</option>
                <option value="on_hold">On Hold</option>
                <option value="completed">Completed</option>
              </select>
            </div>
          </div>

          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Creating..." : "Create Project"}
          </button>
        </form>
      )}

      {loading ? (
        <div className="page-loading">Loading...</div>
      ) : projects.length === 0 ? (
        <div className="empty-state">No projects yet.</div>
      ) : (
        <div className="project-list">
          {projects.map((p) => (
            <div key={p.id} className="card project-card">
              <div className="request-card-header">
                <h3>{p.name}</h3>
                <span className={`badge badge-status-${p.status === "active" ? "in_progress" : p.status === "completed" ? "closed" : "open"}`}>
                  {p.status.replace("_", " ")}
                </span>
              </div>
              <p>{p.description}</p>
              <div className="request-card-footer">
                {p.client_detail && <span>Client: {p.client_detail.full_name}</span>}
                <span>Open requests: {p.open_requests_count}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ProjectsPage;
