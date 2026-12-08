# MISEREQ full-system QA report — 2026-10-11

## Verdict and scoring

**Follow-up — 2026-10-18:** the full automated suite has now been rerun successfully: **239/239 tests (100.00%), 1,455 assertions, exit code 0**. This supersedes this report's historical “no second full-suite exit-0 result” finding. The separate dependency audit still fails. See [the October 18 test-suite report](MISEREQ-FULL-TEST-SUITE-2026-10-18.md) for the new evidence and scope; the results below remain the October 11 snapshot.

**Not ready for an unqualified release sign-off.** Core requester and administrator journeys worked in the isolated QA environment, and the exercised authorization boundaries held. The running Apache application returned HTTP 500 at its health URL because its PHP runtime lacks `ZipArchive`; the latest operational archive is about **203.5 hours old** against a 36-hour freshness rule. `composer audit --no-dev` also exited 1 with advisories. These are current operational and dependency findings, not failures inferred from the older October 2 report.

This was a broad representative pass, not a happy-path/invalid-input/ownership assertion for every one of the 181 registered routes. The simulated viewports do not substitute for physical-device checks.

The percentages below are **planned QA categories marked fully PASS**, not line coverage, route coverage, defect probability, or a claim of 100% reliability. Each side has 16 equally weighted categories. PARTIAL and NOT RUN count as unverified, and FAIL counts as zero. A full regression command exited 1 because one test still expected the old maintenance status; that test was corrected and its focused file passed, but the complete suite has not been rerun to exit 0.

| Side | PASS | PARTIAL | FAIL | NOT RUN | Fully passed / planned |
|---|---:|---:|---:|---:|---:|
| Admin | 8 | 5 | 2 | 1 | **8/16 = 50.0%** |
| User | 9 | 4 | 2 | 1 | **9/16 = 56.3%** |
| Combined | 17 | 9 | 4 | 2 | **17/32 = 53.1%** |

| QA category | Admin | User | What was actually verified |
|---|---|---|---|
| Unit | ✅ PASS | ✅ PASS | 46 unit cases were included in the 237-case run; its only failure was a feature-test expectation. |
| Integration | ◑ PARTIAL | ◑ PARTIAL | Broad database-backed feature coverage ran; one stale feature expectation made the overall run exit 1. |
| Security controls | ✅ PASS | ✅ PASS | Route middleware, feature tests, and live guest/role/owner/CSRF probes passed. |
| Dependency security | ❌ FAIL | ❌ FAIL | Composer audit exited 1: 43 returned advisory entries across 11 production packages. Entries can describe overlapping advisories. |
| Performance | ◑ PARTIAL | ◑ PARTIAL | User page timings and query scaling measured locally; admin latency and production baseline were not measured. A 4000×4000 logo adds about 2.17 MB on a cold user page. |
| Load | ◑ PARTIAL | ◑ PARTIAL | Isolated 15-user read smoke ran, but on PHP's single-thread development server, not Apache. Admin sustained load and production-like load remain unverified. |
| Black-box | ✅ PASS | ✅ PASS | Real browser/admin navigation, user submission and messaging, admin assignment, and HTTP denial probes. |
| White-box | ✅ PASS | ✅ PASS | 267 PHP files passed syntax; 181 routes inventoried; all 84 `admin/*` routes list `AdminMiddleware`; Blade compiled. |
| Human user testing | ⏳ NOT RUN | ⏳ NOT RUN | No first-time-user study or staff usability session was conducted. |
| Automated UI/UX | ✅ PASS | ✅ PASS | Readability/layout and controls checked in browser viewports; this is not human usability validation. |
| End to end | ✅ PASS | ✅ PASS | Admin assigned technician and moved an isolated request to Processing; user registered, verified via signed test URL, attached a PDF, submitted, tracked, messaged, and logged out. |
| Compatibility | ◑ PARTIAL | ✅ PASS | Admin checked in Chromium only. User Chromium, Firefox, and WebKit completed 375/768/1280 px checks; Firefox desktop submission passed on rerun after an initial navigation timeout. |
| Regression | ◑ PARTIAL | ◑ PARTIAL | Full run: **236/237 tests passed**, 1,442 assertions, exit 1. Corrected stale status expectation: focused file **3/3 passed**, 21 assertions, exit 0. No second full-suite exit-0 result. |
| Phone/tablet/desktop responsiveness | ✅ PASS | ✅ PASS | 21 admin and 24 user page/viewport combinations returned 200 with no document-level horizontal overflow after the admin grid fix. These were simulated viewports. |
| Automated accessibility | ✅ PASS | ✅ PASS | Axe: 0 violations on 9 admin and 14 public/user pages. Contrast and ARIA incomplete items still need manual review. |
| Operational health | ❌ FAIL | ❌ FAIL | Apache health URL returned 500; isolated QA `/health` returned 503 for stale backup. |

