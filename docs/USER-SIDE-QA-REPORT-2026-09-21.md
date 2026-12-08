# MISEREQ user-side QA report — 2026-09-21

## Scope and verdict

This pass covered the 86 non-admin routes registered from `routes/web.php`. It ran unit, feature/integration, live black-box security, concurrent load, assembled-system, browser E2E, automated usability walkthrough, compatibility review, single-user performance, and axe accessibility checks.

The main user journey works under normal use: registration, verification, login, service-request submission with an attachment, request history/details, messaging, and logout all passed in a real Chromium session. The tested authorization and abuse controls also held. The initial Apache run exposed intermittent missing-key errors and a crashing PCOV-enabled Apache child. After making Sentry configuration cacheable, building a stable Laravel config cache, fully restarting Apache, disabling PCOV in the web runtime, and moving binary PDF output to the file cache, the repeated two-minute load run completed with zero 5xx responses, connection failures, or timeouts.

The password, settings-based 2FA, and session-management routes that were originally blind now have a focused 29-test, 119-assertion security matrix. The tests cover successful changes, invalid passwords and authenticator codes, guest rejection, incomplete 2FA sessions, cross-user ID manipulation, recovery-code regeneration, and session isolation. Password changes intentionally preserve the active session and revoke the user's other active sessions. Password changes/resets, 2FA disablement, and new-device events use mandatory security email delivery even when user and global optional-notification preferences are disabled.

Backup freshness has been restored, and `/health` now returns 200. Windows power events proved that the laptop slept through the 02:00 windows on September 19-21; there was no failed backup command because Laravel was never invoked at those times. The scheduler task and application now both recover missed windows, but the automatic 02:00 result still requires the scheduled September 22 morning check.

## Ten-category result

| Type | Result | Executed evidence | Limits / follow-up |
|---|---|---|---|
| 1. Unit | PASS | 46 tests, 253 assertions. DTO inference/boundaries, display labels, edit/cancel state boundaries, workflow transitions, request creation and control-number retry. | PHPUnit reported that no code-coverage driver is installed, so a line percentage is unavailable. |
| 2. Integration | PARTIAL PASS | 92 focused feature tests, 484 assertions. Major request, messaging, incident/maintenance, upload, account/preferences, draft, approval, responsive-page, password, settings-based 2FA, and session-management flows passed. External mail/queue/storage were faked where applicable. | The suite does not yet give every one of the 86 routes its own happy-path, invalid-input, database-state, and guest assertion. Remaining blind spots are listed below. |
| 3. Live security | PASS for executed attacks | Two real user sessions: cross-user request/edit/PDF/attachment/message access returned 403; admin GET/POST returned 403; mass-assignment fields did not persist; CSRF-less POST returned 419; disguised PHP/JPEG was rejected; injected markup rendered escaped; login and request throttles reached 429. | These are focused black-box probes, not a penetration-test certification. |
| 4. Load | PASS after remediation | Apache: 15 VUs for 121.22 s, 1,752 requests. All 15 submissions succeeded, 0 duplicate control numbers, the queue drained, and failed-job count did not increase. Dashboard and request-list error rates were both 0%, with no 5xx, connection failures, or timeouts. | The initial run failed because config was uncached; an intermediate run also exposed PCOV crashing the Apache child. Both causes were corrected and the full test was repeated. |
| 5. System | PASS for automated scenarios | Continuous submit → track → details → message flow passed; the remediated mixed concurrent read/submission/queue scenario also passed. | Notification preference and delivery were tested separately, not as a human-observed end-to-end email delivery. |
| 6. E2E | PASS | Real Chromium: register → signed verification test seam → submit request with PDF → dashboard count → list → details → send message → logout. Visible content was asserted with role/label selectors. | Verification used a generated signed URL because this isolated environment did not deliver a real inbox message. Failure screenshot and trace are retained. |
| 7. UAT/usability | HUMAN FOLLOW-UP | Automated first-time-user walkthrough completed. The department field now uses one labelled native select, removing the combobox/listbox accessible-name ambiguity. | A request can succeed and redirect with an updated count without an obvious success confirmation. Registration required fields rely mainly on browser semantics. Real first-time users should validate these observations. |
| 8. Compatibility | STATIC ONLY | PHP constraint `^8.1`; executed on PHP 8.2.12 / Laravel 10.50.2. User-facing source reviewed for OS paths and modern CSS/JS. | Live Chrome, Edge, Firefox, Safari, physical phone and tablet tests remain manual. `:has()`, dynamic viewport units, `backdrop-filter`, optional chaining and `fetch` require reasonably current browsers. Operational scripts contain Windows/XAMPP assumptions. |
| 9. Performance | PARTIAL PASS | Twelve major routes returned 200 in Chromium. Query profile: dashboard 12 queries for both 1 and 21 rows; request list 7 for both 1 and 21 rows. The cold request-details transfer fell from 887,926 to 142,170 bytes after resizing the two header logos and serving WebP with optimized PNG fallbacks. | Local single-user wall time was about 2.8–4.1 s and TTFB about 1.12–1.22 s. The local server is not a production benchmark. |
| 10. Accessibility | AUTOMATED PASS / MANUAL PENDING | Axe ran on login, registration, 11 authenticated route pages, and a real request-details page. All 14 pages had 0 violations and 0 `aria-prohibited-attr` findings after remediation. | Axe still marks gradient-backed text contrast as indeterminate on authenticated pages. Complete NVDA/VoiceOver keyboard, announcement, and visual contrast testing manually. |

