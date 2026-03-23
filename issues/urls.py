from django.urls import path

from .views import IssueListCreateAPIView, ReporterListCreateAPIView


urlpatterns = [
    path("reporters/", ReporterListCreateAPIView.as_view(), name="reporters"),
    path("issues/", IssueListCreateAPIView.as_view(), name="issues"),
]
