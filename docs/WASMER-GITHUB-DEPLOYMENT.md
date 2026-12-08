# MISEREQ on Wasmer Edge from GitHub

Updated 2026-10-11. This is a deployment plan for **user testing**, not a record of a completed deployment. The current checkout has no Git remote configured, and no Wasmer app, GitHub repository, or production database was created while writing this guide. Use a separate testing database and test accounts; do not publish the campus database or private attachments.

## 1. Check readiness before uploading

Wasmer supports GitHub-connected deployments and detects Laravel/PHP repositories, installs Composer dependencies, and serves `public/index.php`. Its app instances are ephemeral, so a working HTTP page by itself does **not** prove that uploads, queue jobs, scheduled backups, or mail work. See [Wasmer's GitHub guide](https://docs.wasmer.io/edge/git/wasmer-for-github/), [framework support](https://docs.wasmer.io/edge/learn/supported-frameworks-and-languages/), and [app lifecycle](https://docs.wasmer.io/edge/learn/apps/).

Before inviting users, resolve or consciously accept the current blockers in [the 2026-10-11 QA report](MISEREQ-FULL-QA-REPORT-2026-10-11.md): the complete regression suite has not yet produced a new exit-0 run; Composer found production dependency advisories; the local Apache health/ZIP and backup checks failed. The local failures do not establish what Wasmer's PHP runtime supports—check extensions and the deployed `/health` separately.

## 2. Put a reviewed release in GitHub

1. Create a **private** GitHub repository for MISEREQ. Review `git status`, staged files, and the commit before pushing; this checkout contains many local changes. This working copy currently has no Git remote, so add your new repository URL only after creating it on GitHub.
2. Keep `.env`, database dumps, backup ZIPs, logs, uploaded files, session data, and credentials out of Git. The project's `.gitignore` covers the main runtime paths, but inspect `git ls-files` as well as untracked files before the first push. Revoke any credential that was ever committed.
3. Push a reviewed branch (for example `main`) containing `composer.lock`, application code, migrations, public assets, and the configuration needed to build. Do **not** import the real campus user database just to make a demonstration work.
4. Sign in to [Wasmer](https://wasmer.io/), create an Edge app or use **Import from Git**, open the app's **Git** settings, authorize your GitHub account for this repository, select the repository and production branch, then deploy. If an organization owns the repository, its owner may need to approve the GitHub integration. Later pushes to that branch can trigger new deployments. [Official steps](https://docs.wasmer.io/edge/git/wasmer-for-github/).

## 3. Configure database and secrets

During Wasmer's import, enable a **MySQL** database for the app, or create one from the app's Databases tab. Wasmer injects `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USERNAME`, and `DB_PASSWORD`; its managed MySQL port is not necessarily 3306. **MISEREQ reads `DB_DATABASE`, not `DB_NAME`, and also has `DB_READ_HOST`/`DB_WRITE_HOST` overrides.** Before deploying, adapt the Laravel database config to use `DB_NAME` as a fallback for `DB_DATABASE`, and default read/write hosts to `DB_HOST` when their explicit overrides are absent. Then test an actual database connection and migrations; do not copy the local `.env` values (`127.0.0.1` and Windows paths) into Wasmer. Wasmer's managed database uses TLS; verify the Laravel PDO connection against it rather than assuming local MySQL behavior. [Wasmer database documentation](https://docs.wasmer.io/edge/learn/databases/).

Add these app variables in **Settings → Environment Vars** and use **Save and Redeploy**. Use real secret values in Wasmer's secret editor, never in `app.yaml` or Git:

| Setting | User-testing value or action |
|---|---|
| `APP_ENV`, `APP_DEBUG`, `APP_URL` | `production`, `false`, and the assigned HTTPS Wasmer URL |
| `APP_KEY` | Generate one secure Laravel key once; keep it stable across deployments so existing encrypted sessions/data remain readable |
| `DB_CONNECTION` | `mysql`; use the injected host/port/name/user/password after the config adjustment above |
| `CACHE_DRIVER`, `SESSION_DRIVER` | `database`, after migrations create their tables; keep shared state out of ephemeral instance files |
| `SESSION_ENCRYPT`, `SESSION_SECURE_COOKIE`, `FORCE_HTTPS` | `true` on the HTTPS deployment |
| `QUEUE_CONNECTION` | `database` only when a working queue consumer is configured; `sync` is a limited testing fallback and changes request latency/failure behavior |
| `MAIL_*` | Working SMTP credentials if registration, verification, password reset, and security emails will be tested |
| `SENTRY_LARAVEL_DSN` | Optional monitoring secret; configure only if your team uses Sentry |
| `MYSQLDUMP_PATH`, `MYSQL_PATH` | Remove Windows/XAMPP paths; prove backup tooling exists in the target runtime before enabling the app's backup job |

Wasmer documents both [dashboard secrets](https://docs.wasmer.io/edge/learn/secrets/) and [managed database variables](https://docs.wasmer.io/edge/learn/databases/). Do not run `php artisan key:generate` on every deploy. Run `php artisan migrate --force` **against the new testing database only**, after confirming the connection points to that database; confirm all required cache, session, and queue tables exist. Wasmer app SSH can run maintenance commands, but its documentation currently marks SSH as **Pro/Enterprise**, so do not make an SSH-only migration step the sole plan for a free Hobby deployment. Use a validated deployment job or another controlled migration method. [App SSH limits](https://docs.wasmer.io/edge/learn/ssh/app_ssh/) and [jobs](https://docs.wasmer.io/edge/configuration/jobs/).

## 4. Preserve files and run background work

- MISEREQ stores private attachments under `storage/app/secure`, other private files under `storage/app/private`, public files under `storage/app/public`, and backup archives under `storage/app/backups`. Wasmer's ordinary app filesystem is ephemeral. Mount persistent volumes at these exact paths or migrate the application to a tested object-storage disk before allowing uploads. Keep private files outside `public/`; their authorized download routes must still enforce ownership. Verify read-after-redeploy and unauthorized-download denial. Wasmer [volume guide](https://docs.wasmer.io/edge/guides/volumes/).
- Its Windows Task Scheduler and PowerShell worker scripts will not run on Wasmer. The Laravel schedule still includes housekeeping, but backup creation is manual through the admin System Operations page. Establish a tested procedure for an administrator to create and verify a backup regularly; any separate scheduler must not silently re-enable automatic backup creation. Wasmer [jobs documentation](https://docs.wasmer.io/edge/configuration/jobs/) describes scheduled commands for the remaining housekeeping work.
- Database queues need a real consumer for notification/PDF jobs. Confirm a supported worker execution model and observe a job leave the queue; a web-only deploy does not start the Windows queue supervisor. A temporary `QUEUE_CONNECTION=sync` setting can simplify a small user-testing trial, but test all workflows again under that setting and do not present it as equivalent to the normal queue architecture.
- The built-in `system:backup` command needs `ZipArchive`, `mysqldump`, writable persistent storage, and database access. Confirm all four on Wasmer; set up an off-platform backup with a tested restore if any is missing. `/health` expects a valid archive within 36 hours, so a fresh HTTP deploy may correctly return 503 until backup monitoring is established. Wasmer's plan-level database backup offering is not a substitute for this application's validated archive without explicitly revising and testing the health policy.

## 5. Verify the deployed testing app

1. Inspect Wasmer build/deployment logs. Confirm Composer finished, assets load, PHP has `pdo_mysql` and `zip`, and the app serves from `public/`. Do not expose `.env`, `storage/`, or `vendor/` through the web root.
2. Confirm the selected database host/name, run migrations once, then test registration, email verification, login, 2FA, password recovery, requester submission with an attachment, admin review/status update, messaging, notifications, PDF generation, and logout using **test accounts**.
3. Upload a test file, redeploy, and confirm it still downloads only for its authorized owner. Trigger a queued email/PDF and confirm completion. Check scheduler and backup-job logs, inspect a valid archive, and verify `GET /health` returns 200.
4. Re-run the full regression suite and a modest load smoke test against the deployed setup; review errors and slow responses. Do not invite wider testing while `/health` fails or core email, upload, and background flows are unverified.

The free [Wasmer Hobby plan](https://wasmer.io/pricing) currently lists limited included database and volume storage and does not list app SSH or plan-level backups. Review the current plan limits before choosing it for user testing, especially attachment volume and database size; pricing can change. A subscription may be needed for migration access, support, capacity, or backups, but the exact need depends on the tested deployment design.

For the existing Windows/XAMPP deployment and its operational controls, see [operations.md](operations.md). This guide does not change application code or deploy the app.
