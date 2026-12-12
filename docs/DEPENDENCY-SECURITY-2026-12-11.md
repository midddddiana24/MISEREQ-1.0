# Dependency security upgrade — December 11, 2026

## Result and scope

The refreshed Composer audit found **94 production advisory entries across 13 packages**, or **99 entries across 14 packages including development dependencies**. After upgrading the locked and installed packages, both audits report **zero known advisories and zero abandoned packages**. This is an audit of known package advisories, not a guarantee that the application has no security defects.

The complete corrected regression run passed **278 tests and 1,680 assertions**, with zero failures, errors, skipped cases, or risky-test flags, in **45 minutes 34.553 seconds**. All nine browser/viewport combinations and all 66 responsive screen checks passed. The known PDF layout/font and performance findings remain open as described below.

The application remains on PHP 8.2, with its existing Laravel application structure. No live database migration, seed, account change, or deployment was performed. The previous registration office and password-policy work is retained.

## Checklist

- [x] Save the exact pre-upgrade Composer manifests.
- [x] Refresh production and development dependency audits.
- [x] Review and install a compatible patched dependency resolution.
- [x] Enable Composer's insecure-package blocking without advisory ignores.
- [x] Verify the lock, installed audit, PHP extensions, package discovery, and application boot.
- [x] Verify focused authentication, password, 2FA, device, command, and backup checks: 87 tests, 369 assertions.
- [x] Verify the old test-lifecycle handler leak is corrected: 20 tests, 60 assertions.
- [x] Verify requester registration, signed email verification, attachment submission, messaging, and logout in Chromium.
- [x] Verify all nine admin pages return HTTP 200 with no automated axe violations.
- [x] Verify admin assignment/completion, requester feedback, and incident/maintenance submissions in the browser.
- [x] Verify ten HTTP access/CSRF/private-path/header checks, including cross-owner PDF and attachment denial.
- [x] Process the four pending PDF/notification jobs: queue empty, zero failed jobs.
- [x] Complete an independent read-only review of the scoped manifest, compatibility, and test changes: no actionable findings.
- [x] Verify all nine Chromium/Firefox/WebKit combinations at 375, 768, and 1280 pixels; all 27 checked pages return HTTP 200 without horizontal overflow, and each desktop browser completes request submission/list/details.
- [x] Download all three PDF forms through authenticated owner routes and inspect all four rendered pages, including the service attachment page; campus logos render with remote fetching disabled.
- [x] Complete the entire PHPUnit run: 278 tests, 1,680 assertions; zero failures, errors, skipped cases, or risky-test flags.
- [x] Complete all 66 requester/admin screen checks at 390, 768, and 1440 pixels: HTTP 200 at the intended route, no horizontal overflow, and no JavaScript page errors.
- [ ] Complete client acceptance on the actual installation.

## Dependency changes

| Package | Previous lock | New lock |
| --- | --- | --- |
| Laravel framework | 10.50.2 | 12.77.0 |
| Laravel Dompdf integration | 2.2.0 | 3.1.2 |
| Dompdf | 2.0.8 | 3.1.6 |
| Guzzle | 7.10.0 | 7.18.0 |
| Guzzle PSR-7 | 2.9.0 | 2.13.7 |
| Carbon | 2.73.0 | 3.15.2 |
| Symfony HTTP Foundation | 6.4.35 | 7.4.26 |
| PHPUnit | 10.5.63 | 11.5.58 |
| Collision | 7.12.0 | 8.9.6 |

Other necessary transitive updates are recorded in `composer.lock`. The root PHP requirement is now `^8.2`. Existing Sentry constraints were preserved. Composer advisory blocking is enabled; no platform checks or advisories were suppressed.

