import json
from pathlib import Path

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import CriticalIssue, Issue, LowPriorityIssue, Reporter


BASE_DIR = Path(__file__).resolve().parent.parent
REPORTERS_FILE = BASE_DIR / "reporters.json"
ISSUES_FILE = BASE_DIR / "issues.json"


def read_json_file(file_path):
    if not file_path.exists():
        return []

    with open(file_path, "r", encoding="utf-8") as file_handle:
        try:
            data = json.load(file_handle)
        except json.JSONDecodeError:
            return []
    return data


def write_json_file(file_path, data):
    with open(file_path, "w", encoding="utf-8") as file_handle:
        json.dump(data, file_handle, indent=2)


def parse_request_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON body")


def get_int_query_param(request, key):
    value = request.GET.get(key)
    if value is None:
        return None

    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"Invalid {key}") from exc


def find_by_id(records, record_id):
    for record in records:
        if record.get("id") == record_id:
            return record
    return None


def reporter_exists(reporter_id):
    reporters = read_json_file(REPORTERS_FILE)
    return find_by_id(reporters, reporter_id) is not None


@csrf_exempt
def reporters_view(request):
    if request.method == "POST":
        return create_reporter(request)
    if request.method == "GET":
        return get_reporters(request)
    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def issues_view(request):
    if request.method == "POST":
        return create_issue(request)
    if request.method == "GET":
        return get_issues(request)
    return JsonResponse({"error": "Method not allowed"}, status=405)


def create_reporter(request):
    try:
        data = parse_request_body(request)
        reporter = Reporter(
            id=data["id"],
            name=data["name"],
            email=data["email"],
            team=data["team"],
        )
        reporter.validate()
    except KeyError as exc:
        return JsonResponse({"error": f"Missing field: {exc.args[0]}"}, status=400)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    reporters = read_json_file(REPORTERS_FILE)
    if find_by_id(reporters, reporter.id):
        return JsonResponse({"error": "Reporter with this ID already exists"}, status=400)

    reporters.append(reporter.to_dict())
    write_json_file(REPORTERS_FILE, reporters)
    return JsonResponse(reporter.to_dict(), status=201)


def get_reporters(request):
    reporters = read_json_file(REPORTERS_FILE)

    try:
        reporter_id = get_int_query_param(request, "id")
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    if reporter_id is not None:
        reporter = find_by_id(reporters, reporter_id)
        if reporter is None:
            return JsonResponse({"error": "Reporter not found"}, status=404)
        return JsonResponse(reporter, status=200)

    return JsonResponse(reporters, safe=False, status=200)


def create_issue(request):
    try:
        data = parse_request_body(request)
        issue_class = Issue
        if data["priority"] == "critical":
            issue_class = CriticalIssue
        elif data["priority"] == "low":
            issue_class = LowPriorityIssue

        issue = issue_class(
            id=data["id"],
            title=data["title"],
            description=data["description"],
            status=data["status"],
            priority=data["priority"],
            reporter_id=data["reporter_id"],
        )
        issue.validate()
    except KeyError as exc:
        return JsonResponse({"error": f"Missing field: {exc.args[0]}"}, status=400)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    if not reporter_exists(issue.reporter_id):
        return JsonResponse({"error": "Reporter not found"}, status=400)

    issues = read_json_file(ISSUES_FILE)
    if find_by_id(issues, issue.id):
        return JsonResponse({"error": "Issue with this ID already exists"}, status=400)

    issue_data = issue.to_dict()
    issues.append(issue_data)
    write_json_file(ISSUES_FILE, issues)

    response_data = issue_data.copy()
    response_data["message"] = issue.describe()
    return JsonResponse(response_data, status=201)


def get_issues(request):
    issues = read_json_file(ISSUES_FILE)

    try:
        issue_id = get_int_query_param(request, "id")
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    status_filter = request.GET.get("status")

    if issue_id is not None:
        issue = find_by_id(issues, issue_id)
        if issue is None:
            return JsonResponse({"error": "Issue not found"}, status=404)
        return JsonResponse(issue, status=200)

    if status_filter:
        filtered_issues = [issue for issue in issues if issue.get("status") == status_filter]
        return JsonResponse(filtered_issues, safe=False, status=200)

    return JsonResponse(issues, safe=False, status=200)
