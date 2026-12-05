# Production deployment

Use a hosting platform with Python support, HTTPS termination, and a PostgreSQL database. Keep production credentials in the platform's environment-variable settings; do not commit them or place them in source files.

## Required environment variables

Set these on the hosting platform:

```text
DJANGO_SECRET_KEY=<long-random-secret>
DJANGO_PRODUCTION=True
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-domain.example.com,www.your-domain.example.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://your-domain.example.com,https://www.your-domain.example.com
DATABASE_URL=<provider-postgresql-connection-url>
```

`DJANGO_PRODUCTION=True` enables deployment-only checks and secure defaults. `DJANGO_DEBUG` must be `False` in production. `DJANGO_ALLOWED_HOSTS` contains hostnames only. `DJANGO_CSRF_TRUSTED_ORIGINS` contains full origins including `https://`. HTTPS redirect, secure session/CSRF cookies, and HSTS are enabled by the production defaults; set `DJANGO_SECURE_SSL_REDIRECT=False` only if the hosting platform handles HTTPS in a way that makes redirects loop. Locally, `DJANGO_DEBUG=False` is allowed for checking custom error pages without production host settings.

Only enable `DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=True` and `DJANGO_SECURE_HSTS_PRELOAD=True` after confirming every subdomain uses HTTPS. HSTS preload is a browser-level opt-in and does not happen just by setting the variable.

## Build, release, and start commands

Configure the platform with these commands, or use the included `Procfile` for the web start command:

- Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Release or pre-deploy: `python manage.py migrate --noinput`
- Start: `gunicorn Giya.wsgi:application --bind 0.0.0.0:$PORT`

Do not start the deployed site with Django's development `runserver` command.

## Before opening the site

1. Confirm the platform variables above are set and the database URL points to the production PostgreSQL database.
2. Run `python manage.py check --deploy` in the configured deployment environment and address any warnings that apply to the hosting platform.
3. Confirm the build completed `collectstatic` and that pages load CSS, JavaScript, and images over HTTPS.
4. Confirm the release command applied migrations successfully.
5. Create the initial administrator with `python manage.py createsuperuser` using the platform's one-off command or shell feature.

The `.env.example` file is for local development only. `.env` is ignored by Git. Never copy production credentials into either file.
