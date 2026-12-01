# Giya

Giya (Integrated Management for Academic and Clinical Excellence) is a Django web application for allied health students. It brings account management, class schedules, tasks, clinical logs, budgeting, and notifications into one workspace.

## Features

- Register, sign in, edit a profile, change passwords, and log out
- View a personalized dashboard and manage users when signed in as staff
- Create and manage class schedules in a calendar
- Create, edit, complete, and delete tasks
- Record clinical duty details and review clinical logs
- Track allowances and expenses, including budgets and summaries
- Receive and manage in-app notifications
- Use Django's admin interface

## Requirements

- Windows
- Python 3.10 or newer
- PowerShell

## Run the project

Open the project folder in VS Code and run these commands in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

If PowerShell blocks virtual-environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

You can also run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

## Database configuration

The project uses SQLite by default when `DATABASE_URL` is unset.

To use Supabase PostgreSQL, create a `.env` file in the project root:

```dotenv
DJANGO_SECRET_KEY=replace-with-a-generated-secret
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/postgres
```

URL-encode special characters in the database password. `.env` is ignored by Git and must not contain production credentials or be committed.

After changing database settings, run:

```powershell
python manage.py migrate
```

## Main pages

| Page | URL |
|---|---|
| Register | <http://127.0.0.1:8000/register/> |
| Log in | <http://127.0.0.1:8000/login/> |
| Dashboard | <http://127.0.0.1:8000/> |
| Schedule | <http://127.0.0.1:8000/schedule/> |
| Tasks | <http://127.0.0.1:8000/tasks/> |
| Clinical log | <http://127.0.0.1:8000/clinical/> |
| Budget | <http://127.0.0.1:8000/budget/> |
| Profile | <http://127.0.0.1:8000/profile/> |
| Notifications | <http://127.0.0.1:8000/notifications/> |
| Admin | <http://127.0.0.1:8000/admin/> |

## Create an admin account

```powershell
python manage.py createsuperuser
python manage.py runserver
```

## Run tests

```powershell
python manage.py test
```

## Project structure

```text
Giya/           Django project settings and root routes
accounts/       Registration, login, profile, and password management
dashboard/      Main dashboard and staff user management
schedule/       Class calendar and schedule management
tasks/          Task creation and status management
clinical/       Clinical duty and procedure logging
budget/         Allowances, expenses, and budget summaries
notifications/  In-app notification delivery and preferences
templates/      Shared and app-specific HTML templates
docs/           Project documentation
```
