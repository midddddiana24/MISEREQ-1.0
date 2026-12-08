# MISEREQ user-side QA re-verification — 2026-09-24

## Scope and verdict

This is a fresh execution of the ten requested QA categories against the current Laravel routes and the local Apache deployment at `http://localhost/mis-service-request/mis-service-request/public`. The route inventory was regenerated before testing: Laravel reported 179 total routes and 93 non-admin/non-Ignition routes. The inventory is preserved at `storage/app/user-side-routes-20260924.json`.

The verified HTTP security controls, concurrent request creation, queue drain, system-level business scenario, Chromium/WebKit responsive rendering, page weight, query scaling, axe scan, and keyboard flow performed well. The system is **not ready for an unqualified release recommendation**. A real Chromium journey consistently fails at the messaging step when the application is hosted below an Apache subdirectory, and MariaDB restarted during the first feature run with serious InnoDB redo/tablespace sequence warnings. The database remained stable afterward, all tables passed `mysqlcheck`, both databases could be logically dumped, and `/health` returned 200, but those checks do not repair or disprove the logged storage inconsistency.

## Consolidated score

| # | Category | Result | Score | Executed evidence and limitation |
|---:|---|---|---:|---|
| 1 | Unit testing | PARTIAL PASS | 0.90 | All 46 tests and 253 assertions passed. PHPUnit exited 1 solely because no coverage driver was loaded. An earlier run while the production config cache existed was safely blocked from using the live DB. |
| 2 | Integration testing | PARTIAL PASS | 0.85 | All 140 feature tests and 675 assertions completed with no test failure; exit 1 was the same runner warning. The first attempt lost MySQL during a 2FA test, exposing the database restart. Previously blind route tests are present and executed. |
| 3 | Live security | PASS | 1.00 | Two real accounts: IDOR/admin probes 403, missing CSRF 419, bad upload rejected, injected markup escaped, mass-assignment fields ignored, request and login throttles reached 429. |
| 4 | Load testing | PARTIAL PASS | 0.90 | 15 VUs for 121.84 s: 1,057 requests; target reads/submissions had 0% errors, 0 5xx, 0 timeouts/connections failures, 15/15 submissions, and 0 duplicate control numbers. Five setup login retries were 429 after the preceding security burst. Apache workers could not be fully restarted from this non-elevated session. |
| 5 | System testing | PASS | 1.00 | One continuous HTTP/persistence scenario passed submit → history → details → message → clarification answer → schedule acceptance. Mixed reads, writes, and queue processing passed in the load scenario; queue returned to zero. |
| 6 | Browser E2E | FAIL | 0.65 | Register, signed verification, dashboard, attachment submission, history, and details passed. Messaging then failed consistently because the UI called a root-relative API outside the Apache application base; logout was therefore not reached. Screenshot and trace retained. |
| 7 | Usability heuristic approximation | PARTIAL | 0.65 | Automated registration/request walkthrough completed. Labels and password guidance were present; native validation focused the first invalid field. Friction: 17 service choices and no visible success message after request submission. Capped below 0.8 because this is not a human study. |
| 8 | Compatibility approximation | PARTIAL | 0.60 | Chromium and WebKit passed at 375/768/1280 px with no horizontal overflow; both completed login → submit → list → details at 1280 px. Firefox downloaded but failed to establish the Playwright control connection. Windows/XAMPP assumptions remain in operational scripts. |
| 9 | Performance | PASS | 1.00 | Controlled cold transfers were measured at 1 and 21 records; query counts stayed flat. Cold request-details transfer is 142,820 B. Optimized WebP logos render correctly and transfer 18,972 B combined. |
| 10 | Accessibility approximation | PARTIAL | 0.70 | Axe ran on 14 pages: 0 violations; 12 pages have manual `color-contrast` incomplete results. Chromium AX tree had 34 named interactive nodes and no unnamed interactive nodes; keyboard-only login and request submission passed. Capped below 0.8 because NVDA/VoiceOver was not run. |

**Arithmetic:** `0.90 + 0.85 + 1.00 + 0.90 + 1.00 + 0.65 + 0.65 + 0.60 + 1.00 + 0.70 = 8.25`; `(8.25 / 10) × 100 = 82.5%`.

## 1. Unit testing

The valid test-context command and output were:

```text
php artisan config:clear
vendor\bin\phpunit --testsuite Unit
.............................................. 46 / 46 (100%)
Tests: 46, Assertions: 253, PHPUnit Warnings: 1.
UNIT_EXIT=1
Warning: No code coverage driver available
```

After production `config:cache` had been rebuilt, the exact PHPUnit command was also deliberately tried once. The test safety guard detected the live database and stopped 38 database-backed cases with `Unsafe test database configuration`; exit code 2. No live test write occurred. Clearing the cache restored the correct PHPUnit environment and produced the passing result above. The production cache was rebuilt at the end of the pass.