## Load results

| Method and route | Requests | p50 | p95 | p99 | Error rate | 5xx | Connection failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| `GET /login` | 20 | 308.35 ms | 440.11 ms | 468.78 ms | 0% | 0 | 0 |
| `POST /login` | 20 | 720.42 ms | 781.42 ms | 807.24 ms | 25%* | 0 | 0 |
| `GET /dashboard` | 849 | 535.88 ms | 958.88 ms | 1,200.65 ms | 0% | 0 | 0 |
| `GET /requests` | 833 | 532.58 ms | 961.07 ms | 1,166.81 ms | 0% | 0 | 0 |
| `GET /requests/create` | 15 | 551.06 ms | 1,031.49 ms | 1,031.49 ms | 0% | 0 | 0 |
| `POST /requests` | 15 | 697.76 ms | 789.27 ms | 789.27 ms | 0% | 0 | 0 |

`POST /login` includes five expected 429 responses while the runner waited through the IP-based login throttle; all 15 virtual users subsequently authenticated.

The initial log recorded `Illuminate\Encryption\MissingAppKeyException: No application encryption key has been specified`. Apache and CLI were also using different default PHP installations, and no Laravel config cache existed. `config:cache` initially failed because `config/sentry.php` contained a closure; the sanitizer was moved to a serializable static callback. Apache then confirmed that it read `C:\xampp_new\php\php.ini`, the expected project root and `.env`, and a cache containing a non-empty key.

An intermediate run had zero 5xx but still dropped connections when the Apache child exited with Windows access-violation status `3221225477`. PCOV was loaded and enabled in the shared Apache `php.ini`; disabling this CLI coverage extension in the web runtime stopped the crash. The final worker PIDs remained stable throughout the successful run.

The run also found that `GeneratePdfJob` wrote binary PDF bytes to the default database cache. The job now explicitly uses the file cache, matching both PDF controllers. The final failed-job count stayed at 22 before and after the run, and the queue ended at zero. Email execution used a temporary cached `array` mailer, so no real mail was sent; normal SMTP configuration was restored afterward.

## Backup health investigation

The Laravel schedule still registers `system:backup --quiet` at exactly 02:00 with `withoutOverlapping()` and `onOneServer()`. It has no environment condition; the machine currently uses `APP_ENV=local`. Neither `scheduler.log` nor `laravel.log` contains a backup invocation or failure around 02:00 on September 19, 20, or 21.

