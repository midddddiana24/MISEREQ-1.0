# MIS Service Request Operations

## Current backup policy (2026-10-18)

Backups are **manual only**. An administrator opens **Settings → System Operations**, enters their current password, and selects **Create Backup**. A successful action creates a verified `mis-backup-*.zip` in the configured `BACKUP_DIRECTORY` (default: `storage/app/backups`); the newest archives appear on the same page. The Laravel scheduler no longer starts daily or catch-up backups. The separate daily verification task may still alert when an operator has not created a recent backup; it does not create one. `/health` still returns 503 when no valid archive is less than 36 hours old, so the operator must create and check backups regularly. Historical incident notes below describe the former automatic schedule and should not be used as current setup instructions.

## Production baseline

Use `APP_ENV=production` and `APP_DEBUG=false`. Serve the application through HTTPS and point the web server only at `public/`.

The repository defaults to database-backed cache, queues, and sessions so multiple application workers can share state. Run migrations before starting workers:

```powershell
php artisan migrate --force
php artisan optimize
php artisan queue:work database --tries=3 --timeout=120
php artisan schedule:work
```

On Windows production, configure the queue worker and `php artisan schedule:run` through Task Scheduler or a service wrapper. Only one scheduler should run per environment. Follow `docs/WINDOWS-SCHEDULER-SETUP.md` when moving the scheduler to the client computer.

### Deployment configuration checklist

After any `.env` or configuration change:

1. Run `php artisan config:clear` and `php artisan config:cache` with the same
   PHP installation used by Apache. On this host, use
   `C:\xampp_new\php\php.exe` rather than whichever `php.exe` happens to be
   first on the interactive shell's `PATH`.
2. Confirm `bootstrap/cache/config.php` exists and contains a non-empty
   `app.key` value without printing the key itself.
3. Fully stop and restart Apache so every worker loads the new cache. Do not
   rely on a graceful reload, because old workers may keep stale process state.
4. Restart queue workers after the web restart.
5. Run a quick authenticated load smoke test against `/dashboard` and
   `/requests`; require zero 5xx responses and zero connection failures.

**After any `.env` or config change, run `config:cache` and fully restart Apache (not reload), then verify with a quick load smoke test.**

Do not load PCOV or another code-coverage extension into the production Apache
SAPI. Keep coverage tooling in a separate CLI-only `php.ini`. A PCOV-enabled
Apache child on this Windows host exited with access-violation status
`3221225477` during a 15-user load test, which appeared to clients as dropped
connections even though Laravel returned no 5xx response.

### Login-lock policy

In Admin → Settings, MIS can choose whether client accounts lock after 5 or 10
incorrect passwords in a 30-minute window, and whether the temporary lock lasts
15, 30, or 60 minutes. The defaults are 5 attempts and 30 minutes. These
controls cannot disable login protection or change the administrator rule,
which remains 5 attempts and a 30-minute lock. Expired windows and expired
locks start a fresh count on the next failed sign-in. Policy changes are
recorded in the administrator activity log. MIS can unlock an individual
account from Admin → Users with a required reason; that action also clears
the failed-attempt count. Run the users-table migration before relying on
the new policy.

## Backup scheduler and freshness alert

### What was actually broken

On 2026-09-13, the third audit in a row identified the same operational failure: the local Windows host had no active `Task Scheduler` entry invoking `php artisan schedule:run`, and the last archive in the repository was from 2026-07-30. The final root-cause chain is now explicit: the original `schtasks` string-quoting command swallowed `/RU SYSTEM` and `/RL HIGHEST` into the PowerShell `-File` argument; an attempted `Register-ScheduledTask` repair used `TimeSpan.MaxValue`; MySQL was stopped during part of verification and masked whether a trigger could complete; `MultipleInstancesPolicy=IgnoreNew` can drop overlapping triggers; and, decisively, battery operation combined with `DisallowStartIfOnBatteries=true` and `StopIfGoingOnBatteries=true` silently blocked automatic launches. The app-side scheduler definition, backup command, and freshness check were present; the failure was machine task configuration plus an unavailable database dependency.