## 2. Integration testing

The completed feature rerun produced:

```text
vendor\bin\phpunit --testsuite Feature
140 / 140 (100%)
Tests: 140, Assertions: 675, PHPUnit Warnings: 1.
Exit code: 1 (No code coverage driver available)
```

There were no assertion failures in the completed rerun. `tests/Feature/RemainingBlindUserRoutesTest.php` executed coverage for clarification answers, schedule responses, notification read/delete, request-attachment deletion, clarification-attachment access, guest rejection, cross-user denial, and the intended administrator cases.

The first feature attempt reached 140 tests/670 assertions before `UserCredentialSecurityRoutesTest` reported `MySQL server has gone away`. MariaDB restarted at 07:14:04. Its error log repeatedly said pages had a log sequence number “in the future,” warned that the database may be corrupt or paired with the wrong redo logs, and rolled back one recovered transaction. Follow-up evidence:

```text
mysqlcheck --check --databases mis_service_request_testing
[all 29 listed tables] OK

mysqldump --single-transaction --quick --skip-lock-tables mis_service_request
LIVE_DUMP_SCAN_EXIT=0

mysqldump --single-transaction --quick --skip-lock-tables mis_service_request_testing
TEST_DUMP_SCAN_EXIT=0
```

MariaDB stayed on PID 4836 from 07:14 through the end of testing. These successful logical checks reduce the immediate risk of unreadable rows but do not resolve the InnoDB redo inconsistency.

## 3. Live black-box security

The full raw run is `storage/app/user-side-security-results-20260924.txt`.

| Probe | Actual result |
|---|---|
| Two-account login | 302 / 302 |
| User A views/edits User B request | 403 / 403 |
| User A opens User B PDF/attachment/messages | 403 / 403 / 403 |
| User opens/posts to admin route | 403 / 403 |
| Request mass assignment | HTTP 302; stored owner remained user 18 and status remained `pending` |
| Profile mass assignment | HTTP 302; account remained role `user`, `is_admin=false` |
| Cross-account markers on dashboard/list/messages/notifications | All surfaces 200; no User B markers exposed |
| Disguised `shell.php.jpg` | Redirected to form; no request created |
| Stored script payload | Escaped in request detail and messenger; raw script absent |
| POST without CSRF | 419 |
| Request burst | 429 on attempt 8 |
| Separate login burst | 429 on attempt 11, matching the 10/minute route limit |

## 4. Apache load testing

Command context: `LOAD_BASE_URL=http://localhost/mis-service-request/mis-service-request/public`, 15 VUs, 120 seconds, isolated queue worker, then queue-drain and duplicate checks. Raw output: `storage/app/user-side-load-results-20260924.txt`.

| Method and route | Requests | p50 | p95 | p99 | Error rate | 5xx | Timeouts/connection failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| `GET /dashboard` | 503 | 1,267.55 ms | 1,552.96 ms | 1,972.49 ms | 0% | 0 | 0 |
| `GET /requests` | 484 | 1,241.92 ms | 1,566.72 ms | 1,995.99 ms | 0% | 0 | 0 |
| `GET /requests/create` | 15 | 1,484.41 ms | 2,968.30 ms | 2,968.30 ms | 0% | 0 | 0 |
| `POST /requests` | 15 | 2,195.72 ms | 2,663.32 ms | 2,663.32 ms | 0% | 0 | 0 |
| `GET /login` (setup) | 20 | 1,049.98 ms | 1,837.47 ms | 5,028.70 ms | 0% | 0 | 0 |
| `POST /login` (setup) | 20 | 1,556.83 ms | 2,370.32 ms | 2,592.29 ms | 25% | 0 | 0; five 429 responses |

The 15 created requests had 0 duplicate control numbers. Queue state was 0 before and 0 after; the pre-existing failed-job count stayed at 22. The five setup 429s resulted from the immediately preceding intentional login-throttle probe and did not affect the 15 authenticated VUs.

The cached configuration contains a non-empty application key and `php artisan config:cache` succeeded. A full Apache worker restart could not be completed: the bundled stop script did not replace PIDs 1872/13056, Apache's service shutdown reported that no `Apache2.4` service exists, and terminating the higher-privilege workers was denied. The load result therefore verifies the active workers with the current per-request cache file, not a freshly replaced Apache process set.

## 5. System testing

Raw output: `storage/app/user-side-system-scenario-20260924-rerun.json`.

```text
result: passed
submit: 302
track list: 200, control number visible
details: 200, marker visible
message: 200 application/json
clarification answer: 302, answer/answered_by/answered_at persisted
schedule response: 302, accepted/schedule_responded_at persisted
message_count: 1
```

