# Giya

Giya (Integrated Management for Academic and Clinical Excellence) is a responsive Django web application for allied health students. It brings class schedules, academic tasks, clinical case records, personal budgets, and in-app reminders into one workspace. Staff accounts also have an administrative dashboard for user account management.

## Live deployment

[Open Giya](https://giya-6zos.onrender.com)

## Features

- Email-based registration and sign-in, profile editing, password changes, and logout.
- Student dashboard with upcoming classes, task deadlines, clinical records, budget summaries, and notification counts.
- Weekly class schedule management with week and month calendar views.
- Course-based tasks with due dates, priority, and Not started, In progress, and Done statuses.
- Clinical case logging with area-specific case details.
- Daily, weekly, and monthly allowances, categorized expenses, and spending summaries.
- In-app reminders for upcoming classes, task deadlines, and budget or clinical events.
- Staff dashboard with user search, account editing, and user deletion confirmation.
- Responsive layouts and custom 403, 404, and 500 error pages.

The application does not include Google Calendar synchronization, external school or hospital data feeds, supervisor verification, bank integration, collaboration, or email/SMS/push notification delivery.

## Demo accounts

Use these accounts to explore the deployed application:

| Role | Email | Password |
|---|---|---|
| Admin | `francisearl.brigoli@cit.edu` | `francisearl_081105` |
| User | `francisearlbrigoli17@gmail.com` | `francisearl_081105` |

## Technology

- Python 3.10 or later
- Django 5.1 or later, but earlier than 6.0
- PostgreSQL for the hosted deployment; SQLite can be used for a fresh local setup when `DATABASE_URL` is unset
- Django templates for server-rendered pages
- WhiteNoise for production static files
- Gunicorn as the production web server

## Project structure

```text
Giya/                 Django project settings, WSGI, and root routes
accounts/             Registration, email login, profiles, and password management
dashboard/            Student dashboard and staff user management
schedule/             Class calendar and schedule management
clinical/             Clinical case logging
tasks/                Course tasks and status management
budget/               Allowances, expenses, and spending summaries
notifications/        In-app notifications, preferences, and reminder generation
templates/            Shared pages, feature pages, and custom error pages
static/               CSS, JavaScript, and image assets
DEPLOYMENT.md         Production deployment configuration and checklist
manage.py             Django command-line utility
requirements.txt      Python dependencies
```

## Run locally on Windows

Run these commands in PowerShell from the project directory containing `manage.py`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. If PowerShell blocks virtual environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

You can use the virtual environment’s Python directly if activation is unavailable:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

`.env.example` contains local development values. The local `.env` file is ignored by Git. Set `DJANGO_DEBUG=True` for the normal detailed development error pages, or `DJANGO_DEBUG=False` to preview the custom error pages. `DJANGO_PRODUCTION` should remain `False` locally.

## Database configuration

When `DATABASE_URL` is unset, the project uses SQLite locally. To use a PostgreSQL database, set `DATABASE_URL` in `.env`:

```dotenv
DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE
```

URL-encode special characters in the database password. Keep database credentials and `DJANGO_SECRET_KEY` out of source control. Apply migrations after changing the database:

```powershell
python manage.py migrate
```

## Main pages

| Page | Local URL |
|---|---|
| Landing page | <http://127.0.0.1:8000/> |
| Register | <http://127.0.0.1:8000/register/> |
| Log in | <http://127.0.0.1:8000/login/> |
| Dashboard | <http://127.0.0.1:8000/dashboard/> |
| Schedule | <http://127.0.0.1:8000/schedule/> |
| Tasks | <http://127.0.0.1:8000/tasks/> |
| Clinical cases | <http://127.0.0.1:8000/clinical/> |
| Budget | <http://127.0.0.1:8000/budget/> |
| Notifications | <http://127.0.0.1:8000/notifications/> |
| Profile | <http://127.0.0.1:8000/profile/> |
| Staff user management | <http://127.0.0.1:8000/manage-users/> |
| Django admin | <http://127.0.0.1:8000/admin/> |

## Create an administrator

Create a Django staff/superuser account for a local environment with:

```powershell
python manage.py createsuperuser
```

## Production deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for required environment variables, static file collection, migrations, and the Gunicorn start command. The deployed site must use `DJANGO_PRODUCTION=True` and `DJANGO_DEBUG=False`, with a production secret key, database URL, allowed hosts, and trusted CSRF origins configured on the hosting platform.

### Deployment steps followed

1. Prepare a hosted PostgreSQL database and copy its connection URL for the application service.
2. Connect the GitHub repository to Render and configure the web service using the included `render.yaml`.
3. Set the Render environment variables: `DJANGO_SECRET_KEY`, `DJANGO_PRODUCTION=True`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, and `DATABASE_URL`.
4. Build the service. The configured build command installs `requirements.txt`, collects static files with `collectstatic`, and applies database migrations.
5. Start the web service with Gunicorn: `gunicorn Giya.wsgi:application --bind 0.0.0.0:$PORT`.
6. Open [the deployed Giya site](https://giya-6zos.onrender.com) and confirm the site loads over HTTPS with its static assets.

The included Render configuration runs `collectstatic` and migrations during build. Do not run Django’s development server in production.

## Run tests

```powershell
python manage.py test
```