The project includes `scripts/run-scheduler.ps1` and the documented setup in `docs/WINDOWS-SCHEDULER-SETUP.md`, but the actual machine had no enabled project-specific scheduled task until the manual administrator step. That meant the daily `system:backup` job never ran from the Windows scheduler, even though the app code, backup command, and freshness alert were in place. If this machine is rebuilt or the task is disabled, repeat the full Task Scheduler verification rather than assuming the Laravel schedule is active.

### What was fixed

The scheduler task must be created and enabled as:

- Task name: `WVSU MIS Laravel Scheduler`
- Trigger: every minute
- Program: `powershell.exe`
- Working directory: `C:\xampp_new\htdocs\mis-service-request\mis-service-request`
- Command: `php artisan schedule:run --no-interaction` via the actual PHP binary at `C:\xampp_new\php\php.exe`

Create it from an elevated PowerShell prompt with structured task objects. Use
a finite long repetition duration rather than `TimeSpan.MaxValue`, and allow
the task to run while the machine is on battery:

```powershell
Unregister-ScheduledTask -TaskName "WVSU MIS Laravel Scheduler" -Confirm:$false -ErrorAction SilentlyContinue
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "C:\xampp_new\htdocs\mis-service-request\mis-service-request\scripts\run-scheduler.ps1"'
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1) -RepetitionDuration (New-TimeSpan -Days 3650)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName "WVSU MIS Laravel Scheduler" -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force
Get-ScheduledTask -TaskName "WVSU MIS Laravel Scheduler" | Get-ScheduledTaskInfo
```

Use `Register-ScheduledTask` instead of a `schtasks /TR` command. The previous
string-based command was vulnerable to Windows quoting: `/RU SYSTEM` and
`/RL HIGHEST` were swallowed into the PowerShell `-File` argument, leaving an
enabled but non-functional task. Structured action, trigger, and principal
objects keep those settings separate. Keep an unattended backup host plugged
in; battery-only operation is the wrong reliability model for a server task
even when battery execution is explicitly allowed.

An enabled task alone is not sufficient evidence. After any installation or
machine rebuild, inspect the full task XML or verbose task output and confirm
that the PowerShell `-File` value ends exactly at
`...\scripts\run-scheduler.ps1`, with no task-registration options accidentally
captured inside the script path. Then confirm that
`Last Run Time` advances on its own across at least two minute boundaries,
`Last Result` is `0`, and `storage/logs/scheduler.log` contains new entries.

### Natural observation checkpoint

The fresh 2026-09-21 investigation found a different failure from the earlier
battery-setting defect. Windows power events show that the laptop was asleep at
02:00 on September 19, 20, and 21. Task Scheduler recorded event 153 stating
that `WVSU MIS Laravel Scheduler` missed its schedule; neither `scheduler.log`
nor `laravel.log` contains a backup invocation or backup failure at those
times. The Laravel command remains registered for `02:00`, has
`withoutOverlapping()` and `onOneServer()`, and has no environment restriction.

The application now also schedules `system:backup --if-due --quiet` every 15
minutes outside the 01:45-02:14 normal-run window. It compares the newest
archive with the latest 02:00 cutoff, so the first successful scheduler run
after wake creates one catch-up archive and later runs skip it. Keep
`-StartWhenAvailable` enabled on the Windows task as an additional recovery
measure. A laptop that routinely sleeps overnight should use this catch-up
path or move the primary backup to a time when the machine is reliably awake.

The repair was installed on 2026-09-21 with the task in `Ready` state,
`StartWhenAvailable=true`, battery execution allowed, and the correct runner
path. A natural 18:15 execution returned exit code 0 and evaluated the catch-up
command. The manual verified archive
`mis-backup-20260921-181148.zip` restored `/health` to HTTP 200, and the catch-up
command then correctly skipped a duplicate.

