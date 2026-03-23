from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .utils import (
    ServiceError,
    create_issue,
    create_reporter,
    get_int_query_param,
    get_issues,
    get_reporters,
)


class ReporterListCreateAPIView(APIView):
    def get(self, request: Request) -> Response:
        try:
            reporter_id = get_int_query_param(request, "id")
            return Response(get_reporters(reporter_id), status=status.HTTP_200_OK)
        except ServiceError as exc:
            return Response({"error": exc.message}, status=exc.status_code)

    def post(self, request: Request) -> Response:
        try:
            reporter = create_reporter(request.data)
            return Response(reporter, status=status.HTTP_201_CREATED)
        except ServiceError as exc:
            return Response({"error": exc.message}, status=exc.status_code)


class IssueListCreateAPIView(APIView):
    def get(self, request: Request) -> Response:
        try:
            issue_id = get_int_query_param(request, "id")
            status_filter = request.GET.get("status")
            return Response(get_issues(issue_id, status_filter), status=status.HTTP_200_OK)
        except ServiceError as exc:
            return Response({"error": exc.message}, status=exc.status_code)

    def post(self, request: Request) -> Response:
        try:
            issue = create_issue(request.data)
            return Response(issue, status=status.HTTP_201_CREATED)
        except ServiceError as exc:
            return Response({"error": exc.message}, status=exc.status_code)
