/**
 * pages/ClientDashboard.js
 *
 * Client landing page:
 *  - lists the client's own service requests (GET /requests/)
 *  - a "New Request" form (POST /requests/) - title, description,
 *    priority, optional project, optional initial attachment
 *  - simple status filter
 */
import React, { useEffect, useState, useCallback } from "react";
import api from "../api/axios";
import ServiceRequestCard from "../components/ServiceRequestCard";

const emptyForm = { title: "", description: "", priority: "medium", project: "" };

const ClientDashboard = () => {
  const [requests, setRequests] = useState([]);
  const [projects, setProjects] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [initialFile, setInitialFile] = useState(null);

  const fetchRequests = useCallback(async () => {
    setLoading(true);
    try {
      const params = statusFilter ? { status: statusFilter } : {};
      const { data } = await api.get("/requests/", { params });
      setRequests(data.results || data);
    } finally {
      setLoading(false);
    }
  }, [statusFilter]);

  const fetchProjects = useCallback(async () => {
    try {
      const { data } = await api.get("/projects/");
      setProjects(data.results || data);
    } catch {
      // optional - projects might be empty
    }
  }, []);

  useEffect(() => {
    fetchRequests();
  }, [fetchRequests]);

  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const payload = { ...form };
      if (!payload.project) delete payload.project;
      const { data: createdRequest } = await api.post("/requests/", payload);
      if (initialFile) {
        const formData = new FormData();
        formData.append("file", initialFile);
        await api.post(`/requests/${createdRequest.id}/attachments/`, formData, {
          headers: { "Content-Type": "multipart/form-data" },
        });
      }
      setForm(emptyForm);
      setInitialFile(null);
      setShowForm(false);
      fetchRequests();
    } catch (err) {
      setError(err.response?.data?.message || "Could not submit request.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1>My Service Requests</h1>
        <button className="btn btn-primary" onClick={() => setShowForm((s) => !s)}>
          {showForm ? "Cancel" : "+ New Request"}
        </button>
      </div>

      {showForm && (
        <form className="card form-card" onSubmit={handleSubmit}>
          {error && <div className="alert alert-error">{error}</div>}

          <label>Title</label>
          <input name="title" value={form.title} onChange={handleChange} required maxLength={255} />

          <label>Description</label>
          <textarea name="description" value={form.description} onChange={handleChange} required rows={4} />

          <label>Attachment (optional, max 5 MB)</label>
          <input type="file" onChange={(e) => setInitialFile(e.target.files[0] || null)} />

          <div className="form-row">
            <div>
              <label>Priority</label>
              <select name="priority" value={form.priority} onChange={handleChange}>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>
            <div>
              <label>Project (optional)</label>
              <select name="project" value={form.project} onChange={handleChange}>
                <option value="">-- None --</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>
          </div>

          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Submitting..." : "Submit Request"}
          </button>
        </form>
      )}

      <div className="filter-bar">
        <label>Filter by status:</label>
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All</option>
          <option value="open">Open</option>
          <option value="assigned">Assigned</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>
        </select>
      </div>

      {loading ? (
        <div className="page-loading">Loading...</div>
      ) : requests.length === 0 ? (
        <div className="empty-state">No service requests yet. Click "New Request" to create one.</div>
      ) : (
        <div className="request-list">
          {requests.map((r) => (
            <ServiceRequestCard key={r.id} request={r} />
          ))}
        </div>
      )}
    </div>
  );
};

export default ClientDashboard;
