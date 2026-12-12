# MISEREQ on Render Free with Docker

This configuration prepares a demonstration deployment. It does not provision
an external database, persistent attachments, email delivery, or a queue worker.
The Docker image must still be built and verified on Render.

## Create the web service

1. Open https://dashboard.render.com/ and choose **New > Blueprint**.
2. Connect `midddddiana24/MISEREQ-1.0`, select `main`, and use `render.yaml`.
3. Confirm that the web service is **Free** before creating resources. No paid
   database, worker, or disk is included in this blueprint.
4. Supply `APP_KEY` and the six external MySQL settings requested by the form.
   These belong in Render Environment, never GitHub.
5. Deploy and inspect the build and runtime logs.

Alternatively choose **New > Web Service**, connect the same repository, select
**Docker** and **Free**, and use `./Dockerfile`. Leave Docker Command blank.
Manually copy all environment settings from `render.yaml` in this alternative.
The image serves only `public/` and listens on Render's `PORT` (default 10000).

## External MySQL

Render Free does not include managed MySQL. Supply an externally accessible
MySQL/MariaDB instance using these keys:

```text
DB_CONNECTION=mysql
DB_HOST=the-provider-hostname
DB_PORT=the-provider-port
DB_DATABASE=the-provider-database-name
DB_USERNAME=the-provider-username
DB_PASSWORD=the-provider-password
```

Do not set DB_READ_HOST or DB_WRITE_HOST to localhost. Preserve the provider's
TLS requirements. If a CA file is required, provide it as a Render secret file
and set MYSQL_ATTR_SSL_CA to its runtime path. Do not disable certificate checks.

For a trial, the existing Wasmer database may be usable externally while that
database remains provisioned, subject to its connection/TLS requirements. Test
connectivity first. Do not delete the Wasmer database while Render depends on it.
Prefer a separate test database. Do not point both apps at live records casually.

For a **new, empty test database**, set `RUN_MIGRATIONS=true`, deploy, check that
all migrations succeed, then set it back to `false` and redeploy. The startup
script runs migrations before serving traffic, and stops on failure. It never
runs seeders or creates default admin credentials. For an existing database,
review pending migrations before enabling this switch. Never use migrate:fresh.
Do not also import the empty schema into tables already created by migrations.

## Application key and URL

Generate a new key locally with `php artisan key:generate --show` for a new test
installation. Store the full `base64:...` result in APP_KEY. If intentionally
reusing an existing database containing encrypted data, retain its original
application key. Do not generate a different key on every deployment.

If APP_URL is absent, startup uses RENDER_EXTERNAL_URL. With a custom domain,
set APP_URL explicitly to its HTTPS URL. HTTPS is terminated by Render and the
existing trusted-proxy middleware handles forwarded HTTPS headers.

## Email and registration

The initial blueprint uses `MAIL_MAILER=array`: **emails are not sent or saved**.
This avoids Gmail SMTP failures during the first boot. Consequently email
verification/password recovery are not end-to-end functional yet. Do not
disable verification to hide this limitation. Configure and test an HTTPS email
provider before inviting users. Existing mailer configuration names alone do
not install each provider SDK or configure its credentials; that integration
is a separate step. Render Free blocks ordinary Gmail SMTP ports 465 and 587.

To keep an existing Gmail sender, follow [Gmail API setup](GMAIL-API-RENDER.md).
The included gmail_api transport uses HTTPS and requires Google OAuth credentials.

## PDFs, jobs, uploads, and backups

- `PDF_PREGENERATE=false` prevents PDF cache warming during record writes.
  Manual PDF exports still render with Dompdf and need memory/performance tests.
- `QUEUE_CONNECTION=sync` runs notification jobs during the HTTP request.
  It does not create a background worker. Configure a real worker before
  switching to database queues, or jobs will remain pending.
- Local uploads, PDF caches and backups are **temporary on Render Free** and
  disappear on restarts, redeploys, or idle shutdown. The database may retain
  attachment rows even after files disappear. Use only disposable test files
  until private persistent storage has been integrated and tested. Changing
  FILESYSTEM_DISK alone does not switch the app's explicitly named secure disk.
- Windows scheduler/backup scripts do not run in this Linux container. A verified
  external backup and scheduler strategy is still required. The image does not
  install MySQL dump/restore clients. Do not treat built-in backups as operational.
- The Render health check uses `/`, not `/health`; the latter also checks backup
  freshness. A green Render deploy does not certify the backup policy.
- Free instances sleep when idle. Memory is bounded; this configuration does
  not guarantee that the earlier Wasmer submission memory fault is resolved.

## Acceptance checks

After the first successful image build, confirm homepage/login HTTP 200,
database migrations, a controlled admin provisioning process, registration and
real email delivery, request submission without/with a disposable attachment,
status changes, notifications, PDF export, and ownership restrictions. Confirm
attachment persistence across redeployment after persistent storage is added.

Official references:
- https://render.com/docs/docker
- https://render.com/docs/free
- https://render.com/docs/web-services

## Local Docker check (optional)

With Docker installed, `docker build -t misereq-render .` builds the same image.
Run it with `docker run --rm -p 10000:10000 --env-file .env.render misereq-render`.
Keep `.env.render` private; use a test database, stable APP_KEY, and local
APP_URL=http://localhost:10000 with FORCE_HTTPS=false and
SESSION_SECURE_COOKIE=false only for this local HTTP test.