A permanent Windows task named `MISEREQ Daily Backup Verification` runs daily
at 08:00 with `StartWhenAvailable=true`. It runs
`scripts/verify-automatic-backup.ps1`, displays a Windows notification, and
writes `storage/logs/backup-automatic-verification-YYYYMMDD.log`. The Laravel
command behind it validates the ZIP contents, requires the newest valid archive
to be no older than 24 hours and newer than the latest 02:00 cutoff, and calls
the real `/health` endpoint. Failures are logged at warning level and emit a
warning-level Sentry event when Sentry is configured. The report classifies the
archive as `scheduled_02_00_window` or `catch_up_or_manual`.

For a manual check on September 22:

```powershell
Get-Content storage\logs\scheduler.log | Select-String '2026-09-22'
Get-WinEvent -LogName 'Microsoft-Windows-TaskScheduler/Operational' -MaxEvents 5000 |
  Where-Object { $_.Message -match '\\WVSU MIS Laravel Scheduler' }
Get-ChildItem storage\app\backups\mis-backup-*.zip |
  Sort-Object LastWriteTime | Select-Object -Last 5 Name,LastWriteTime,Length
```

Heartbeat entries alone do not prove that the backup command ran. Mark this
incident closed only after the September 22 report has `status=pass`,
`covers_latest_window=true`, and a `coverage_source` of either
`scheduled_02_00_window` or `catch_up_or_manual`. If the laptop sleeps through
02:00 again, the latter proves the catch-up path recovered it; if neither path
runs, the daily task must display a warning and emit the Sentry event.

The project script at `scripts/run-scheduler.ps1` was corrected to use the actual installed XAMPP PHP path `C:\xampp_new\php\php.exe`, so future manual or task-based execution uses the same runtime.

### Backup freshness alert

`GET /health` now includes a `backup_freshness` check and fails with HTTP 503 when the newest valid `mis-backup-*.zip` archive is older than 36 hours. ZIP validity requires both `manifest.json` and a non-empty database dump, so a recent corrupt archive cannot make the endpoint healthy. This is a loud, non-silent alarm that catches the exact stale-backup pattern noted in the July archive issue. The system also logs a warning in Laravel if the newest archive is stale so it is visible in application logs and can be hooked into Sentry or external monitoring.

Because the scheduler depends on the database-backed cache and the backup
command depends on MySQL, configure XAMPP Control Panel to start MySQL
automatically at Windows boot, or configure the MySQL service with an
automatic startup type. After a reboot, verify that port 3306 is listening and
that `php artisan tinker --execute="\Illuminate\Support\Facades\DB::connection()->getPdo();"`
succeeds. Otherwise the Windows scheduler may fire while backups still fail,
which the freshness check will report only after the existing archive becomes
older than 36 hours.

This check was intentionally verified against a simulated stale archive to confirm it would have caught the exact July-archive scenario.

## Backup & Restore

The scheduled `system:backup` command runs daily at `02:00` from
`app/Console/Kernel.php`. It creates verified ZIP archives under
`storage/app/backups`. Each archive contains `database.sql` and `manifest.json`;
normal backups also include `files/secure` and `files/private`. The tested
archive `mis-backup-20260730-090501.zip` was a `database_only` archive, created
at `2026-07-30T09:05:02+08:00`.

Create and verify a backup:

```powershell
php artisan system:backup
php artisan system:restore mis-backup-YYYYMMDD-HHMMSS.zip
```

For a checksum-verified copy on a protected network share:

```powershell
php artisan system:backup --secondary="\\backup-server\wvsu-mis"
```

The second command validates only. Restoring live data is destructive and requires:

```powershell
php artisan down
php artisan system:restore mis-backup-YYYYMMDD-HHMMSS.zip --confirm
php artisan migrate --force
php artisan optimize
php artisan up
```

Backups are stored under `storage/app/backups`, exclude `.env`, and contain the database plus private and secure uploads. Copy completed archives to encrypted off-site storage. Test a restore on a separate machine at least quarterly.

Recommended targets:

- RPO: 24 hours with the default daily backup; reduce to one hour if campus usage requires it.
- RTO: four hours for a tested single-server recovery.
- Local retention: 30 days.
- Off-site retention: twelve monthly archives plus the latest seven daily archives.

