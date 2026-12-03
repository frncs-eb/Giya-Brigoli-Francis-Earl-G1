# Giya

Giya (Integrated Management for Academic and Clinical Excellence) is a Django web application for allied health students. It brings account management, class schedules, tasks, clinical logs, budgeting, and notifications into one workspace.

## Project goals

The planned application brings together:

- Account registration and secure sign-in
- Class schedule and calendar management
- Task planning and reminders
- Clinical duty hours, case, and rotation logging
- Personal expense tracking and budget summaries
- A central dashboard

The application includes account registration and sign-in, a protected dashboard, class calendar, task management, clinical logs, budget and expense tracking, and in-app notifications. It does not provide advanced financial services, clinical verification, or collaboration workflows.

## Technology

- Python 3.10 or later
- Django 5.1 or later, but earlier than 6.0
- Supabase PostgreSQL for the shared application database
- SQLite fallback for local checks and automated tests when `DATABASE_URL` is unset
- Django templates for the web pages

## Project structure

```text
Giya/                 Django project configuration and root URL routes
accounts/             Account registration, authentication, profile editing, and tests
dashboard/            Protected dashboard and tests
templates/
  landing.html         Public landing page
  accounts/           Login, registration, and profile pages
  dashboard/          Dashboard page
  base.html            Shared page layout and navigation
.env.example          Template for local environment configuration
manage.py             Django command-line utility
requirements.txt      Python dependencies
```

## Run the project on Windows

Run these commands in **PowerShell** from the project directory—the folder that contains `manage.py`.

1. **Install Python.** Install Python 3.10 or later and make sure the Python launcher is available. Verify it in PowerShell:

   ```powershell
   py --version
   ```

2. **Create a Supabase project.** In the Supabase dashboard, create a project and set its database password. Open **Connect** and copy the PostgreSQL connection URI for your project. Keep the password private; do not paste it into source files or commit it to Git.

3. **Open the project directory.** In VS Code, open the `Giya-Brigoli-Francis-Earl-G1` folder, then select **Terminal > New Terminal**. Confirm that the terminal is in the folder containing `manage.py`:

   ```powershell
   Get-ChildItem manage.py
   ```

4. **Create a virtual environment** to keep the project dependencies separate:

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
| Landing page | <http://127.0.0.1:8000/> |
| Register | <http://127.0.0.1:8000/register/> |
| Log in | <http://127.0.0.1:8000/login/> |
| Dashboard | <http://127.0.0.1:8000/dashboard/> |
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