Windows power events provide the missing cause. The laptop slept from approximately 20:58 September 18 to 14:39 September 19, 22:12 September 19 to 06:30 September 20, and 21:35 September 20 to 06:23 September 21. Windows Task Scheduler also logged event 153 stating that `WVSU MIS Laravel Scheduler` missed its schedule. Thus the backup command was never invoked; it did not start and fail.

The Windows task was missing again when inspected after its last 15:21 run, so it was recreated as SYSTEM with `StartWhenAvailable=true`, battery execution allowed, and the correct `run-scheduler.ps1` action. A natural 18:15 run completed with exit 0. The application now also runs `system:backup --if-due --quiet` every 15 minutes outside 01:45-02:14; it creates one catch-up archive when the latest 02:00 cutoff is uncovered.

A manual verified backup created `mis-backup-20260921-181148.zip` (7,821,423 bytes). A subsequent `--if-due` run skipped the duplicate, and `/health` returned 200 with every check true. The permanent `MISEREQ Daily Backup Verification` Windows task runs at 08:00 with missed-run recovery. It validates ZIP contents, requires coverage after the latest 02:00 cutoff and within 24 hours, calls `/health`, writes a dated JSON report, displays a Windows notification, and emits a warning-level Sentry event on failure. Its first live September 22 result remains the closure gate.

## Security evidence

| Probe | Actual result |
|---|---|
| User A reads/edits User B request | 403 / 403 |
| User A opens User B request PDF or attachment | 403 / 403 |
| User A reads User B conversation | 403 |
| Regular user opens/posts to admin route | 403 / 403 |
| Request mass assignment | Created row remained `pending` and owned by the authenticated user |
| Profile/account mass assignment | Role remained `user`; `is_admin` remained false |
| Account isolation | User B markers absent from A's dashboard, requests, messenger and notifications |
| Disguised `shell.php.jpg` | Rejected; no request created |
| Script/quote/SQL metacharacters | Persisted as data and rendered escaped, not raw |
| POST without CSRF token | 419 |
| Failed-login burst | 429 reached |
| Submission burst | 429 reached |

## Performance and accessibility detail

The cache-disabled request-details measurement fell from 887,926 bytes before optimization to 142,170 bytes afterward, an 83.99% reduction. The browser-selected logo transfer fell from 765,340 to 18,972 bytes. The WVSU source was 499x500 and 451,180 bytes; its 108x108 WebP is 13,404 bytes and its optimized PNG fallback is 28,336 bytes. The Bagong Pilipinas source was 640x599 and 313,560 bytes; its aspect-preserving 98x92 WebP is 4,968 bytes and its optimized PNG fallback is 14,031 bytes. Both optimized formats retain transparency. Actual-size before/after header captures showed no visible distortion or material quality loss.

| Axe page | Violations | Incomplete/manual review |
|---|---:|---|
| `/login` | 0 | 0 |
| `/register` | 0 | 0 |
| `/dashboard` | 0 | gradient color contrast review |
| `/requests` | 0 | gradient color contrast review |
| `/requests/create` | 0 | gradient color contrast review |
| request details | 0 | gradient color contrast review |
| `/incident-reports` | 0 | gradient color contrast review |
| `/incident-reports/create` | 0 | gradient color contrast review |
| `/pm-checklists` | 0 | gradient color contrast review |
| `/user/messenger` | 0 | gradient color contrast review |
| `/user/settings` | 0 | gradient color contrast review |
| `/user/notifications` | 0 | gradient color contrast review |
| `/user/profile` | 0 | gradient color contrast review |
| `/user/security` | 0 | gradient color contrast review |

## Route-by-route coverage

Legend: **U** supporting unit logic; **I** feature/integration; **S** live security; **L** load; **Y** assembled-system scenario; **E** browser E2E; **P** browser/query performance; **A** axe. `Partial` means the route was exercised but not with the complete happy/invalid/DB/guest matrix. **BLIND** means no route-level dynamic execution was found in this pass.