### Verified restore procedure

On 2026-09-12, the latest available archive was restored into a throwaway
database named `mis_service_request_restore_test`. The real application
database was not used as the restore target. Because `system:restore` uses the
configured application database by design, the test extracted `database.sql`
from the ZIP and invoked the XAMPP MySQL client directly:

```powershell
$archive = 'storage\app\backups\mis-backup-20260730-090501.zip'
$temp = Join-Path $env:TEMP 'mis-restore-test'
Expand-Archive $archive $temp -Force

$env:MYSQL_PWD = '<DB_PASSWORD_FROM_LOCAL_ENV>'
& 'C:\xampp_new\mysql\bin\mysql.exe' `
	--host=127.0.0.1 --port=3306 --user=root `
	-e 'DROP DATABASE IF EXISTS mis_service_request_restore_test; CREATE DATABASE mis_service_request_restore_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;'

Get-Content -Raw "$temp\database.sql" |
	& 'C:\xampp_new\mysql\bin\mysql.exe' `
	--host=127.0.0.1 --port=3306 --user=root mis_service_request_restore_test

Remove-Item Env:MYSQL_PWD
```

The import completed successfully and created 29 tables. The key-table count
comparison was:

```text
								 users  service_requests  service_request_attachments
real                 6                 5                            0
restore_test         4                 4                            0
```

The latest service request present before the backup timestamp matched in both
databases:

```text
id=12
control_number=SR-YAU3-20260723101314
created_at=2026-07-23 10:13:14
requester_name=Client User
```

The throwaway database was dropped after verification and confirmed absent.

### Backup concerns

- The latest local archive available during this test was from 2026-07-30,
  despite the daily 02:00 schedule. This indicates the scheduler or backup
  execution needs operational investigation; the configured 30-day retention
  would not explain a missing newer archive by itself.
- `BACKUP_SECONDARY_PATH` is empty in the local environment, so there is no
  verified secondary copy configured here. Local archives share the app/server
  storage and do not protect against disk failure or host loss.
- The ZIP archive is not encrypted by `ZipArchive`; database and private-file
  contents are protected only by filesystem permissions. Copy archives to
  encrypted off-site storage and restrict access to the backup directory.
- The configured retention is 30 days locally. Off-site retention targets are
  documented above but require an actual secondary storage destination and
  scheduled operational process.

Temporary security data is pruned weekly using configured retention periods. Preview the effect without deleting records:

```powershell
php artisan system:privacy-prune --dry-run
```

Administrative activity logs are append-only at the application layer and are not included in automatic privacy pruning.

## Health and monitoring

`GET /health` verifies database, cache, and private storage. Configure the reverse proxy or monitoring service to alert when it returns HTTP 503. Do not expose logs or environment variables through health responses.

Review these regularly:

```powershell
php artisan queue:failed
Get-Content storage\logs\laravel.log -Tail 200
php tests\load\smoke.php http://127.0.0.1:8000 100 10
php tests\responsive\source-audit.php
```

## Exception Argument Privacy

PHP must run with `zend.exception_ignore_args=On` so exception stack frames do
not retain function argument values such as passwords, tokens, or recovery
codes. This is a `php.ini` setting, not an application setting tracked by Git.

Set it manually in every environment, including each developer workstation,
staging, and production. For the XAMPP installation used by this project, the
active file is `C:\xampp_new\php\php.ini`:

```ini
zend.exception_ignore_args=On
```

After changing it, restart Apache/PHP and verify the active runtime:

```powershell
C:\xampp_new\php\php.exe --ini
C:\xampp_new\php\php.exe -i | Select-String zend.exception_ignore_args
```

The GitHub Actions CI workflow fails if the active PHP runtime does not report
this setting as `1` (`On`), preventing a silent privacy regression. Repeat the
same check in staging and production startup/health procedures because their
`php.ini` files are managed outside this repository.

## Known Product Gaps

- Administrators cannot delete an individual service-request attachment for moderation; the only available admin action is whole-request archival. If this capability is added, implement it as a distinct admin action with an audit record containing the administrator's identity, reason, and timestamp rather than reusing the owner-only deletion path.
- Administrators cannot accept a proposed visit time on a requester's behalf. The requester must personally confirm it. This is believed to be intentional so an administrator cannot commit a requester to a time they cannot attend, but it should be reviewed as a product decision if that assumption changes.

## Known Security Debt

- Operational risk: this laptop's overnight sleep behavior is a standing constraint that is mitigated, not eliminated; keep the low-cost catch-up and daily verification logic even on a future always-on server where it should rarely be needed.

The installed Laravel 10 line is affected by `PKSA-mdq4-51ck-6kdq`, a CRLF
injection issue in Laravel's default email validation rule. The issue is fixed
in Laravel 11 and later; no Laravel 10.x patch is available. A full Laravel
framework upgrade is a separate, planned project and is not part of the current
remediation work.

The application currently uses the default `email` validation rule in:

- `RegisterRequest` for new account email addresses.
- `ProfileUpdateRequest` for profile email changes.
- `PasswordResetLinkController` for password-reset requests.
- `AdminSettingsController` for the configured support email.

The compensating-control review found that outgoing email subjects are either
server-generated or stored notification subjects, and user input is not passed
directly into email headers. Recipient and support email values are validated
before use in `to()` or `replyTo()`. Continue treating this as security debt
until the separately planned Laravel 11+ upgrade is completed.

## Sentry

The project uses `sentry/sentry-laravel` 4.27.0. Create a Sentry project at
https://sentry.io, copy its DSN, and set these values in the deployment `.env`
file only:

```dotenv
SENTRY_LARAVEL_DSN=https://examplePublicKey@o0.ingest.sentry.io/0
SENTRY_ENVIRONMENT=production
SENTRY_RELEASE=2026.09.12
SENTRY_SAMPLE_RATE=1.0
SENTRY_TRACES_SAMPLE_RATE=0.0
SENTRY_STATUS_CHECK_ENABLED=false
```

Never commit the real DSN. Sentry is disabled unless `APP_ENV` is `production`
or `staging` and `APP_DEBUG=false`. `send_default_pii` is disabled, and the
`before_send` callback removes request bodies, headers, cookies, authenticated
user data, and extra metadata before an event can be sent. It keeps the request
URL path, method, and non-sensitive query values. Breadcrumbs are retained for
debugging, but metadata keys matching password, token, secret, recovery code,
authorization, cookie, or session are removed recursively.

After deployment, verify configuration without sending an event:

```powershell
php artisan sentry:status
```

The command requires `SENTRY_STATUS_CHECK_ENABLED=true` and runs only in local
or testing environments. It sends one controlled status event, then reports
whether a DSN is configured, environment/release values, and that default PII
is disabled. Use the built-in `php artisan sentry:test` command for a basic SDK
connectivity check; review the resulting event in Sentry before disabling the
temporary verification flag.

Before production launch, complete `docs/DEVICE-ACCEPTANCE-CHECKLIST.md` on
physical mobile, tablet, and campus laptop devices using the final HTTPS URL.

## Redis upgrade

Install a Redis server and the PHP `redis` extension before enabling Redis. Then set:

```dotenv
CACHE_DRIVER=redis
QUEUE_CONNECTION=redis
SESSION_DRIVER=redis
REDIS_CLIENT=phpredis
```

Clear configuration and restart all PHP and queue workers afterward.

## High availability

The application supports separate `DB_READ_HOST` and `DB_WRITE_HOST` values with sticky reads. For multi-server deployment:

1. Terminate HTTPS at a reverse proxy or load balancer.
2. Deploy identical application releases and `APP_KEY` values to at least two nodes.
3. Use Redis or database-backed shared sessions, cache, and queues.
4. Move secure uploads to shared S3-compatible storage.
5. Use a managed MySQL primary and read replica with automated snapshots.
6. Run one scheduler and multiple supervised queue workers.
7. Keep backups in a different location and test failover and restore quarterly.

Configuration alone does not create high availability; the redundant servers, database replica, shared storage, monitoring, and operational testing must exist outside this repository.
