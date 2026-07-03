import React from "react";

const LABELS = {
  open: "Open",
  assigned: "Assigned",
  in_progress: "In Progress",
  resolved: "Resolved",
  closed: "Closed",
};

const StatusBadge = ({ status }) => (
  <span className={`badge badge-status-${status}`}>{LABELS[status] || status}</span>
);

export default StatusBadge;