## Executed evidence

- **PHP regression:** [raw full-suite output](../storage/app/qa-full-suite-20261011.txt) — 237 tests (46 unit, 191 feature), 1,442 assertions, one feature failure. The failing assertion expected `pending` for a newly submitted maintenance checklist, while the current controller intentionally persists `submitted`. The expectation was updated; [focused rerun](../storage/app/qa-maintenance-rerun-20261011.txt) passed 3 tests / 21 assertions. This is a corrected test mismatch, not evidence that the submitted maintenance record was lost.
- **Static/white-box:** 267 PHP source/test files passed `php -l`; `php artisan view:cache`, the responsive source audit, and `git diff --check` passed. [Route inventory](../storage/app/qa-routes-20261011.json) contains 181 routes: 84 admin and 97 other. Middleware registration is a wiring check, not proof of every object's authorization.
- **User end to end:** [Chromium output](../storage/app/qa-user-e2e-20261011.txt) records registration, signed verification, PDF attachment submission, visible request detail and message, and logout. The signed verification URL substitutes for a real inbox delivery.
- **Admin end to end:** [browser result](../storage/app/qa-admin-e2e-20261011.json) showed Processing after assignment, with no page error; isolated DB confirmed request 116 had `status=processing` and technician 1. No flash success message appeared in this QA session, so feedback after that action still deserves a human check.
- **Live black-box security:** [HTTP probe output](../storage/app/qa-security-smoke-20261011.json): guest dashboard 302; regular user admin dashboard 403; another user's request and PDF 403; CSRF-less message POST 419. The feature suite supplies additional validation, 2FA, session, and ownership cases; this small HTTP probe is not a penetration test.
- **Accessibility:** [admin axe scan](../storage/app/qa-admin-browser-20261011.json) returned HTTP 200 and 0 violations on 9 pages. [User axe scan](../storage/app/qa-user-a11y-20261011.json) returned 0 violations on 14 pages. Four admin pages had `aria-prohibited-attr` incomplete items; color contrast was incomplete on all nine admin pages and six user/public pages. Incomplete means axe could not decide, not that the text was proven accessible.
- **Responsiveness and compatibility:** [admin scan](../storage/app/qa-admin-responsive-20261011.json) passed 7 pages at 390, 768, and 1440 px after a shared grid-width fix. [User scan](../storage/app/qa-user-ui-20261011.json) passed 8 pages at phone, tablet, and desktop widths after its expected incident/maintenance card count was updated from four to five. [Initial cross-engine run](../storage/app/qa-user-compat-20261011.json) had 8/9 successful combinations; Firefox persisted its desktop request but timed out awaiting navigation under concurrent QA activity. [Firefox rerun](../storage/app/qa-user-firefox-rerun-20261011.json) passed all three widths, including desktop submit/list/detail. No physical device or OS/browser-version matrix was used.
- **Performance:** [12-route browser profile](../storage/app/qa-user-performance-20261011.json) returned all 200; local wall time was about 2.02–3.11 s and maximum TTFB about 1.07 s. Query profiling during the feature suite stayed at 12 dashboard queries for both 1 and 21 records, and 7 request-list queries for both sizes. The shared `public/images/wvsu-logo.png` is **4000×4000, 2,168,226 bytes** and was transferred at about **2,168,526 bytes** although the shared public header renders it at 108×108. The logo should be resized/compressed for browser use while retaining the full source for PDFs if required.
- **Load:** [isolated read smoke](../storage/app/qa-read-load-20261011.json) used 15 virtual users for a 30-second target and completed 54 dashboard/list GETs over 41.53 s with 0 HTTP 5xx and 0 connection failures. p95 was 11.85 s for dashboard and 11.73 s for requests. The PHP development server serialized work; these numbers do **not** establish Apache throughput. A production-like Apache run was unsafe while its health endpoint returned 500.
- **Dependencies:** [Composer audit output](../storage/app/qa-composer-audit-20261011.json) returned exit 1 with 43 advisory entries across 11 production packages, including 12 high-severity entries as reported by Composer. Entries may overlap; triage by installed version and reachable code path before prioritizing upgrades. The already documented Laravel 10 CRLF issue remains part of this debt.

