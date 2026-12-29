# DaurComm API

FastAPI application for identity, organisation membership, projects and tasks.

## Local setup

From this directory:

~~~bash
python -m venv .venv
# Activate the environment, then:
pip install -e ".[dev]"
alembic upgrade head
uvicorn daurcomm_api.main:app --reload --app-dir src
~~~

## Create the first administrator

There is no public self-registration endpoint. After applying migrations, create the initial administrator interactively:

~~~bash
python -m daurcomm_api.cli create-admin --email admin@example.com --name "DaurComm Admin"
~~~

The password is prompted without echoing it. Do not pass passwords as command-line arguments or commit them to the repository.

## Initial endpoints

- POST /api/v1/auth/login: exchange email/password for a short-lived bearer token.
- GET /api/v1/auth/me: return the authenticated employee profile.
- GET /api/v1/organization/users: list active employees for managers and administrators.
- POST /api/v1/organization/users: administrators create employee accounts.
- GET/POST /api/v1/projects: list accessible projects and create projects.
- GET/PATCH /api/v1/projects/{id}: view or update an accessible project.
- GET/POST /api/v1/projects/{id}/members: view or add project members.
- GET/POST /api/v1/projects/{id}/tasks: view or create project tasks.
- PATCH /api/v1/tasks/{id}: update a task under project access rules.
- GET/PUT /api/v1/tasks/{id}/assignees: view or replace task assignments.

## Permission model

- Administrators can access all projects in the DaurComm organisation.
- Managers can create projects and manage projects where they are owner or editor.
- Employees can access only projects they are members of.
- Project members may update the status of tasks assigned to them. They cannot change task scope, priority, deadlines or assignments.
- Project owners/editors manage project details, members, tasks and assignments.
- Cross-organisation users cannot be added to a project.

The API enforces these rules. Frontend visibility is not a security boundary.

## Checks

~~~bash
ruff check src tests
pytest
~~~

Tests use an isolated in-memory SQLite database. The production database is PostgreSQL.
