from django.urls import path
from .views import ActivityLogListView

urlpatterns = [
    path("requests/<int:request_id>/activity/", ActivityLogListView.as_view(), name="request-activity"),
]
