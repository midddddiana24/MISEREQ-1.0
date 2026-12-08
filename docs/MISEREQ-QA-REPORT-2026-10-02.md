# MISEREQ QA report — 2026-10-02

## Verdict and score

**Release decision: blocked.** The application code passed a full 222-test regression suite on a newly initialized, isolated MariaDB instance, and the tested user and admin browser journeys worked. The primary XAMPP MariaDB instance remains unavailable and logs InnoDB redo/tablespace sequence errors. `/health` on the isolated instance returns 503 because no current valid backup is present. Neither a healthy test database nor a green unit suite makes the actual Apache installation ready for users.

These percentages are **planned QA checks passed today**, not source-line coverage, a percentage of routes individually tested, or a guarantee that the system is defect-free. A checked **FAIL** records an executed check that did not pass and contributes zero. An unchecked item was not fully verified. Every check has equal weight.

| Area | Passed / planned | Overall QA pass percentage | Executed checks |
|---|---:|---:|---:|
| Admin | **9 / 12** | **75.0%** | 10 / 12 |
| User | **10 / 12** | **83.3%** | 11 / 12 |
| Combined | **19 / 24** | **79.2%** | 21 / 24 |

### Admin checks

- [x] **PASS — route inventory:** 83 `admin/*` routes registered; the main areas are dashboard, service requests, incident reports, maintenance, messenger, notifications, users, technicians, settings and operations.
- [x] **PASS — sign-in/device gate:** admin-device challenge feature tests passed; a real Chromium sign-in completed first-device trust and reached `/admin/dashboard`.
- [x] **PASS — role and object access:** all 83 admin routes list `Authenticate` and `AdminMiddleware`; policy tests passed; a client received 403 for an admin GET and POST in a two-account HTTP probe.
- [x] **PASS — core service-request lifecycle:** the full suite covered create-on-behalf, approval/status/workflow boundaries, completion and authorization. This is representative feature coverage, not every route's full input matrix.
- [x] **PASS — incident and maintenance flows:** admin maintenance create/edit and record/PDF authorization feature tests passed; both admin index pages returned 200 in Chromium.
- [ ] **PARTIAL — technician and user-management breadth:** unlock, forced logout, required password change, secure reset invitation and account settings passed feature tests. Every technician CRUD and activation path was not individually exercised in this run.
- [x] **PASS — settings/security controls:** settings switches, validation, 2FA requirements, upload limit, client session limit and configurable login lock were exercised by feature tests.
- [x] **PASS — messenger and notifications:** user/admin round-trip with private attachments and notification privacy/state tests passed; both admin pages returned 200 in Chromium.
- [x] **PASS — operations and audit UI:** operations authorization and compact audit/messenger pagination tests passed; `/admin/operations` returned 200.
- [x] **PASS — desktop browser and automated axe:** nine admin pages returned 200 with **0 axe violations**. Three have `aria-prohibited-attr` items requiring manual review; automated pass is not a screen-reader pass.
- [x] **FAIL — live health and backups:** the primary database is down and the operational backup directory has no current archives after the test-isolation incident described below.
- [ ] **NOT RUN — representative Apache load and full performance:** no valid admin concurrency or tail-latency result was produced against a healthy Apache deployment.

### User checks

- [x] **PASS — route inventory/auth wiring:** 96 non-admin routes registered (93 excluding Ignition); all 52 inspected request, incident, maintenance, account, message and notification routes list `Authenticate`.
- [x] **PASS — account journey:** real Chromium registration, signed email verification, login and logout completed. Verification used a generated signed URL because no real inbox was available in the isolated environment.
- [x] **PASS — password, 2FA and sessions:** DB-backed feature tests covered current-password/code validation, recovery codes, other-session revocation, guest denial and cross-user denial.
- [x] **PASS — service requests:** browser submission with PDF, dashboard total, history and detail passed; feature tests covered validation, workflow, attachments, clarification and schedule responses.
- [x] **PASS — incident and preventive maintenance:** owner lists, create/detail boundaries, PDF access and cross-user denial passed feature tests.
- [x] **PASS — messenger and notifications:** browser message send/display passed; feature tests covered admin/user attachment exchange, read/delete state and notification isolation.
- [x] **PASS — settings and account isolation:** profile/notification settings and the user security routes passed feature tests; two-account HTTP probes found no other-user markers on five user surfaces.
- [x] **PASS — live security probes on isolated data:** other-user request/edit/PDF/attachment/message access returned 403; admin GET/POST returned 403; CSRF-less POST returned 419; disguised PHP/JPEG created no request; script markup rendered escaped; mass-assignment fields did not change owner, status or role. With database cache, request throttling reached 429 and invalid login attempts displayed the application's lock message on attempt six (HTTP 302 redirect, not 429).
- [x] **PASS — responsive browser approximation:** Chromium and WebKit passed at **375, 768 and 1280 px** with no horizontal overflow on dashboard, request list and request form. Both engines completed login → submit → list → detail at 1280 px.
- [x] **PASS — automated accessibility:** axe reported **0 violations on 13 public/user pages**. Six pages had indeterminate color-contrast items that still need manual review.
- [x] **FAIL — live health and backups:** the isolated `/health` reported database/cache/storage healthy but `backup_freshness=false` and HTTP 503; the real Apache installation is not healthy while its primary DB is down.
- [ ] **NOT RUN — production-like load, real devices and assistive technology:** no valid Apache 15-VU result, physical phone/tablet pass, Firefox result, NVDA/VoiceOver pass or human first-time-user study was completed today.

