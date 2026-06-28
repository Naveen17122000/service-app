import React from "react";

const LABELS = {
  low: "Low",
  medium: "Medium",
  high: "High",
  urgent: "Urgent",
};

const PriorityBadge = ({ priority }) => (
  <span className={`badge badge-priority-${priority}`}>{LABELS[priority] || priority}</span>
);

export default PriorityBadge;