| Method | Route | Evidence | Result / remaining gap |
|---|---|---|---|
| GET | `/` | I | PASS render |
| GET | `/health` | live HTTP | PASS after verified manual backup: 200 with all checks true |
| GET | `/login` | I,S,L,A | PASS |
| POST | `/login` | I,S,L,E | PASS; throttling reached 429 |
| GET | `/register` | I,E,A | PASS |
| POST | `/register` | E | PASS; integration invalid-input/DB matrix missing |
| GET | `/forgot-password` | I | PASS render only |
| POST | `/forgot-password` | — | **BLIND** |
| GET | `/reset-password/{token}` | I | PASS render-level coverage only |
| POST | `/reset-password` | — | **BLIND** |
| GET | `/verify-email` | E | PASS |
| GET | `/verify-email/{id}/{hash}` | E | PASS using signed test URL |
| POST | `/email/verification-notification` | — | **BLIND** |
| GET | `/confirm-password` | — | **BLIND** |
| POST | `/confirm-password` | — | **BLIND** |
| GET | `/password/required` | — | **BLIND** |
| PUT | `/password/required` | — | **BLIND** |
| PUT | `/password` | I | PASS password validation/change, guest guard, completed-2FA requirement, active-session preservation and other-session revocation |
| GET | `/2fa/setup` | I | Partial render/security-page coverage |
| POST | `/2fa/setup` | — | **BLIND** |
| GET | `/2fa/verify` | I | Partial render coverage |
| POST | `/2fa/verify` | — | **BLIND** |
| POST | `/logout` | E | PASS |
| GET | `/dashboard` | I,S,L,Y,E,P,A | PASS after config-cache and Apache runtime remediation |
| GET | `/requests` | I,S,L,Y,E,P,A | PASS after config-cache and Apache runtime remediation |
| GET | `/requests/create` | I,L,E,P,A | PASS |
| POST | `/requests` | U,I,S,L,Y,E | PASS; 15/15 concurrent submissions, no duplicates |
| GET | `/requests/{request}` | U,I,S,Y,E,P,A | PASS owner flow and cross-user denial |
| GET | `/requests/{request}/edit` | U,S | Partial: cross-user 403; owner form/update happy path missing |
| PUT/PATCH | `/requests/{serviceRequest}` | U | **BLIND HTTP path**; supporting state logic only |
| DELETE | `/requests/{request}` | U | **BLIND HTTP path**; supporting cancel boundary only |
| GET | `/request/{id}/print` | — | **BLIND** |
| GET | `/request/{id}/pdf` | I,S | PASS owner PDF and cross-user denial |
| GET | `/request/{id}/download-pdf` | — | **BLIND** |
| GET | `/requests/{request}/attachment` | S | Partial: cross-user denial only |
| GET | `/requests/{request}/attachments/{attachment}` | E | Partial: upload established; direct download not asserted |
| DELETE | `/requests/{request}/attachments/{attachment}` | I | PASS owner-only editable-request deletion, physical secure-disk removal, guest redirect, and non-owner/admin denial |
| GET | `/requests/{request}/clarification-attachments/{attachment}` | I | PASS owner/admin download, guest redirect, non-owner denial, and mismatched request/attachment rejection |
| POST | `/requests/{request}/feedback` | I | Partial presentation coverage; submit action matrix missing |
| POST | `/requests/{request}/confirm-resolution` | U | **BLIND HTTP path** |
| POST | `/requests/{request}/reopen` | U | **BLIND HTTP path** |
| POST | `/requests/{request}/clarifications/{clarification}/answer` | I | PASS owner persistence/workflow, required-answer validation, guest redirect, non-owner denial, and mismatched request/clarification rejection |
| POST | `/requests/{request}/schedule-response` | I | PASS owner persistence/status log, guest redirect, and non-owner/admin denial |
| POST | `/api/requests/duplicate-check` | E | Partial incidental browser execution; response cases not asserted |
| GET | `/api/request-draft` | I,E | PASS |
| PUT | `/api/request-draft` | I | PASS valid and invalid payload |
| DELETE | `/api/request-draft` | I | PASS |
| GET | `/user/messenger` | I,S,Y,E,P,A | PASS |
| GET | `/api/messages/request/{id}` | I,S,E | PASS owner flow/cross-user denial |
| GET | `/api/messages/request/{id}/new` | — | **BLIND** |
| GET | `/api/messages/request/{id}/unread` | — | **BLIND** |
| POST | `/api/messages/send` | I,S,Y,E | PASS valid, empty and injection cases |
| POST | `/api/messages/{id}/read` | — | **BLIND** |
| GET | `/messages/attachments/{attachment}` | — | **BLIND** |
| GET | `/user/notifications` | I,S,P,A | PASS render/isolation; mutation flows below remain incomplete |
| GET | `/api/user/notifications` | I,S | PASS isolation |
| POST | `/api/notifications/read-all` | I | Partial guest guard only |
| POST | `/api/notifications/{id}/read` | I | PASS owner mutation, guest redirect, and cross-user ID rejection |
| DELETE | `/api/notifications` | I | Partial guest guard only |
| DELETE | `/api/notifications/{id}` | I | PASS owner deletion, guest redirect, and cross-user ID rejection |
| GET | `/api/user/login-history` | I | Partial guest guard only |
| GET | `/user/profile` | I,S,P,A | PASS render/isolation |
| GET | `/user/settings` | I,P,A | PASS render |
| GET | `/user/security` | I,P,A | PASS render |
| POST | `/user/settings/profile` | I,S | PASS validation, DB state and mass-assignment |
| POST | `/user/settings/password` | I | PASS password validation/change, guest guard, completed-2FA requirement, active-session preservation and other-session revocation |
| POST | `/user/password` | I | PASS password validation/change, guest guard, completed-2FA requirement, active-session preservation and other-session revocation |
| POST | `/user/settings/notifications` | I | PASS DB persistence/isolation |
| POST | `/user/settings/2fa/setup` | I | PASS current-password requirement, guest guard and authenticated-user scoping |
| POST | `/user/settings/2fa/enable` | I | PASS valid pending secret/code, invalid-code rejection, guest guard and cross-user injection isolation |
| GET | `/user/settings/2fa/recovery-codes` | I | PASS recent password-confirmation and guest guards |
| POST | `/user/settings/2fa/recovery-codes` | I | PASS current password/code, invalid-credential rejection, guest guard and cross-user isolation |
| POST | `/user/settings/2fa/disable` | I | PASS current password/code, invalid-credential rejection, guest guard and cross-user isolation |
| DELETE | `/user/settings/sessions/{session}` | I | PASS current-password requirement, guest guard, owner revocation and cross-user 403 |
| POST | `/user/settings/sessions/logout-others` | I | PASS current-password requirement, active-session preservation, other-session revocation, guest guard and cross-user isolation |
| GET | `/incident-reports` | I,P,A | PASS owner index/layout/counts |
| GET | `/incident-reports/create` | I,P,A | PASS render |
| POST | `/incident-reports` | I | PASS DB/notification behavior and guest guard |
| GET | `/incident-reports/{incident_report}` | I | Partial: cross-user 403; owner happy-path detail assertion missing |
| GET | `/incident-reports/{incident_report}/edit` | — | **BLIND** |
| PUT/PATCH | `/incident-reports/{incident_report}` | — | **BLIND** |
| GET | `/incident-reports/{incidentReport}/pdf` | I | PASS owner PDF and cross-user denial |
| GET | `/pm-checklists` | I,P,A | PASS owner index/layout/counts |
| GET | `/pm-checklists/create` | — | **BLIND** (intended UX redirects maintenance work to service request, but route needs an assertion) |
| GET | `/pm-checklists/{pmChecklist}` | I | Partial: cross-user denial; owner detail happy path missing |
| GET | `/pm-checklists/{pmChecklist}/pdf` | I | PASS owner PDF and cross-user denial |

