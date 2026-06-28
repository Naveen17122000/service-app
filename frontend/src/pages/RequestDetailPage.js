/**
 * pages/RequestDetailPage.js
 *
 * Combines three endpoints for a single service request:
 *   - GET    /requests/{id}/            - full details
 *   - GET    /requests/{id}/activity/    - immutable audit timeline
 *   - GET/POST /requests/{id}/attachments/ - file list + upload
 *
 * Role-aware actions:
 *   - admin: assign/reassign developer, advance/close status
 *   - developer (if assigned): advance status, add resolution notes
 *   - client (owner): read-only, can upload supporting attachments
 */
import React, { useEffect, useState, useCallback } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import StatusBadge from "../components/StatusBadge";
import PriorityBadge from "../components/PriorityBadge";

const NEXT_STATUS = {
  open: ["assigned", "in_progress"],
  assigned: ["in_progress"],
  in_progress: ["resolved"],
  resolved: ["closed"],
};

const RequestDetailPage = () => {
  const { id } = useParams();
  const { role, user } = useAuth();

  const [request, setRequest] = useState(null);
  const [activity, setActivity] = useState([]);
  const [attachments, setAttachments] = useState([]);
  const [developers, setDevelopers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [resolutionNotes, setResolutionNotes] = useState("");
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);

  const fetchAll = useCallback(async () => {
    setLoading(true);
    try {
      const [reqRes, actRes, attRes] = await Promise.all([
        api.get(`/requests/${id}/`),
        api.get(`/requests/${id}/activity/`),
        api.get(`/requests/${id}/attachments/`),
      ]);
      setRequest(reqRes.data);
      setActivity(actRes.data.results || actRes.data);
      setAttachments(attRes.data.results || attRes.data);
      setResolutionNotes(reqRes.data.resolution_notes || "");
    } catch (err) {
      setError(err.response?.data?.message || "Could not load request.");
    } finally {
      setLoading(false);
    }
  }, [id]);

  const fetchDevelopers = useCallback(async () => {
    if (role !== "admin") return;
    const { data } = await api.get("/users/developers/");
    setDevelopers(data.results || data);
  }, [role]);

  useEffect(() => {
    fetchAll();
    fetchDevelopers();
  }, [fetchAll, fetchDevelopers]);

  const refreshAfterChange = async () => {
    setSuccess("");
    setError("");
    await fetchAll();
  };

  const handleAssign = async (e) => {
    const developerId = e.target.value;
    if (!developerId) return;
    setBusy(true);
    try {
      await api.post(`/requests/${id}/assign/`, { assigned_to: developerId });
      setSuccess("Developer assigned.");
      await refreshAfterChange();
    } catch (err) {
      setError(err.response?.data?.message || "Could not assign developer.");
    } finally {
      setBusy(false);
    }
  };

  const handleStatusChange = async (newStatus) => {
    setBusy(true);
    setError("");
    const payload = { status: newStatus };
    if (newStatus === "resolved") {
      if (!resolutionNotes.trim()) {
        setError("Resolution notes are required to mark this request as resolved.");
        setBusy(false);
        return;
      }
      payload.resolution_notes = resolutionNotes;
    }
    try {
      await api.patch(`/requests/${id}/`, payload);
      setSuccess(`Status updated to "${newStatus.replace("_", " ")}".`);
      await refreshAfterChange();
    } catch (err) {
      setError(err.response?.data?.message || "Could not update status.");
    } finally {
      setBusy(false);
    }
  };

  const handleFileUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    setBusy(true);
    setError("");
    const formData = new FormData();
    formData.append("file", file);
    try {
      await api.post(`/requests/${id}/attachments/`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setFile(null);
      setSuccess("File uploaded.");
      await refreshAfterChange();
    } catch (err) {
      setError(err.response?.data?.message || "Upload failed.");
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <div className="page-loading">Loading...</div>;
  if (!request) return <div className="page"><div className="alert alert-error">{error || "Request not found."}</div></div>;

  const canManage = role === "admin" || (role === "developer" && request.assigned_to === user.id);
  const possibleNextStatuses = NEXT_STATUS[request.status] || [];

  return (
    <div className="page">
      <Link to={`/${role}`} className="back-link">&larr; Back</Link>

      <div className="card request-detail-card">
        <div className="request-card-header">
          <h1>{request.title}</h1>
          <span className="request-id">#{request.id}</span>
        </div>

        <div className="request-card-footer">
          <StatusBadge status={request.status} />
          <PriorityBadge priority={request.priority} />
          {request.project_detail && <span className="request-project">Project: {request.project_detail.name}</span>}
        </div>

        <p className="request-detail-description">{request.description}</p>

        <div className="request-meta-grid">
          <div><strong>Client:</strong> {request.client_detail?.full_name} ({request.client_detail?.email})</div>
          <div><strong>Assigned To:</strong> {request.assigned_to_detail ? `${request.assigned_to_detail.full_name} (${request.assigned_to_detail.email})` : "Unassigned"}</div>
          <div><strong>Created:</strong> {new Date(request.created_at).toLocaleString()}</div>
          <div><strong>Last Updated:</strong> {new Date(request.updated_at).toLocaleString()}</div>
        </div>

        {request.resolution_notes && (
          <div className="resolution-notes-display">
            <strong>Resolution Notes:</strong>
            <p>{request.resolution_notes}</p>
          </div>
        )}

        {error && <div className="alert alert-error">{error}</div>}
        {success && <div className="alert alert-success">{success}</div>}

        {role === "admin" && (
          <div className="action-row">
            <label>Assign developer:</label>
            <select value={request.assigned_to || ""} disabled={busy} onChange={handleAssign}>
              <option value="">-- Unassigned --</option>
              {developers.map((d) => (
                <option key={d.id} value={d.id}>{d.full_name}</option>
              ))}
            </select>
          </div>
        )}

        {canManage && possibleNextStatuses.length > 0 && (
          <div className="action-row">
            {possibleNextStatuses.includes("resolved") && (
              <textarea
                className="resolution-notes-input"
                placeholder="Resolution notes (required to mark resolved)"
                value={resolutionNotes}
                onChange={(e) => setResolutionNotes(e.target.value)}
                rows={2}
              />
            )}
            {possibleNextStatuses.map((s) => (
              <button key={s} className="btn btn-primary" disabled={busy} onClick={() => handleStatusChange(s)}>
                Move to "{s.replace("_", " ")}"
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="card">
        <h3>Attachments</h3>
        {attachments.length === 0 && <p className="empty-state">No attachments yet.</p>}
        <ul className="attachment-list">
          {attachments.map((a) => (
            <li key={a.id}>
              <a href={a.file} target="_blank" rel="noreferrer">{a.original_filename}</a>
              <span> &mdash; {(a.file_size / 1024).toFixed(1)} KB, uploaded by {a.uploaded_by_name} on {new Date(a.uploaded_at).toLocaleString()}</span>
            </li>
          ))}
        </ul>
        <form className="attachment-upload-form" onSubmit={handleFileUpload}>
          <input type="file" onChange={(e) => setFile(e.target.files[0])} />
          <button type="submit" className="btn btn-secondary" disabled={!file || busy}>Upload</button>
        </form>
      </div>

      <div className="card">
        <h3>Activity Timeline</h3>
        <ul className="activity-timeline">
          {activity.map((a) => (
            <li key={a.id}>
              <span className="activity-time">{new Date(a.timestamp).toLocaleString()}</span>
              <span className="activity-action">{a.action}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default RequestDetailPage;
