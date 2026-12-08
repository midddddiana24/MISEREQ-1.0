# MISEREQ empty MySQL schema for Wasmer

Use [WASMER-EMPTY-SCHEMA.sql](WASMER-EMPTY-SCHEMA.sql) to create the MISEREQ tables in a **new, empty Wasmer MySQL database**. This is a schema snapshot from the local `mis_service_request` database on 2026-10-12. It includes 29 table definitions and 67 `migrations` registry rows, but **no users, requests, attachments, settings, or other application records**. The migration rows are bookkeeping so Laravel does not try to recreate these tables later.

Do not run this SQL against an existing database: it contains `CREATE TABLE` statements and does not merge or update an existing installation. Do not copy the local `.env` file or database credentials to Wasmer.

## Import in Wasmer

1. Add a **MySQL** database to the Wasmer app, then open its **Database Explorer** (Adminer). Wasmer documents database creation and the Explorer in its [database guide](https://docs.wasmer.io/edge/learn/databases/).
2. In Adminer, select the newly created database. Confirm its name before importing. The SQL file deliberately has no `CREATE DATABASE` or `USE` statement: it operates on the database you selected.
3. Open Adminer's **Import** page and upload `docs/WASMER-EMPTY-SCHEMA.sql`. If using its SQL command page instead, paste the entire file there and execute it once. Stop if any statement fails; do not repeatedly import into a partly populated database.
4. In Wasmer app environment variables, set `DB_CONNECTION=mysql` and `DB_DATABASE` to the exact database name supplied as `DB_NAME` by Wasmer. This checkout's [Laravel database config](../config/database.php) reads `DB_DATABASE`, while Wasmer supplies `DB_NAME`. Keep Wasmer's injected `DB_HOST`, `DB_PORT`, `DB_USERNAME`, and `DB_PASSWORD`; do not replace the port with a local XAMPP default. Do not set `DB_READ_HOST` or `DB_WRITE_HOST` unless they really point to this same database.
5. Redeploy after changing environment variables. Confirm the app connects to the intended database before running any Artisan command.

## Verify in Adminer

Run these read-only SQL commands in the selected Wasmer database:

```sql
SELECT DATABASE() AS selected_database;

SELECT COUNT(*) AS table_count
FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE';

SELECT COUNT(*) AS migration_count FROM migrations;
SELECT COUNT(*) AS user_count FROM users;
SELECT COUNT(*) AS request_count FROM service_requests;
```

For this snapshot, expect `table_count = 29`, `migration_count = 67`, `user_count = 0`, and `request_count = 0`. If the selected database is wrong or any count differs, investigate before starting the app. The SQL was exported from MariaDB 10.4 and tested against a fresh local MariaDB database; **the import into Wasmer's MySQL has not been performed here**, so the Wasmer import result is the final compatibility check.

The empty `users` table means there is no admin account to log into. Create a test admin through a reviewed, secure provisioning procedure after deployment. **Do not run `php artisan db:seed` as a shortcut**: this repository's seeders include sample accounts and hard-coded passwords. For later code changes, run `php artisan migrate --force` only after verifying it targets this database and reviewing pending migrations. Do not run migrations immediately just to recreate this snapshot.

See [WASMER-GITHUB-DEPLOYMENT.md](WASMER-GITHUB-DEPLOYMENT.md) for the rest of the deployment requirements, including persistent files, workers, email, and backups.
