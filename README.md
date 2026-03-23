# DevTrack

DevTrack is a minimal Django REST Framework backend API for tracking engineering issues. It stores reporters and issues in JSON files and exposes class-based `GET` and `POST` endpoints that can be tested in Postman.

## How to run

1. Install Python 3.10+ and make sure `python` or `py` is available in your terminal.
2. Create and activate a virtual environment from the project root.

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

4. Start the development server from the project root:

```bash
python manage.py runserver
```

5. Use Postman to call the API under `http://127.0.0.1:8000/api/`.

If your machine does not expose `python`, replace commands above with the launcher available on your system, such as `py` on Windows or `python3` on macOS/Linux.

## Endpoints

### Reporters

- `POST /api/reporters/` creates a new reporter.
- `GET /api/reporters/` returns all reporters.
- `GET /api/reporters/?id=1` returns one reporter by ID.

Sample reporter payload:

```json
{
  "id": 1,
  "name": "Asha Patel",
  "email": "asha.patel@example.com",
  "team": "backend"
}
```

### Issues

- `POST /api/issues/` creates a new issue.
- `GET /api/issues/` returns all issues.
- `GET /api/issues/?id=1` returns one issue by ID.
- `GET /api/issues/?status=open` filters issues by status.

Sample issue payload:

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

## Design decision

I kept the data layer file-based with `reporters.json` and `issues.json` instead of using Django models and a database because the brief explicitly asks for JSON storage. The OOP classes live in `issues/models.py` and handle validation plus object behavior, while `issues/views.py` uses Django REST Framework class-based views for the API layer.

## Postman screenshots

Successful `GET /api/issues/` request:

![GET issues success](screenshots/GET_issues.png)

Pending:

- one failed request screenshot
