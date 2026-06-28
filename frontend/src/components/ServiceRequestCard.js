import React from "react";
import { Link } from "react-router-dom";
import StatusBadge from "./StatusBadge";
import PriorityBadge from "./PriorityBadge";

const ServiceRequestCard = ({ request }) => (
  <Link to={`/requests/${request.id}`} className="request-card">
    <div className="request-card-header">
      <h3>{request.title}</h3>
      <span className="request-id">#{request.id}</span>
    </div>
    <p className="request-card-description">{request.description}</p>
    <div className="request-card-footer">
      <StatusBadge status={request.status} />
      <PriorityBadge priority={request.priority} />
      {request.project_detail && <span className="request-project">{request.project_detail.name}</span>}
      {request.assigned_to_detail && (
        <span className="request-assignee">Assigned: {request.assigned_to_detail.full_name}</span>
      )}
      {request.client_detail && (
        <span className="request-client">Client: {request.client_detail.full_name}</span>
      )}
      <span className="request-date">{new Date(request.created_at).toLocaleDateString()}</span>
    </div>
  </Link>
);

export default ServiceRequestCard;