## Findings and changes during this QA pass

1. **Operational blocker — Apache health 500 and missing ZIP support.** The live Apache app path `/mis-service-request/public/health` returned 500; `laravel.log` recorded `Class "ZipArchive" not found` in `BackupArchiveValidator.php`. `C:\xampp_rescue\php\php.ini` has `;extension=zip`, and that CLI lists no ZIP extension, while the `C:\xampp_new\php` CLI used by QA does list ZIP. Confirm Apache's loaded `php.ini`, enable `zip` there, fully restart Apache, and recheck health and backup commands. This QA pass did not alter or restart the live Apache service.
2. **Operational blocker — backup freshness.** The latest file found under `storage/app/backups` was `mis-backup-20261003-074600.zip`, about 203.5 hours old at inspection; its validity was **not** established here. The isolated health response was `backup_freshness=false` with database/cache/storage true and HTTP 503. Primary MariaDB answered `mysqladmin ping` on port 3306, so the October 2 report's “primary DB down” finding is stale; backup and Apache runtime problems remain. Verify a new archive and a tested restore before release.
3. **Security blocker — dependency advisories.** Review [the audit details](../storage/app/qa-composer-audit-20261011.json), update compatible production dependencies, and rerun the audit and regression suite. Do not interpret the raw 43-entry count as 43 distinct exploitable defects.
4. **Performance issue — oversized browser logo.** A 2.17 MB 4000×4000 image is used at small header size. Supply a correctly sized browser asset and remeasure cold transfer.
5. **Fixed here — admin phone overflow.** Incident and maintenance lists expanded to 531 px in a 390 px viewport because the shared content grid let a table's minimum width size the page. The grid now constrains its column, leaving the table to scroll inside its own wrapper; the 21-case admin viewport rerun passed. The shared filter grid also constrains long select labels.
6. **Fixed here — stale QA expectations.** The maintenance test now expects the intentional `submitted` status, and the user UI script expects five incident/maintenance summary cards. Both targeted reruns passed. The initial full-suite exit code remains recorded, because no second full-suite pass was run.

## Recommended next verification

- Resolve ZIP support and the stale backup, then require `/health = 200` on the actual Apache URL. Re-run a **15-VU, 2-minute authenticated Apache load test** for user and admin reads and key writes, requiring zero 5xx and connection failures.
- Re-run the full 237-test PHP suite to obtain an exit-0 regression artifact after the corrected maintenance expectation. No current source-line coverage percentage was measured; [coverage-history.md](coverage-history.md) is historical.
- Triage the Composer audit and rerun it after dependency updates.
- Perform physical phone/tablet and current Chrome/Firefox/Edge/Safari checks, NVDA/VoiceOver checks, and a short first-time-user study. Manually verify gradient contrast, the admin ARIA incomplete findings, and success feedback after administrator actions.

See [operations.md](operations.md) for deployment/backup procedure and [the October 2 QA report](MISEREQ-QA-REPORT-2026-10-02.md) for historical context. This report uses fresh October 11 evidence and does not carry forward old percentages.

