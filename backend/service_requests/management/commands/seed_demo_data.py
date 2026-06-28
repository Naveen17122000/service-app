"""
Seed the database with demo data for local development / interview demos.

Usage:
    python manage.py seed_demo_data

Creates:
  - 1 admin   (admin@portal.com   / Admin@1234)
  - 2 clients (client1@portal.com / Client@1234, client2@portal.com / Client@1234)
  - 2 developers (dev1@portal.com / Dev@1234, dev2@portal.com / Dev@1234)
  - 2 projects
  - 6 service requests across various statuses/priorities
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from projects.models import Project
from service_requests.models import ServiceRequest
from service_requests.signals import request_created, request_assigned, request_status_changed

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with demo users, projects, and service requests."

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            username="admin", email="admin@portal.com",
            defaults={"role": "admin", "first_name": "Portal", "last_name": "Admin", "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password("Admin@1234")
            admin.save()

        client1, c1 = User.objects.get_or_create(
            username="client1", email="client1@portal.com",
            defaults={"role": "client", "first_name": "Asha", "last_name": "Rao", "company_name": "Acme Corp"},
        )
        if c1:
            client1.set_password("Client@1234")
            client1.save()

        client2, c2 = User.objects.get_or_create(
            username="client2", email="client2@portal.com",
            defaults={"role": "client", "first_name": "Vikram", "last_name": "Mehta", "company_name": "Globex Ltd"},
        )
        if c2:
            client2.set_password("Client@1234")
            client2.save()

        dev1, d1 = User.objects.get_or_create(
            username="dev1", email="dev1@portal.com",
            defaults={"role": "developer", "first_name": "Neha", "last_name": "Sharma"},
        )
        if d1:
            dev1.set_password("Dev@1234")
            dev1.save()

        dev2, d2 = User.objects.get_or_create(
            username="dev2", email="dev2@portal.com",
            defaults={"role": "developer", "first_name": "Rohit", "last_name": "Verma"},
        )
        if d2:
            dev2.set_password("Dev@1234")
            dev2.save()

        project1, _ = Project.objects.get_or_create(
            name="Website Revamp", client=client1,
            defaults={"description": "Full redesign of the corporate website.", "status": "active"},
        )
        project2, _ = Project.objects.get_or_create(
            name="Inventory System", client=client2,
            defaults={"description": "Internal inventory management tool.", "status": "planning"},
        )

        demo_requests = [
            ("Homepage banner broken on mobile", "The hero banner overflows on small screens.", "high", client1, project1, "open", None),
            ("Add dark mode toggle", "Clients have requested a dark mode option.", "medium", client1, project1, "assigned", dev1),
            ("Checkout button unresponsive", "Clicking checkout does nothing on Safari.", "urgent", client1, project1, "in_progress", dev1),
            ("Generate monthly sales report", "Need a CSV export of monthly sales.", "medium", client2, project2, "resolved", dev2),
            ("Login page typo", "‘Forgot Pasword’ should be ‘Forgot Password’.", "low", client2, project2, "closed", dev2),
            ("Set up staging environment", "Need a staging server mirroring production.", "high", client2, None, "open", None),
        ]

        for title, desc, priority, client_user, project, status, dev in demo_requests:
            if ServiceRequest.objects.filter(title=title, client=client_user).exists():
                continue

            sr = ServiceRequest.objects.create(
                title=title, description=desc, priority=priority, client=client_user, project=project,
            )
            request_created.send(sender=ServiceRequest, instance=sr, actor=client_user)

            if dev:
                sr.assigned_to = dev
                sr.status = "assigned"
                sr.save()
                request_assigned.send(sender=ServiceRequest, instance=sr, actor=admin, developer=dev)

                if status in ("in_progress", "resolved", "closed"):
                    old = sr.status
                    sr.status = "in_progress"
                    sr.save()
                    request_status_changed.send(sender=ServiceRequest, instance=sr, actor=dev, old_status=old, new_status="in_progress")

                if status in ("resolved", "closed"):
                    old = sr.status
                    sr.status = "resolved"
                    sr.resolution_notes = "Fixed and verified."
                    sr.save()
                    request_status_changed.send(sender=ServiceRequest, instance=sr, actor=dev, old_status=old, new_status="resolved")

                if status == "closed":
                    old = sr.status
                    sr.status = "closed"
                    sr.save()
                    request_status_changed.send(sender=ServiceRequest, instance=sr, actor=admin, old_status=old, new_status="closed")

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
        self.stdout.write("Login credentials:")
        self.stdout.write("  Admin     -> admin@portal.com / Admin@1234")
        self.stdout.write("  Client 1  -> client1@portal.com / Client@1234")
        self.stdout.write("  Client 2  -> client2@portal.com / Client@1234")
        self.stdout.write("  Developer -> dev1@portal.com / Dev@1234")
        self.stdout.write("  Developer -> dev2@portal.com / Dev@1234")