## Commands and preserved artifacts

Key executed commands:

```text
vendor\bin\phpunit --testsuite Unit
OK, but there were issues! Tests: 46, Assertions: 253, PHPUnit Warnings: 1.

vendor\bin\phpunit [11 focused user-side feature files]
OK, but there were issues! Tests: 63, Assertions: 365, PHPUnit Warnings: 1.

vendor\bin\phpunit --no-coverage tests\Feature\UserCredentialSecurityRoutesTest.php
OK (29 tests, 119 assertions)

vendor\bin\phpunit --no-coverage [credential suite plus existing authentication/account regressions]
OK (69 tests, 296 assertions)

vendor\bin\phpunit --no-coverage tests\Feature\RemainingBlindUserRoutesTest.php
OK (17 tests, 61 assertions)

vendor\bin\phpunit --no-coverage
OK (186 tests, 928 assertions)

C:\xampp_new\php\php.exe -d extension=php_pcov.dll -d pcov.enabled=1 vendor\bin\phpunit --coverage-text
OK (186 tests, 928 assertions); Lines: 42.77% (2,669/6,241)

PERF_QUERY_COUNTS {"dashboard_1_record":{"count":12,"time_ms":10.82},"dashboard_21_records":{"count":12,"time_ms":11.27},"requests_1_record":{"count":7,"time_ms":6.75},"requests_21_records":{"count":7,"time_ms":7.09}}

php artisan view:cache
INFO Blade templates cached successfully.

php tests/responsive/source-audit.php
Responsive source audit passed for 7 shared/public interfaces.

node tests/responsive/a11y-audit.js
PASS: 14 pages, 0 violations, 0 aria-prohibited-attr findings.

php scripts/optimize-header-logos.php
WVSU: 451,180-byte source -> 13,404-byte WebP; Bagong Pilipinas: 313,560-byte source -> 4,968-byte WebP; transparency retained.

node tests/browser/request-details-weight.js
Cold request details: 887,926 bytes before -> 142,170 bytes after.
```

