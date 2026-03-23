# DevTrack

DevTrack is a minimal Django backend API for tracking engineering issues. It stores reporters and issues in JSON files and exposes endpoints that can be tested in Postman.

## How to run

1. Install Python 3.10+.
2. Install Django:

```bash
pip install django
```

3. Start the development server from the project root:

```bash
python manage.py runserver
```

4. Use Postman to call the API under `http://127.0.0.1:8000/api/`.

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

I kept the data layer file-based with `reporters.json` and `issues.json` instead of using Django models and a database because the brief explicitly asks for JSON storage. The OOP classes live in `issues/models.py` and handle validation plus object behavior, while `issues/views.py` focuses on HTTP request/response logic.

## Postman screenshots

Add at least:

- one successful request screenshot
- one failed request screenshot

You can place them in a `screenshots/` folder and link them here after testing locally.
