"""
service_requests/tests.py

Integration tests covering:
  - Role-based access control (a client cannot see another client's
    requests; a developer only sees requests assigned to them)
  - Status state machine (valid transitions allowed, invalid rejected)
  - Signal side effects: creating a request notifies admins + writes an
    activity log; assigning a developer notifies them; resolving a
    request notifies the client.
"""
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import ServiceRequest
from notifications.models import Notification
from activity_logs.models import ActivityLog

User = get_user_model()


class ServiceRequestRBACTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin1", email="admin1@example.com", password="pass12345", role="admin")
        self.client_a = User.objects.create_user(username="clienta", email="clienta@example.com", password="pass12345", role="client")
        self.client_b = User.objects.create_user(username="clientb", email="clientb@example.com", password="pass12345", role="client")
        self.dev1 = User.objects.create_user(username="dev1", email="dev1@example.com", password="pass12345", role="developer")

        self.req_a = ServiceRequest.objects.create(title="A's request", description="...", client=self.client_a)
        self.req_b = ServiceRequest.objects.create(title="B's request", description="...", client=self.client_b)

    def test_client_only_sees_own_requests(self):
        self.client.force_authenticate(user=self.client_a)
        url = reverse("servicerequest-list")
        response = self.client.get(url)
        ids = [r["id"] for r in response.data["results"]]
        self.assertIn(self.req_a.id, ids)
        self.assertNotIn(self.req_b.id, ids)

    def test_admin_sees_all_requests(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("servicerequest-list")
        response = self.client.get(url)
        ids = [r["id"] for r in response.data["results"]]
        self.assertIn(self.req_a.id, ids)
        self.assertIn(self.req_b.id, ids)

    def test_developer_cannot_create_request(self):
        self.client.force_authenticate(user=self.dev1)
        url = reverse("servicerequest-list")
        response = self.client.post(url, {"title": "New", "description": "...", "priority": "low"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_client_create_request_creates_activity_log_and_admin_notification(self):
        self.client.force_authenticate(user=self.client_a)
        url = reverse("servicerequest-list")
        response = self.client.post(url, {"title": "New issue", "description": "It is broken", "priority": "high"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        new_req_id = response.data["id"]
        self.assertTrue(ActivityLog.objects.filter(service_request_id=new_req_id).exists())
        self.assertTrue(Notification.objects.filter(user=self.admin, service_request_id=new_req_id).exists())


class ServiceRequestStateMachineTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin2", email="admin2@example.com", password="pass12345", role="admin")
        self.client_a = User.objects.create_user(username="clienta2", email="clienta2@example.com", password="pass12345", role="client")
        self.dev1 = User.objects.create_user(username="dev2", email="dev2@example.com", password="pass12345", role="developer")
        self.req = ServiceRequest.objects.create(title="Issue", description="...", client=self.client_a)

    def test_admin_assign_moves_status_to_assigned_and_notifies_developer(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("servicerequest-assign", kwargs={"pk": self.req.pk})
        response = self.client.post(url, {"assigned_to": self.dev1.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.req.refresh_from_db()
        self.assertEqual(self.req.status, ServiceRequest.Status.ASSIGNED)
        self.assertEqual(self.req.assigned_to_id, self.dev1.id)
        self.assertTrue(Notification.objects.filter(user=self.dev1, service_request=self.req).exists())

    def test_invalid_status_transition_rejected(self):
        # open -> resolved is not a legal direct transition
        self.client.force_authenticate(user=self.admin)
        url = reverse("servicerequest-detail", kwargs={"pk": self.req.pk})
        response = self.client.patch(url, {"status": "resolved", "resolution_notes": "done"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_developer_resolve_requires_notes_and_notifies_client(self):
        self.req.assigned_to = self.dev1
        self.req.status = ServiceRequest.Status.IN_PROGRESS
        self.req.save()

        self.client.force_authenticate(user=self.dev1)
        url = reverse("servicerequest-detail", kwargs={"pk": self.req.pk})

        # Missing resolution notes -> rejected
        response = self.client.patch(url, {"status": "resolved"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # With notes -> accepted, client notified
        response = self.client.patch(url, {"status": "resolved", "resolution_notes": "Fixed the bug."})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(Notification.objects.filter(user=self.client_a, service_request=self.req).exists())

    def test_developer_cannot_reassign_request(self):
        self.req.assigned_to = self.dev1
        self.req.status = ServiceRequest.Status.ASSIGNED
        self.req.save()

        self.client.force_authenticate(user=self.dev1)
        url = reverse("servicerequest-detail", kwargs={"pk": self.req.pk})
        response = self.client.patch(url, {"assigned_to": self.admin.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class AdminStatsTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin3", email="admin3@example.com", password="pass12345", role="admin")
        self.client_a = User.objects.create_user(username="clienta3", email="clienta3@example.com", password="pass12345", role="client")
        ServiceRequest.objects.create(title="R1", description="...", client=self.client_a, status="open", priority="low")
        ServiceRequest.objects.create(title="R2", description="...", client=self.client_a, status="resolved", priority="high")

    def test_stats_endpoint_admin_only(self):
        self.client.force_authenticate(user=self.client_a)
        response = self.client.get(reverse("servicerequest-stats"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.admin)
        response = self.client.get(reverse("servicerequest-stats"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["total_requests"], 2)