The clarification and visit proposal were seeded as the administrative half of the workflow; every requester action used the real authenticated HTTP route. The mixed-concurrency portion was the 15-VU run: simultaneous reads and writes completed while a database queue worker processed jobs, and the queue ended empty.

## 6. Browser E2E

The registration harness was first updated to match the current native department `<select>` and to recognize `/verify-email` below the Apache base path. The rerun consistently reached:

```text
registration: passed
signed email verification: passed
request submission with PDF: passed
dashboard/list/details: passed
messaging: failed
```

At messaging, the UI displayed `Unexpected token '<', "<!DOCTYPE "... is not valid JSON` and retained the draft with a Retry button. `resources/views/user/messenger_new.blade.php` uses root-relative calls such as `fetch('/api/messages/send')`. In this deployment they go to `http://localhost/api/messages/send`, which returned **404 `text/html`**, instead of the real application route below `/mis-service-request/mis-service-request/public`. The same defect affects message-history URLs in that view. The API itself works when called at the correct application URL, as the system scenario proves.

Evidence:

- `storage/app/user-side-e2e-failure.png`
- `storage/app/user-side-e2e-trace.zip`
- `storage/app/user-side-e2e-results-20260924-final.txt`

Logout was not reached because the flow intentionally stopped at the failed messaging assertion.

## 7. Usability heuristic approximation

Raw output: `storage/app/user-side-usability-20260924.json`.

- Registration contained 9 controls, 7 required controls, no unlabeled control, a native department `SELECT`, and explicit 12-character password guidance.
- Empty submission moved focus to `first_name` and exposed the browser message “Please fill out this field.”
- The optional middle initial lacks an `autocomplete` token; this is minor.
- The request form exposes 17 service choices. Categories/headings help, but the volume remains a scanning burden on a phone.
- Draft recovery is visible.
- After a successful submission and dashboard redirect, no alert, flash message, or success text was visible. The changed request count is indirect confirmation and may leave a first-time user uncertain.

This is an automated Nielsen-style heuristic approximation. It does **not** replace observing an unfamiliar first-time user completing the task.

## 8. Compatibility approximation and static review

| Engine | 375 px | 768 px | 1280 px | Journey result |
|---|---|---|---|---|
| Chromium | 3 pages 200; no overflow | 3 pages 200; no overflow | 3 pages 200; no overflow | login → submit → list → details passed |
| WebKit | 3 pages 200; no overflow | 3 pages 200; no overflow | 3 pages 200; no overflow | login → submit → list → details passed |
| Firefox | Not executed | Not executed | Not executed | Runtime downloaded, but headless launch timed out before Playwright connected |

Evidence: `storage/app/compat-chromium-20260924.json` and `storage/app/compat-webkit-20260924.json`.

The static scan found no Windows path dependency in normal request/controller execution. Operational tooling is Windows/XAMPP-specific: `scripts/deploy.bat`, `install-scheduler-task.ps1`, `queue-worker-supervisor.ps1`, `run-scheduler.ps1`, `verify-automatic-backup.ps1`, and two older live-security scripts contain XAMPP paths or Windows APIs. That is consistent with the documented local deployment but is not portable server automation.

Playwright Chromium/WebKit are approximations. This does **not** replace real Edge, Safari, Firefox, or physical phone/tablet tests, especially on-screen keyboard and touch behavior.

## 9. Performance testing

### Controlled record scaling

| Page | 1 record cold transfer | 21 records cold transfer | 1-record queries | 21-record queries |
|---|---:|---:|---:|---:|
| Dashboard | 122,762 B | 125,889 B | 12 | 12 |
| Request history | 126,385 B | 158,883 B | 7 | 7 |

The controlled transfer run created an isolated verified user, measured with cache disabled, then deleted its records/account. The feature profiler printed:

```json
{"dashboard_1_record":{"count":12,"time_ms":15.41},"dashboard_21_records":{"count":12,"time_ms":16.71},"requests_1_record":{"count":7,"time_ms":9.67},"requests_21_records":{"count":7,"time_ms":19.77}}
```

### Logo optimization and request-details weight

The current header uses 2× display-size WebP assets with PNG fallback:

| Logo | Original file | Optimized WebP | Browser transfer | Natural → rendered |
|---|---:|---:|---:|---|
| WVSU | 451,180 B | 13,404 B | 13,704 B | 108×108 → 54×54 |
| Bagong Pilipinas | 313,560 B | 4,968 B | 5,268 B | 98×92 → 49×49 |

