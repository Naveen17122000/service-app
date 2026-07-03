/**
 * pages/AdminDashboard.js
 *
 * Admin landing page:
 *  - Analytics summary cards + two Chart.js charts fed by the
 *    server-aggregated GET /requests/stats/ endpoint (annotate/Count -
 *    all heavy lifting done in SQL, not in the browser).
 *  - A filterable table of every service request with an inline
 *    "Assign developer" dropdown (POST /requests/{id}/assign/) and a
 *    "Close" action for resolved requests (PATCH status=closed).
 */
import React, { useEffect, useState, useCallback } from "react";
import { Link } from "react-router-dom";
import { Bar, Doughnut } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  Tooltip,
  Legend,
} from "chart.js";
import api from "../api/axios";
import StatusBadge from "../components/StatusBadge";
import PriorityBadge from "../components/PriorityBadge";

ChartJS.register(CategoryScale, LinearScale, BarElement, ArcElement, Tooltip, Legend);

const STATUS_COLORS = {
  open: "#3b82f6",
  assigned: "#a855f7",
  in_progress: "#f59e0b",
  resolved: "#22c55e",
  closed: "#6b7280",
};

const PRIORITY_COLORS = {
  low: "#22c55e",
  medium: "#3b82f6",
  high: "#f59e0b",
  urgent: "#ef4444",
};

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [requests, setRequests] = useState([]);
  const [developers, setDevelopers] = useState([]);
  const [filters, setFilters] = useState({ status: "", priority: "", assigned_to: "" });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);

  const fetchStats = useCallback(async () => {
    const { data } = await api.get("/requests/stats/");
    setStats(data.data);
  }, []);

  const fetchRequests = useCallback(async () => {
    const params = {};
    Object.entries(filters).forEach(([k, v]) => {
      if (v) params[k] = v;
    });
    const { data } = await api.get("/requests/", { params });
    setRequests(data.results || data);
  }, [filters]);

  const fetchDevelopers = useCallback(async () => {
    const { data } = await api.get("/users/developers/");
    setDevelopers(data.results || data);
  }, []);

  useEffect(() => {
    setLoading(true);
    Promise.all([fetchStats(), fetchRequests(), fetchDevelopers()]).finally(() => setLoading(false));
  }, [fetchStats, fetchRequests, fetchDevelopers]);

  useEffect(() => {
    fetchRequests();
  }, [fetchRequests]);

  const handleAssign = async (requestId, developerId) => {
    if (!developerId) return;
    setError("");
    setBusyId(requestId);
    try {
      await api.post(`/requests/${requestId}/assign/`, { assigned_to: developerId });
      await Promise.all([fetchRequests(), fetchStats()]);
    } catch (err) {
      setError(err.response?.data?.message || "Could not assign developer.");
    } finally {
      setBusyId(null);
    }
  };

  const handleClose = async (requestId) => {
    setError("");
    setBusyId(requestId);
    try {
      await api.patch(`/requests/${requestId}/`, { status: "closed" });
      await Promise.all([fetchRequests(), fetchStats()]);
    } catch (err) {
      setError(err.response?.data?.message || "Could not close request.");
    } finally {
      setBusyId(null);
    }
  };

  const statusChartData = stats && {
    labels: stats.by_status.map((s) => s.status),
    datasets: [
      {
        label: "Requests",
        data: stats.by_status.map((s) => s.count),
        backgroundColor: stats.by_status.map((s) => STATUS_COLORS[s.status] || "#94a3b8"),
      },
    ],
  };

  const priorityChartData = stats && {
    labels: stats.by_priority.map((p) => p.priority),
    datasets: [
      {
        data: stats.by_priority.map((p) => p.count),
        backgroundColor: stats.by_priority.map((p) => PRIORITY_COLORS[p.priority] || "#94a3b8"),
      },
    ],
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1>Admin Dashboard</h1>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {loading && !stats ? (
        <div className="page-loading">Loading...</div>
      ) : (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <span className="stat-value">{stats.total_requests}</span>
              <span className="stat-label">Total Requests</span>
            </div>
            <div className="stat-card">
              <span className="stat-value">{stats.open_requests}</span>
              <span className="stat-label">Open</span>
            </div>
            <div className="stat-card">
              <span className="stat-value">{stats.in_progress_requests}</span>
              <span className="stat-label">In Progress</span>
            </div>
            <div className="stat-card">
              <span className="stat-value">{stats.resolved_requests}</span>
              <span className="stat-label">Resolved</span>
            </div>
            <div className="stat-card">
              <span className="stat-value">{stats.closed_requests}</span>
              <span className="stat-label">Closed</span>
            </div>
          </div>

          <div className="charts-grid">
            <div className="card chart-card">
              <h3>Requests by Status</h3>
              {statusChartData && <Bar data={statusChartData} options={{ plugins: { legend: { display: false } } }} />}
            </div>
            <div className="card chart-card">
              <h3>Requests by Priority</h3>
              {priorityChartData && <Doughnut data={priorityChartData} />}
            </div>
            <div className="card chart-card">
              <h3>Workload by Developer</h3>
              <ul className="developer-workload-list">
                {stats.by_developer.length === 0 && <li>No requests assigned yet.</li>}
                {stats.by_developer.map((d) => (
                  <li key={d.assigned_to__id}>
                    {`${d.assigned_to__first_name} ${d.assigned_to__last_name}`.trim() || d.assigned_to__username}
                    <strong>{d.count}</strong>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </>
      )}

      <h2 className="section-title">All Requests</h2>

      <div className="filter-bar">
        <label>Status:</label>
        <select value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })}>
          <option value="">All</option>
          <option value="open">Open</option>
          <option value="assigned">Assigned</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>
        </select>

        <label>Priority:</label>
        <select value={filters.priority} onChange={(e) => setFilters({ ...filters, priority: e.target.value })}>
          <option value="">All</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="urgent">Urgent</option>
        </select>

        <label>Developer:</label>
        <select value={filters.assigned_to} onChange={(e) => setFilters({ ...filters, assigned_to: e.target.value })}>
          <option value="">All</option>
          {developers.map((d) => (
            <option key={d.id} value={d.id}>{d.full_name}</option>
          ))}
        </select>
      </div>

      <div className="table-wrapper">
        <table className="data-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Title</th>
              <th>Client</th>
              <th>Priority</th>
              <th>Status</th>
              <th>Assigned To</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {requests.map((r) => (
              <tr key={r.id}>
                <td>{r.id}</td>
                <td><Link to={`/requests/${r.id}`}>{r.title}</Link></td>
                <td>{r.client_detail?.full_name}</td>
                <td><PriorityBadge priority={r.priority} /></td>
                <td><StatusBadge status={r.status} /></td>
                <td>
                  <select
                    value={r.assigned_to || ""}
                    disabled={busyId === r.id || r.status === "closed"}
                    onChange={(e) => handleAssign(r.id, e.target.value)}
                  >
                    <option value="">-- Unassigned --</option>
                    {developers.map((d) => (
                      <option key={d.id} value={d.id}>{d.full_name}</option>
                    ))}
                  </select>
                </td>
                <td>
                  {r.status === "resolved" && (
                    <button className="btn btn-secondary btn-sm" disabled={busyId === r.id} onClick={() => handleClose(r.id)}>
                      Close
                    </button>
                  )}
                </td>
              </tr>
            ))}
            {requests.length === 0 && (
              <tr>
                <td colSpan={7} className="empty-state">No requests match these filters.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default AdminDashboard;
