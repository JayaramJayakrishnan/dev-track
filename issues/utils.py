import json
from pathlib import Path
from typing import Any

from rest_framework import status
from rest_framework.request import Request

from .models import CriticalIssue, Issue, LowPriorityIssue, Reporter


BASE_DIR = Path(__file__).resolve().parent.parent
REPORTERS_FILE = BASE_DIR / "reporters.json"
ISSUES_FILE = BASE_DIR / "issues.json"
JsonDict = dict[str, Any]
JsonList = list[JsonDict]


class ServiceError(Exception):
    def __init__(self, message: str, status_code: int) -> None:
        super().__init__(message)
        self.message: str = message
        self.status_code: int = status_code


def read_json_file(file_path: Path) -> JsonList:
    if not file_path.exists():
        return []

    with open(file_path, "r", encoding="utf-8") as file_handle:
        try:
            return json.load(file_handle)
        except json.JSONDecodeError:
            return []


def write_json_file(file_path: Path, data: JsonList) -> None:
    with open(file_path, "w", encoding="utf-8") as file_handle:
        json.dump(data, file_handle, indent=2)


def get_int_query_param(request: Request, key: str) -> int | None:
    value = request.GET.get(key)
    if value is None:
        return None

    try:
        return int(value)
    except ValueError as exc:
        raise ServiceError(f"Invalid {key}", status.HTTP_400_BAD_REQUEST) from exc


def find_by_id(records: JsonList, record_id: int) -> JsonDict | None:
    for record in records:
        if record.get("id") == record_id:
            return record
    return None


def reporter_exists(reporter_id: int) -> bool:
    reporters = read_json_file(REPORTERS_FILE)
    return find_by_id(reporters, reporter_id) is not None


def get_reporters(reporter_id: int | None = None) -> JsonDict | JsonList:
    reporters = read_json_file(REPORTERS_FILE)

    if reporter_id is not None:
        reporter = find_by_id(reporters, reporter_id)
        if reporter is None:
            raise ServiceError("Reporter not found", status.HTTP_404_NOT_FOUND)
        return reporter

    return reporters


def create_reporter(data: JsonDict) -> JsonDict:
    try:
        reporter = Reporter(
            id=data["id"],
            name=data["name"],
            email=data["email"],
            team=data["team"],
        )
        reporter.validate()
    except KeyError as exc:
        raise ServiceError(
            f"Missing field: {exc.args[0]}",
            status.HTTP_400_BAD_REQUEST,
        ) from exc
    except ValueError as exc:
        raise ServiceError(str(exc), status.HTTP_400_BAD_REQUEST) from exc

    reporters = read_json_file(REPORTERS_FILE)
    if find_by_id(reporters, reporter.id):
        raise ServiceError(
            "Reporter with this ID already exists",
            status.HTTP_400_BAD_REQUEST,
        )

    reporter_data = reporter.to_dict()
    reporters.append(reporter_data)
    write_json_file(REPORTERS_FILE, reporters)
    return reporter_data


def build_issue(data: JsonDict) -> Issue:
    # Use the specialized subclass only when the priority changes the message behavior.
    issue_class: type[Issue] = Issue
    if data["priority"] == "critical":
        issue_class = CriticalIssue
    elif data["priority"] == "low":
        issue_class = LowPriorityIssue

    return issue_class(
        id=data["id"],
        title=data["title"],
        description=data["description"],
        status=data["status"],
        priority=data["priority"],
        reporter_id=data["reporter_id"],
    )


def get_issues(
    issue_id: int | None = None,
    status_filter: str | None = None,
) -> JsonDict | JsonList:
    issues = read_json_file(ISSUES_FILE)

    if issue_id is not None:
        issue = find_by_id(issues, issue_id)
        if issue is None:
            raise ServiceError("Issue not found", status.HTTP_404_NOT_FOUND)
        return issue

    if status_filter:
        return [issue for issue in issues if issue.get("status") == status_filter]

    return issues


def create_issue(data: JsonDict) -> JsonDict:
    try:
        issue = build_issue(data)
        issue.validate()
    except KeyError as exc:
        raise ServiceError(
            f"Missing field: {exc.args[0]}",
            status.HTTP_400_BAD_REQUEST,
        ) from exc
    except ValueError as exc:
        raise ServiceError(str(exc), status.HTTP_400_BAD_REQUEST) from exc

    if not reporter_exists(issue.reporter_id):
        raise ServiceError("Reporter not found", status.HTTP_400_BAD_REQUEST)

    issues = read_json_file(ISSUES_FILE)
    if find_by_id(issues, issue.id):
        raise ServiceError(
            "Issue with this ID already exists",
            status.HTTP_400_BAD_REQUEST,
        )

    issue_data = issue.to_dict()
    issues.append(issue_data)
    write_json_file(ISSUES_FILE, issues)

    # Keep the stored record clean and add the human-friendly message only to the API response.
    response_data = issue_data.copy()
    response_data["message"] = issue.describe()
    return response_data