## Reproducible evidence

| Check | Result and artifact |
|---|---|
| Full PHP regression | `vendor\bin\phpunit --no-coverage` against a **fresh disposable MariaDB on port 3307**, with `APP_CONFIG_CACHE=bootstrap/cache/config-testing.php` and a non-live database: **222 tests, 1,279 assertions, exit 0** after the backup-isolation fix. [Raw output](../storage/app/qa-phpunit-final-20261002.txt). No line-coverage driver was used, so this is not a line-coverage percentage. |
| Syntax and templates | `php -l`: 179 PHP files, 0 syntax failures. `php artisan view:cache`, responsive source audit and `composer validate --no-check-publish`: exit 0. |
| Route and security wiring | `php artisan route:list --json`: 179 routes total, 83 admin and 96 other. [Inventory](../storage/app/qa-routes-20261002.json). All 83 admin routes listed `AdminMiddleware`; all 52 inspected user feature routes listed `Authenticate`. Middleware inspection alone does not prove per-record policy behavior. |
| User browser journey | Chromium registration → signed verification → PDF request → dashboard/list/detail → message → logout: passed. The browser test was updated to open the current service category before selecting a service. |
| Admin browser/axe | Nine pages 200, zero axe violations. [Detailed scan](../storage/app/qa-admin-browser-20261002.json). The first-device trust step was completed through its normal UI. |
| User axe | 13 pages, zero violations, six manual contrast items. [Detailed scan](../storage/app/qa-a11y-20261002.json). |
| Browser widths | Chromium and WebKit each passed at 375/768/1280 px. [Chromium](../storage/app/qa-compat-chromium-20261002.json), [WebKit](../storage/app/qa-compat-webkit-20261002.json). These are simulated viewports, not physical devices. A combined Firefox automation run did not finish, so Firefox is unverified. |
| Two-account HTTP security | Cross-user/admin denial, CSRF, upload, escaping, mass assignment and rate-control results are in the [isolated security log](../storage/app/qa-user-security-database-cache-20261002-final.jsonl). The first in-memory-cache run could not measure cross-request throttling; it was repeated with the configured database cache. |
| Query scaling | The feature suite printed 12 dashboard queries for both 1 and 21 rows, and 7 request-list queries for both sizes. This addresses query growth only; it is not a production latency benchmark. |

## Critical backup and database finding

At the start of this pass, `storage/app/backups` contained two September 30 archives. `php artisan system:restore mis-backup-20260930-213159.zip` passed its **read-only** archive/manifest check. During the first full suite, `SystemCommandTest::test_backup_command_creates_a_verified_database_only_archive` invoked `system:backup --retention=1` against that same operational directory. Its retention step removed the two September archives because they were older than one day. **This QA run caused their removal.** The backup directory now contains only `.gitkeep`.

The test has been corrected: test application configuration points backups to `storage/app/testing-backups`, and `SystemCommandTest` uses its own unique test directory. Backup creation, restore validation, health, verification and the admin operations listing now read the configured directory; production defaults remain `storage/app/backups`. Nine focused backup/health tests passed after the change (29 assertions). This prevents another test run from pruning operational archives, but it does **not** recover the deleted ones.

I found only July 2026 archives in a separate OneDrive backup folder, not copies of the removed September archives. The primary MariaDB data directory was copied while that instance was stopped to [this raw TAR snapshot](../storage/app/incident-mysql-data-20261002.tar) (**158,746,624 bytes; 344 listed entries; main database and `ibdata1` present**). It is sensitive recovery material and **not a verified restorable backup**. Attempts to start a recovery clone still hit InnoDB errors; no SQL export was obtained. An incomplete working copy remains at `storage/app/incident-preserved-mysql-data-20261002`; do not treat it as a backup. Windows shadow-copy inspection was unavailable without elevation. Preserve the original data directory and TAR snapshot for a database specialist. Do not replace the live database with the disposable QA database.

The isolated `/health` response was HTTP 503 with `database=true`, `cache=true`, `storage=true`, `backup_freshness=false`; the primary Apache installation returned 500/timeout while MariaDB was down. The latest issue is more serious than the earlier backup-freshness alert: data availability and recovery need attention first.

## Next actions

1. **Recover or export the primary MariaDB data from a preserved copy.** Verify any recovered SQL by importing it into another clean instance before restoring service. Obtain a new valid operational backup and confirm `/health` returns 200. Treat the July archives as old fallbacks only.
2. **Re-run the full suite and a production-like Apache load smoke test after the primary database is stable.** The disposable suite and single-thread PHP browser server cannot establish Apache concurrency or deployment health.
3. **Finish accessibility and compatibility checks:** manually review the three admin `aria-prohibited-attr` findings and gradient contrast, run Firefox and physical phone/tablet checks, then NVDA or VoiceOver and a short first-time-user study.
4. **Complete the remaining function matrix:** exercise each technician CRUD/activation path and each admin mutation with its own happy, invalid and forbidden cases. The current suite provides broad workflow coverage, not a complete route-by-route assertion matrix.

See [operations.md](operations.md), [coverage-history.md](coverage-history.md), and the [2026-09-24 user-side QA report](USER-SIDE-QA-REPORT-2026-09-24.md) for background. Earlier scores are historical and are not part of today's percentages.