Original combined disk size is 764,740 B; optimized WebP combined disk size is 18,372 B, a 746,368 B (97.6%) asset reduction. The prior report measured the request-details page at about 886 KB. The fresh cold measurement is **142,820 B**, an approximate 743 KB/84% page reduction from that recorded baseline. The saved header screenshot, `storage/app/request-details-header-20260924.png`, shows both logos at the intended size with no visible distortion.

## 10. Accessibility testing

Raw axe output: `storage/app/user-side-axe-results-20260924.json`.

| Page | Violations | Incomplete/manual review |
|---|---:|---|
| `/login` | 0 | 0 |
| `/register` | 0 | 0 |
| `/dashboard` | 0 | `color-contrast` |
| `/requests` | 0 | `color-contrast` |
| `/requests/create` | 0 | `color-contrast` |
| `/incident-reports` | 0 | `color-contrast` |
| `/incident-reports/create` | 0 | `color-contrast` |
| `/pm-checklists` | 0 | `color-contrast` |
| `/user/messenger` | 0 | `color-contrast` |
| `/user/settings` | 0 | `color-contrast` |
| `/user/notifications` | 0 | `color-contrast` |
| `/user/profile` | 0 | `color-contrast` |
| `/user/security` | 0 | `color-contrast` |
| Request details | 0 | `color-contrast` |

The prior `aria-prohibited-attr` finding did not recur. Axe cannot determine contrast where gradients affect the sampled background. The recurring manual targets include `.brand-copy` text and, on some pages, `.eyebrow`, page title, and subtitle text.

The Chromium accessibility-tree and keyboard script (`storage/app/user-side-keyboard-a11y-20260924.json`) found 302 AX nodes, 34 interactive nodes, and 0 unnamed interactive nodes. It confirmed the required requestor name in the AX tree and used only Tab/typing/Space/Enter for the form interactions: username was reachable, password followed by one Tab, the Sign in button was reachable, the service checkbox, description, property field, and Submit request button were reachable, and submission redirected to the dashboard.

This does **not** replace listening to the actual output of NVDA or VoiceOver.

## Current operational state

At the end of the pass:

```text
php artisan config:cache
INFO Configuration cached successfully.
CACHED_APP_KEY_NONEMPTY=true
GET /login = 200

GET /health = 200
database=true, cache=true, storage=true, backup_freshness=true
backup_age_hours=1.13
backup=storage/app/backups/mis-backup-20260924-071559.zip
```

The Apache worker restart limitation remains as described in the load section.

## Human acceptance still required

1. **Real browsers:** complete the core flow in current Firefox, Edge, and Safari. Pay particular attention to form controls, file upload, browser validation, and the corrected messenger URL after it is fixed.
2. **Physical devices:** use a real phone and tablet; open the on-screen keyboard on login, registration, and request fields; verify viewport stability, touch targets, dropdown behavior, rotation, and no obscured submit controls.
3. **Screen readers:** run NVDA on Windows and VoiceOver on an Apple device through registration, request submission, status tracking, clarification, scheduling, and messaging. Confirm spoken names, required state, errors, status changes, and focus order.
4. **First-time user:** observe one person unfamiliar with MISEREQ registering and submitting a request without coaching. Check whether they understand the 17 service choices and whether they notice submission succeeded.
5. **Visual contrast:** inspect header/gradient text at the lightest gradient point in the real target browsers; axe left these as indeterminate rather than passing them.

## Most urgent remaining issue

The most urgent issue is the **MariaDB InnoDB redo/tablespace inconsistency and unplanned server restart** observed during the first feature run. Take a verified off-host backup/logical dump, preserve the current MariaDB data and error logs, and have the database rebuilt or restored through a controlled maintenance procedure before relying on it for production data. Do not delete InnoDB files or use forced recovery as an ad hoc repair. After database remediation, rerun the feature and 15-VU tests. The user-messenger root-relative API URL is the most urgent application defect and should be fixed immediately after the data layer is made trustworthy.

## Evidence index

- `storage/app/user-side-routes-20260924.json`
- `storage/app/user-side-security-results-20260924.txt`
- `storage/app/user-side-load-results-20260924.txt`
- `storage/app/user-side-system-scenario-20260924-rerun.json`
- `storage/app/user-side-e2e-results-20260924-final.txt`
- `storage/app/user-side-e2e-failure.png`
- `storage/app/user-side-e2e-trace.zip`
- `storage/app/user-side-usability-20260924.json`
- `storage/app/compat-chromium-20260924.json`
- `storage/app/compat-webkit-20260924.json`
- `storage/app/user-record-scale-performance-20260924.json`
- `storage/app/request-details-weight-20260924.json`
- `storage/app/request-details-header-20260924.png`
- `storage/app/user-side-axe-results-20260924.json`
- `storage/app/user-side-keyboard-a11y-20260924.json`

