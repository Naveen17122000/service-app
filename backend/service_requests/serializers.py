"""
service_requests/serializers.py

- ServiceRequestSerializer: main read/write serializer. Nested
  `client_detail` / `assigned_to_detail` / `project_detail` are
  populated via select_related() in the view's queryset (N+1 fix).
- Role-aware field locking: which fields a user may WRITE depends on
  their role, enforced in `validate()` / `update()` - not just the UI.
- Status transitions are validated against ServiceRequest.can_transition_to().
- AssignSerializer: small serializer used by the admin-only /assign/ action.
"""
from django.contrib.auth import get_user_model
from rest_framework import serializers
from users.serializers import UserSerializer
from projects.serializers import ProjectSerializer
from .models import ServiceRequest

User = get_user_model()


class ServiceRequestSerializer(serializers.ModelSerializer):
    client_detail = UserSerializer(source="client", read_only=True)
    assigned_to_detail = UserSerializer(source="assigned_to", read_only=True)
    project_detail = ProjectSerializer(source="project", read_only=True)
    attachments_count = serializers.IntegerField(source="attachments.count", read_only=True)

    class Meta:
        model = ServiceRequest
        fields = [
            "id", "title", "description", "priority", "status",
            "client", "client_detail",
            "assigned_to", "assigned_to_detail",
            "project", "project_detail",
            "resolution_notes", "due_date",
            "attachments_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "client"]

    # ------------------------------------------------------------------
    def validate(self, attrs):
        request = self.context["request"]
        user = request.user
        instance = self.instance

        new_status = attrs.get("status")

        if instance is None:
            # CREATE - only clients create requests (enforced in the view
            # too). Force-default values that must not be client-controlled.
            attrs["status"] = ServiceRequest.Status.OPEN
            attrs.pop("assigned_to", None)
            return attrs

        # UPDATE -------------------------------------------------------
        if user.is_client:
            # Clients cannot change anything once submitted, except via
            # the dedicated comment/attachment endpoints. Reject any
            # attempt to mutate protected fields.
            protected = {"status", "assigned_to", "priority", "resolution_notes", "project", "title", "description"}
            attempted = protected.intersection(attrs.keys())
            if attempted:
                raise serializers.ValidationError(
                    {f: "Clients cannot modify this field after submission." for f in attempted}
                )

        if user.is_developer:
            # Developers may only update status & resolution_notes on
            # requests assigned to them (object permission already
            # enforces "assigned to them").
            allowed = {"status", "resolution_notes"}
            attempted = set(attrs.keys()) - allowed
            if attempted:
                raise serializers.ValidationError(
                    {f: "Developers can only update status and resolution notes." for f in attempted}
                )

        if new_status and not instance.can_transition_to(new_status):
            raise serializers.ValidationError(
                {"status": f"Cannot transition from '{instance.status}' to '{new_status}'."}
            )

        if new_status == ServiceRequest.Status.RESOLVED and not attrs.get("resolution_notes", instance.resolution_notes):
            raise serializers.ValidationError(
                {"resolution_notes": "Resolution notes are required when marking a request as resolved."}
            )

        return attrs

    def create(self, validated_data):
        validated_data["client"] = self.context["request"].user
        return super().create(validated_data)


class AssignRequestSerializer(serializers.Serializer):
    """Used by the admin-only POST /requests/{id}/assign/ action."""
    assigned_to = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(role="developer"))

    def update(self, instance, validated_data):
        instance.assigned_to = validated_data["assigned_to"]
        if instance.status == ServiceRequest.Status.OPEN:
            instance.status = ServiceRequest.Status.ASSIGNED
        instance.save(update_fields=["assigned_to", "status", "updated_at"])
        return instance