Artifacts:

- `storage/app/user-side-load-results.txt` — valid Apache load summary.
- `storage/app/user-side-load-results-pcov-disabled.txt` — final clean 15-VU remediation run.
- `storage/app/backups/mis-backup-20260921-181148.zip` — verified manual recovery archive.
- `storage/logs/scheduler-install.log` — repaired Windows task settings and runner action.
- `storage/logs/backup-automatic-verification-20260921.log` — successful dry run of the permanent 08:00 safety check.
- `storage/app/user-side-e2e-failure.png` and `storage/app/user-side-e2e-trace.zip` — retained from earlier E2E debugging as requested.
- `storage/app/user-side-routes.json` — route inventory used for this report.

- `storage/app/user-side-a11y-after-aria-fixes.json` — final 14-page axe output after department and ARIA remediation.

- `storage/app/header-logos-before.png` and `storage/app/header-logos-after.png` — actual-size visual comparison.
- `storage/app/request-details-weight-after-logo-optimization.json` — cache-disabled page and per-logo transfer measurements.
- `storage/app/user-side-a11y-after-logo-optimization.json` — final accessibility verification after the image changes.

## Required manual follow-up

1. Review `storage/logs/backup-automatic-verification-20260922.log` after the recurring 08:00 check. Require `status=pass`, `covers_latest_window=true`, and `coverage_source` equal to either `scheduled_02_00_window` or `catch_up_or_manual` before declaring the safety net proven.
2. Run Chrome, Edge, Firefox and Safari checks, then use a physical phone and tablet, including opening the on-screen keyboard on auth and form pages.
3. Run NVDA or VoiceOver through registration, request submission, status tracking and messaging; verify names, state announcements, focus order, and gradient text contrast.
4. Conduct a short first-time-user study focused on submission confirmation, required-field clarity, department selection and notification confidence.
