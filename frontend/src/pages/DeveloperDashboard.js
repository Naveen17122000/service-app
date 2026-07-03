/**
 * pages/DeveloperDashboard.js
 *
 * Developer landing page: lists requests assigned to the logged-in
 * developer (GET /requests/ already scoped server-side via
 * get_queryset() in ServiceRequestViewSet). Each card allows the
 * developer to move the request through the state machine:
 *   assigned -> in_progress -> resolved
 * via PATCH /requests/{id}/ - the backend enforces the legal
 * transitions and required resolution notes.
 */
import React, { useEffect, useState, useCallback } from "react";
import api from "../api/axios";
import StatusBadge from "../components/StatusBadge";
import PriorityBadge from "../components/PriorityBadge";
import { Link } from "react-router-dom";

const NEXT_STATUS = {
  assigned: "in_progress",
  in_progress: "resolved",
};

const NEXT_LABEL = {
  assigned: "Start Work",
  in_progress: "Mark Resolved",
};

const DeveloperDashboard = () => {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState("");
  const [notesDraft, setNotesDraft] = useState({});
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);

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

  useEffect(() => {
    fetchRequests();
  }, [fetchRequests]);

  const handleAdvance = async (request) => {
    const nextStatus = NEXT_STATUS[request.status];
    if (!nextStatus) return;

    setError("");
    setBusyId(request.id);

    const payload = { status: nextStatus };
    if (nextStatus === "resolved") {
      payload.resolution_notes = notesDraft[request.id] || "";
      if (!payload.resolution_notes.trim()) {
        setError("Please enter resolution notes before marking this request as resolved.");
        setBusyId(null);
        return;
      }
    }

    try {
      await api.patch(`/requests/${request.id}/`, payload);
      fetchRequests();
    } catch (err) {
      setError(err.response?.data?.message || "Could not update status.");
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1>My Tasks</h1>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="filter-bar">
        <label>Filter by status:</label>
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All</option>
          <option value="assigned">Assigned</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>
        </select>
      </div>

      {loading ? (
        <div className="page-loading">Loading...</div>
      ) : requests.length === 0 ? (
        <div className="empty-state">No tasks assigned to you yet.</div>
      ) : (
        <div className="request-list">
          {requests.map((r) => (
            <div key={r.id} className="card task-card">
              <div className="request-card-header">
                <h3>
                  <Link to={`/requests/${r.id}`}>{r.title}</Link>
                </h3>
                <span className="request-id">#{r.id}</span>
              </div>
              <p className="request-card-description">{r.description}</p>
              <div className="request-card-footer">
                <StatusBadge status={r.status} />
                <PriorityBadge priority={r.priority} />
                {r.client_detail && <span className="request-client">Client: {r.client_detail.full_name}</span>}
                {r.project_detail && <span className="request-project">{r.project_detail.name}</span>}
              </div>

              {NEXT_STATUS[r.status] === "resolved" && (
                <textarea
                  className="resolution-notes-input"
                  placeholder="Resolution notes (required to mark resolved)"
                  value={notesDraft[r.id] || ""}
                  onChange={(e) => setNotesDraft({ ...notesDraft, [r.id]: e.target.value })}
                  rows={2}
                />
              )}

              {NEXT_STATUS[r.status] && (
                <button
                  className="btn btn-primary"
                  disabled={busyId === r.id}
                  onClick={() => handleAdvance(r)}
                >
                  {busyId === r.id ? "Updating..." : NEXT_LABEL[r.status]}
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default DeveloperDashboard;
