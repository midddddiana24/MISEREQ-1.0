# MISEREQ — Client Setup and Startup Manual

Updated: December 11, 2026

This guide explains how to open the MIS Service Request System on a Windows computer using XAMPP, PHP, Composer, and Laravel. Give the client the complete application folder, this guide, and the supplied SQL file. Passwords and the completed `.env` file must be transferred privately.

Use a release prepared by the technician. Leave developer test artifacts, test accounts, debug logs, and unrelated backups out of the client handoff.

**Already installed?** Go straight to [Section 3: daily startup](#3-how-to-start-the-system-each-day).

## 1. What you need

- Windows and XAMPP with MySQL/MariaDB.
- PHP 8.2 for this tested setup and Composer installed.
- A browser such as Chrome, Edge, or Firefox.
- The complete `mis-service-request` project folder.
- `MISEREQ-EMPTY-SCHEMA.sql` for a new installation, or an authorized backup for an existing installation.
- Working email/SMTP settings supplied by the installation technician.

The application is Laravel 12 and requires PHP 8.2 or later within the supported PHP 8 range. This release was checked with PHP 8.2.12. Its pages use bundled assets; normal startup does not require `npm install` or `npm run dev`.

## 2. First-time setup — do this once

Have the installation technician complete these steps. If the system already works on this computer, skip to **Section 3**.

### Step 1: Copy the project

Copy the complete folder to:

```text
C:\xampp\htdocs\mis-service-request
```

This is an example client path. Use the actual folder if XAMPP is installed elsewhere. The developer's current folder is `C:\xampp_rescue\htdocs\mis-service-request`.

### Step 2: Start the database

1. Open **XAMPP Control Panel**.
2. Click **Start** beside **MySQL**.
3. It should show as running.
4. Start **Apache** as well if you will use phpMyAdmin to import the database. Apache is not required to serve the application when using `php artisan serve` below.

### Step 3: Open PowerShell in the project

Open PowerShell and run:

```powershell
cd C:\xampp\htdocs\mis-service-request
php -v
composer --version
```

The version commands should display installed versions. If `php` is not recognized, add `C:\xampp\php` to Windows PATH, reopen PowerShell, and try again. If Composer is not recognized, install/configure Composer with that PHP installation and reopen PowerShell.

### Step 4: Install the application dependencies

```powershell
composer install --no-dev --prefer-dist --optimize-autoloader
```

Wait for completion. Use `composer install`, which follows the supplied lock file. Do not run `composer update` as an installation shortcut. Stop and send any installation error to the technician.

The PHP extensions needed for this setup include `curl`, `dom`, `fileinfo`, `gd`, `mbstring`, `openssl`, `pdo_mysql`, `xml`, and `zip`. The technician can check them using `php -m`.

### Step 5: Prepare `.env`

If the project does **not** have a `.env` file, run:

```powershell
Copy-Item .env.example .env
```

If `.env` already exists, keep it. Open it in a text editor and have the technician set the following for local use on this computer:

```dotenv
APP_ENV=local
APP_DEBUG=false
APP_URL=http://127.0.0.1:8000
FORCE_HTTPS=false
SESSION_SECURE_COOKIE=false
SENTRY_LARAVEL_DSN=

DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_READ_HOST=127.0.0.1
DB_WRITE_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=mis_service_request
DB_USERNAME=YOUR_DATABASE_USERNAME
DB_PASSWORD=YOUR_DATABASE_PASSWORD

CACHE_DRIVER=database
SESSION_DRIVER=database
QUEUE_CONNECTION=database
DB_QUEUE_RETRY_AFTER=180

MYSQLDUMP_PATH=C:/xampp/mysql/bin/mysqldump.exe
MYSQL_PATH=C:/xampp/mysql/bin/mysql.exe
```

Replace the database username/password placeholders with the actual database account. Confirm the MySQL port in XAMPP; update `DB_PORT` if it differs. Replace the binary paths if XAMPP is installed elsewhere. Keep the other supplied settings unless your technician changes them.

Configure `MAIL_MAILER=smtp`, `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_ENCRYPTION`, and `MAIL_FROM_ADDRESS` using your email provider's settings. Email verification and password reset require working email delivery. Do not use `array` or `log` mailers for client email delivery.

### Step 6: Create and import the database

For a **brand-new installation only**:

1. Open [phpMyAdmin](http://localhost/phpmyadmin) while Apache and MySQL are running.
2. Create a new database named `mis_service_request`, using `utf8mb4_unicode_ci` collation.
3. Select that database.
4. Click **Import**.
5. Choose the supplied `MISEREQ-EMPTY-SCHEMA.sql` file.
6. Click **Import/Go** and wait for success.

The empty schema creates the tables and migration history. It contains no user accounts or campus records. Import it once into a new empty database. If the database already contains records, ask the technician to use the authorized backup/migration procedure instead.

Detailed database instructions are in [DATABASE-SQL-COMMANDS.md](DATABASE-SQL-COMMANDS.md).

### Step 7: Finish Laravel setup

For a new installation with no application key, run this **once**:

```powershell
php artisan key:generate
```

For an existing installation or transferred data, preserve its original `APP_KEY`; do not generate a replacement key.

Then run:

```powershell
php artisan config:clear
php artisan storage:link
php artisan migrate:status
```

If the storage link already exists, leave the existing link in place. After importing the supplied schema, all packaged migrations should show **Ran**. Stop and ask the technician if any are pending; do not reset the database. Ensure the application can write to `storage` and `bootstrap/cache`.

### Step 8: Create the first administrator

1. Start the system using Section 3.
2. Open **Create Account**.
3. Register with the administrator's own name, email, username, password, and campus office.
4. Verify the email address using the received link.
5. Ask the authorized technician to open a separate PowerShell window in the project and run:

```powershell
php artisan tinker
```

Inside Tinker, replace `CLIENT_ADMIN_USERNAME` with that person's registered username:

```php
$user = App\Models\User::where('username', 'CLIENT_ADMIN_USERNAME')->firstOrFail();
$user->forceFill(['role' => 'admin', 'is_admin' => true, 'is_active' => true])->save();
exit
```

Log out and sign in again, then complete any device-verification or security prompts. Do not run the demonstration seeders to create client accounts.

## 3. How to start the system each day

### Step 1: Start MySQL

Open XAMPP Control Panel and click **Start** beside **MySQL**.

### Step 2: Start Laravel — PowerShell window 1

```powershell
cd C:\xampp\htdocs\mis-service-request
php artisan serve --host=127.0.0.1 --port=8000
```

Wait for the message showing `http://127.0.0.1:8000`. Leave this window open.

### Step 3: Start background jobs — PowerShell window 2

Open another PowerShell window:

```powershell
cd C:\xampp\htdocs\mis-service-request
php artisan queue:work database --tries=3 --timeout=120
```

Leave this window open. It processes queued tasks such as email and PDF generation. Keep `DB_QUEUE_RETRY_AFTER=180` in `.env`: PDF jobs can run for up to 120 seconds, so the retry interval must be longer to avoid processing a job twice.

### Step 4: Start scheduled housekeeping — PowerShell window 3

Open another PowerShell window:

```powershell
cd C:\xampp\htdocs\mis-service-request
php artisan schedule:work
```

Leave this window open. If the technician has already installed a Windows scheduled task/service for the scheduler or queue, use that managed setup instead of starting duplicate workers.

### Step 5: Open the system

1. Open your browser.
2. Enter [http://127.0.0.1:8000](http://127.0.0.1:8000).
3. Click **Sign in**.
4. Enter your personal account credentials.
5. Complete security prompts if shown.

Use the same address consistently. `127.0.0.1` opens the system on this computer only. Campus-network or public access requires the technician to configure a proper web server, HTTPS, and the correct URL. Laravel's development server is for local use, not a permanent campus deployment.

For an Apache deployment, the technician must point the site's document root to `mis-service-request/public` and enable Laravel URL rewriting. Keep the project root, `.env`, private uploads, and backups outside public access.

## 4. How to stop the system

1. Finish or save your work and log out.
2. In the scheduler window, press **Ctrl+C**.
3. In the queue-worker window, press **Ctrl+C** and allow the current job to finish.
4. In the Laravel server window, press **Ctrl+C**.
5. Stop MySQL in XAMPP only when no other application needs it. Stop Apache if you started it and it is no longer needed.

## 5. Requester quick steps

When registering, resetting, or changing your password, use at least **8 characters** with an uppercase letter, a lowercase letter, a number, and a special character. Do not repeat the same character three times consecutively. Longer passwords are allowed.

During registration, the password field turns red while a requirement is missing and green when all requirements are met. The checklist explains what to add. Confirm password turns green when it matches a valid password. Empty fields stay neutral.

1. Create an account and select your office from the 34 campus choices.
2. Verify your email and sign in.
3. Open **Service Requests**, **ICT Incidents**, or **Preventive Maintenance**, then choose the relevant form.
4. Enter the details and attach allowed files if needed.
5. Submit once and check the corresponding history/list page.
6. Open the record to see updates, respond to clarifications, and confirm completion when prompted.
7. Use **Messages** and **Notifications** for updates. Log out after use.

## 6. Administrator quick steps

1. Sign in with your personal administrator account.
2. Review incoming requests/reports and open their details.
3. Assign staff and update the workflow using the available actions.
4. Reply to requester messages and review notifications.
5. Use the relevant PDF/report actions when needed.
6. Manage accounts through **User Management**.
7. Use **Settings / System Operations** for health checks and manual backups.

## 7. Back up your records

1. Sign in as administrator.
2. Open **Settings / System Operations**.
3. Select **Create Backup** and enter your current password when requested.
4. Wait for success and confirm the archive appears with a recent timestamp and non-zero size.
5. Copy the backup to protected storage outside this computer.

Backups are manual; the scheduler does not create them automatically. Create a verified backup regularly and before updates. Archives normally stay in the server's `storage/app/backups` folder unless configured elsewhere. They are not automatically downloaded and are not encrypted by the application.

Ask the technician to test recovery in a separate installation. Never restore a backup over current records just to test it. Keep the original application key and uploaded files with the recovery materials.

## 8. Common problems

| Problem | What to do |
| --- | --- |
| Browser says the site cannot be reached | Check that MySQL and the Laravel server are running. Use the exact URL printed by `artisan serve`. |
| `Could not open input file: artisan` | Run `cd` into the project folder containing the `artisan` file. |
| `php` or `composer` is not recognized | Check installation/PATH, reopen PowerShell, and try again. |
| `vendor/autoload.php` is missing | Run the dependency-install command in Section 2, Step 4. |
| Database connection error | Check MySQL, database name, username, password, and port in `.env`; then run `php artisan config:clear`. |
| Browser redirects to HTTPS on local startup | Check the local `APP_URL`, `FORCE_HTTPS=false`, and `SESSION_SECURE_COOKIE=false`; run `php artisan config:clear`. |
| Port 8000 is already in use | Ask the technician to stop the old server or choose a free port and update `APP_URL` accordingly. |
| Email does not arrive | Check Spam, SMTP settings, and the queue window. Ask the technician to inspect `php artisan queue:failed`. |
| Login page says the session expired | Reload the login page and sign in again using the same hostname. |
| `/health` reports degraded/503 | Ask the technician to check database/cache/storage and backup freshness. A missing or old backup can cause this status. |
| Blank page or HTTP 500 | Record the time and action. Ask the technician to inspect `storage/logs/laravel.log`; keep debug output private. |

After editing `.env`, run `php artisan config:clear`, then restart the Laravel server and queue worker. After application updates, restart workers so they load the new code.

## 9. Before campus-wide use

The installation technician must verify real email delivery, HTTPS/web-server configuration, backups and separate recovery, and startup after a reboot on the client's computer. Automated tests on the developer's machine do not replace client acceptance.

The [December 11 dependency security report](docs/DEPENDENCY-SECURITY-2026-12-11.md) records the dependency upgrade and audit results. Keep the supplied `composer.lock` with this release. The [full-system testing report](docs/FULL-SYSTEM-TEST-2026-12-08.md) also records outstanding PDF and client acceptance checks.

Framework command references: [Laravel installation](https://laravel.com/docs/12.x/installation), [queue workers](https://laravel.com/docs/12.x/queues), and [scheduling](https://laravel.com/docs/12.x/scheduling).