The upgrade follows the [Laravel 11](https://laravel.com/docs/11.x/upgrade) and [Laravel 12](https://laravel.com/docs/12.x/upgrade) upgrade guides. The existing application structure is retained rather than replaced by a new skeleton. The PDF configuration follows the [Dompdf integration release notes](https://github.com/barryvdh/laravel-dompdf/releases).

## Application and test compatibility

- `User::getPasswordAge()` explicitly keeps absolute, whole-day results under Carbon 3, including imported future timestamps.
- Admin average resolution time explicitly keeps the previous absolute, whole-minute calculation.
- PDF remote fetching, PHP, and JavaScript execution are disabled. The `data://` protocol is allowed for embedded campus logos. Local image access remains within the existing project chroot.
- The test harness forces array cache/session and mail configuration before boot, disables test Sentry transmission, and directs uploads, compiled views, fonts, sessions, and file cache into a test storage directory.
- A workflow unit test now uses the shared Laravel test lifecycle. Its former class-level bootstrap leaked handlers into following tests under PHPUnit 11; the reproduced 16 risky cases now pass cleanly.
- New regression cases reject array, integer, and boolean TokenGuard credentials without querying a user provider, while retaining valid string-token lookup. This directly checks the behavior associated with [GHSA-f9x3-7vq9-cph6](https://github.com/laravel/framework/security/advisories/GHSA-f9x3-7vq9-cph6).

## Verification evidence

Runtime: PHP 8.2.12, Composer 2.9.2, PHPUnit 11.5.58, and isolated MariaDB on `127.0.0.1:3307`. The suite uses `misereq_security_20261211`; browser fixtures use the separate `misereq_security_browser_20261211`. Both started from the supplied empty schema. Test storage is isolated from real uploads and backups. The browser server used loopback port 8017 and was stopped after its checks. Mail used the in-memory array transport, so these checks do not demonstrate real SMTP delivery.

Evidence is stored under `storage/app/`, with the prefix `dependency-security-20261211-`:

| Check | Evidence |
| --- | --- |
| Production audit before | `before.json` |
| Full audit before | `all-before.json` |
| Locked production audit after | `after-production.json` |
| Locked full audit after | `after-full.json` |
| Installed audit after | `after-installed.json` |
| Manifest validation and platform requirements | `validate.log`, `platform.log` |
| Verified install | `install-verified.log` |
| Focused regression | `focused.log`, `focused-junit.xml` |
| Handler-leak reproduction and corrected run | `handler-repro.log`, `handler-fixed.log` |
| Full regression | `full.log`, `full-junit.xml` |
| Requester browser journey | `e2e.log` |
| Admin pages and automated accessibility scan | `admin-browser-final.json` |
| Assignment, completion, feedback, incident, and maintenance | `workflows.json` |
| HTTP access, CSRF, private paths, and headers | `http.json` |
| Queued PDF and notification jobs | `queue.log` |
| Three browser engines and three viewport widths | `compatibility.json` |
| 66 requester/admin responsive page checks | `browser-review.json` |
| PDF endpoints, timings, and file signatures | `pdfs.json` |
| Rendered PDF pages | `service-preview.png`, `service-page2.png`, `incident-preview.png`, `maintenance-preview.png` |
| Scoped style check | `style-final.log` |

The initial full run was deliberately interrupted after reproducing the handler leak; it is preserved as `full-interrupted.log`. It is not counted as a completed suite. The first admin scan timed out while sharing the single-process PHP server. A subsequent fresh-browser attempt correctly required device verification. Only the synthetic administrator's trust records were reset, then the sequential final scan passed with a larger test timeout. These attempts are retained in the evidence.

The completed full run used the corrected test lifecycle and storage/cache setup from its start. JUnit independently records 278 cases, 1,680 assertions, zero errors, zero failures, and zero skipped cases. Dashboard queries remained 12 for both 1 and 21 request records; request-list queries remained 7. Screenshots were refreshed after image decoding so their campus logos are fully loaded. A scoped Pint check passed for `User.php`, `TestCase.php`, `FrameworkSecurityUpgradeTest.php`, and `ServiceRequestWorkflowStateTest.php`; the older project-wide style findings were not reformatted as part of this work.

PDF endpoint results: the cached service request returned in 1.33 seconds (2,008,220 bytes, two pages including its attachment summary); incident generation took 40.24 seconds (2,034,793 bytes, one page); maintenance generation took 47.05 seconds (2,013,101 bytes, one page). The queued service PDF took 43 seconds. These measurements used the local development machine during regression testing and are not deployment capacity measurements. The existing incident reporter email still runs beyond its cell, and Poppler still reports the Symbol display-font warning. No PDF layout or performance fix is claimed by this upgrade.

## Installation and handoff

Use the supplied lock file with `composer install`; do not use `composer update` as a client installation step. [The client manual](../manual.md) has been updated to Laravel 12 and retains the simple first-time setup and daily startup instructions.

During this Windows upgrade, Composer encountered an empty old vendor directory that could not initially be removed, followed by a stalled optimized classmap rebuild. A standard autoloader rebuild, verified locked install, and explicit package discovery succeeded. The project's optimized-autoloader preference is retained in `composer.json`; the currently verified autoloader uses normal PSR loading. Do not treat an interrupted Composer operation as a successful installation.

The exact previous manifests are retained privately at `storage/app/dependency-security-20261211/before-composer.json` and `before-composer.lock`. Original copies of the touched compatibility files are in its `before-source` directory. Do not distribute these developer artifacts, logs, or synthetic accounts to the client. Any rollback should restore a matching application/dependency release in a maintenance window, not mix old vendor files with the new lock.

## Remaining boundaries

Real SMTP delivery, HTTPS deployment, restart after reboot, and actual client devices still require acceptance. The earlier PDF typography/overflow and performance findings remain tracked in the [December 8 full-system report](FULL-SYSTEM-TEST-2026-12-08.md); they are separate from this dependency remediation. Automated axe scans also leave some contrast/table/ARIA items for human review.
