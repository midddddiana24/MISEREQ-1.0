# MISEREQ full-system testing — December 8, 2026

## Result

**December 11 follow-up:** the eight-character password policy and live registration feedback have separate [verification notes and a completed checklist](PASSWORD-POLICY-2026-12-11.md). The results below describe the December 8 system run and have not been relabeled as a new full-suite pass.

**December 11 dependency follow-up:** the [dependency security upgrade report](DEPENDENCY-SECURITY-2026-12-11.md) records the move to Laravel 12/Dompdf 3 and clean production, development-inclusive, and installed Composer audits. The corrected full suite passed **278 tests, 1,680 assertions**, with zero failures, errors, skipped cases, or risky-test flags, in 45 minutes 34.553 seconds. All nine browser/viewport combinations and all 66 responsive checks also passed. The dated December 8 results and outstanding PDF findings below remain historical evidence.

Testing completed. The full PHPUnit run executed 244 cases: **239 passed, 5 failed**, with 1,528 assertions, in 40 minutes 55 seconds. The five failures were in registration/login checks under an inherited file-cache setup. A corrected-cache rerun of both affected classes passed **14/14 tests, 174 assertions**. The full 244-case suite was not repeated after that environment correction, so this report does not claim a green full-suite run.

Browser workflows, compatibility, responsive checks, queue/scheduler execution, and isolated recovery checks passed within the tested scope. The December 8 run identified dependency advisories and PDF layout/performance findings requiring follow-up. Dependency remediation is now recorded in the December 11 report linked above; the PDF findings remain open. This report is not a client-server deployment certificate.

## Full-system testing checklist

Checked boxes record completed checks on the developer's test environment. Unchecked boxes are outstanding fixes or client acceptance tasks. A completed test run does not mean every test passed.

### Completed checks

- [x] Import the empty schema into a separate test database and verify migration status.
- [x] Execute all 244 automated cases and record the actual result: 239 passed, 5 failed.
- [x] Rerun the affected registration/authentication classes with the correct cache setup: 14 tests passed.
- [x] Test registration, verification routing, sign-in, request submission with an attachment, messaging, and logout in the browser.
- [x] Test administrator assignment, work completion, and requester confirmation/feedback.
- [x] Submit an incident report and a maintenance checklist and open their saved details.
- [x] Check the nine administrator pages for successful responses.
- [x] Run the nine Chromium/Firefox/WebKit and viewport combinations.
- [x] Run 66 responsive screen checks for overflow and JavaScript exceptions.
- [x] Run automated accessibility checks and record items requiring human review.
- [x] Check requester/admin access restrictions, cross-owner access, CSRF rejection, private paths, and security headers.
- [x] Run the bounded load check: 24 successful authenticated reads from four concurrent clients.
- [x] Confirm query counts remain stable when request records increase from 1 to 21.
- [x] Process a queued PDF job and verify the scheduler heartbeat.
- [x] Generate and visually inspect service-request, incident, and maintenance PDFs; record the defects found.
- [x] Create and restore database/full backups in separate test targets and compare restored file hashes.
- [x] Run Composer validation, the dependency audit, and the code-style check; record their actual results.
- [x] Save the evidence, screenshots, and client startup documentation.

### Outstanding fixes and verification

- [x] Review and remediate the dependency advisories; the December 11 refresh found 94 production entries across 13 packages and the upgraded locked/installed audits report zero. See the [follow-up report](DEPENDENCY-SECURITY-2026-12-11.md).
- [x] Configure the automated test cache before Laravel boots and rerun the entire suite successfully: December 11 run, 278 tests and 1,680 assertions passed. The original 244-case result below remains unchanged.
- [ ] Correct the upload-rollback test fixture and assert that the intended attachment-row failure is reached.
- [ ] Fix the incident PDF's overflowing reporter email.
- [ ] Fix the service-request PDF's missing check-mark symbol and investigate the Symbol-font rendering warning.
- [ ] Reinspect all three PDF forms after the layout/font fixes.
- [ ] Improve PDF generation time/file size and measure again on deployment hardware.
- [ ] Make long selected registration office names fully readable.
- [ ] Complete human review of the outstanding contrast, ARIA, and table accessibility items.
- [ ] Resolve the code-style failures reported in 32 files and rerun Pint.
- [ ] Verify the deployed queue retry interval exceeds the PDF job timeout.
- [x] Isolate uploads, compiled views, fonts, sessions, file cache, and backup paths before/during test application startup; verified in the December 11 full run.

### Client acceptance still required

- [ ] Verify installation and daily startup on the client's actual computer/server.
- [ ] Confirm real verification, password-reset, and notification email delivery.
- [ ] Test the client's physical phones/tablets, supported browsers, and keyboard/screen-reader workflows.
- [ ] Verify campus-network HTTPS and the web server's `public` document root.
- [ ] Confirm background workers and housekeeping resume after a reboot.
- [ ] Create a client-environment backup and test its recovery in a separate installation.
- [ ] Remeasure performance on the intended hosting setup with a representative workload.
- [ ] Review remaining findings with the client and record deployment acceptance.

## Isolation and method

- Local Windows/PHP 8.2.12 and MariaDB 10.4.32; loopback-only HTTP at `127.0.0.1:8017` and MariaDB at port 3307.
- Used the existing isolated MariaDB data directory under `storage/app/qa-isolated-mariadb-20261002`. The production database/server was not used.
- Imported the packaged empty SQL schema into new databases: `misereq_browser_20261208`, `misereq_fullsuite_20261208`, `misereq_restore_20261208`, and `misereq_recovery_20261208`.
- Browser tests use synthetic accounts with QA storage under `storage/app/full-system-qa-20261208`. The clean automated suite uses `storage/app/full-system-suite-20261208`. A bootstrap-order limitation initially resolved the browser upload disk to the normal `storage/app/secure` path despite the QA storage override. The one browser-created attachment has a random filename recorded in the QA database; it was copied into isolated backup storage, and its restored hash was checked. No existing campus file was overwritten. This limitation is accounted for rather than claiming complete filesystem isolation from the initial override alone.
- Email uses the array transport. No real inbox delivery is claimed. Test credentials, sessions, database dumps, and traces are local test artifacts, not client handoff material.
- An initial suite run against the old QA database was stopped after confirming it contained 13 pre-existing synthetic users. Tests that use global record counts produced misleading failures. The fresh-database run is the authoritative result.

## Checks and evidence

| Check | Observed result | Evidence under `storage/app/` |
| --- | --- | --- |
| Full PHPUnit suite | 244 cases: 239 passed, 5 failed; 1,528 assertions; 40:55 runtime. Zero test errors/skips | `full-system-20261208-clean-phpunit.log`, `full-system-20261208-clean-junit.xml` |
| Corrected-cache focused rerun | Both affected classes passed: 14 tests, 174 assertions | `full-system-20261208-correct-cache-rerun.log`, `full-system-20261208-focused-junit.xml` |
| Schema import/startup | Imported successfully; 67 migration rows; zero initial accounts; all packaged migrations show Ran | Supplied schema and `artisan migrate:status` |
| Requester browser journey | Passed registration, signed verification routing, request/attachment submission, details, messaging, and logout | `full-system-20261208-e2e.log` |
| Admin pages | All 9 pages HTTP 200; no confirmed axe violations; manual-review items remain | `full-system-20261208-admin-browser.json` |
| Cross-browser | All 9 combinations passed: Chromium, Firefox, WebKit at 375/768/1280 widths. Each desktop engine passed submit/list/details | `full-system-20261208-compatibility-rerun.json` |
| Responsive pages | All 66 checks passed: 12 requester and 10 admin screens at 1440/768/390 widths; no horizontal page overflow or JavaScript exceptions | `full-system-20261208-browser-review.json` |
| Requester accessibility | 13 pages; zero confirmed automated violations, six rule/page items requiring manual review | `full-system-20261208-accessibility-rerun.json` |
| Browser lifecycle | Passed assign/start, work completion, requester resolution feedback, incident submission, and maintenance submission. Database confirms request closed with rating 5 | `full-system-20261208-workflows.json` |
| HTTP security checks | Denied requester access to admin and another request; missing CSRF rejected; `.env` and private-file direct paths not served; headers present | `full-system-20261208-http-security.json` |
| Bounded concurrency/load | 4 concurrent clients, 24 authenticated reads, 24 HTTP 200 responses; 15.52 seconds total, p50 2,487.15 ms, p95 2,954.33 ms. Correct cross-owner PDF route returned 403 | `full-system-20261208-load.json` |
| Database query scaling | Increasing from 1 to 21 request records kept dashboard queries at 12 and request-list queries at 7 | `PERF_QUERY_COUNTS` in `full-system-20261208-clean-phpunit.log` |
| Real queue/PDF and scheduler | Queued job processed; queue emptied; valid PDF generated (2,008,030 bytes); scheduler heartbeat written | `full-system-20261208-runtime.json` |
| PDF exports and visual inspection | All three endpoints returned HTTP 200 and valid PDF signatures. Each renders as one A4 page. Incident email overflow and a service-form glyph issue are recorded below | `full-system-20261208-pdfs.json`, `full-system-*-preview.png` |
| Database backup/recovery | Verified database archive created and restored into a separate database; restored test records observed | `full-system-20261208-backup.log`, `full-system-20261208-restore.log` |
| Full backup/recovery | Verified archive restored database, the browser attachment, and secure/private marker files into separate storage. All three restored SHA-256 hashes match originals | `full-system-20261208-attachment-backup.log`, `full-system-20261208-attachment-restore.log`, `full-system-20261208-recovery-files.json` |
| Composer manifest | `composer validate --strict` passed | `full-system-20261208-composer-validate.log` |
| Production dependency audit | Failed: 77 advisory entries across 12 packages; see findings below | `full-system-20261208-audit.json` |
| Code style | Pint check failed for 32 existing files. No automatic reformatting performed | `full-system-20261208-style.json` |
| Client documentation | New step-by-step manual; old manual/start page point to it; all local Markdown links resolve | `manual.md`, `CLIENT-MANUAL.md`, `START-HERE.md` |

The first browser pass ran alongside other checks with synchronous PDF work and hit navigation timeouts. Repeated compatibility/accessibility checks after moving to the queue-worker setup passed. The rerun artifacts above are authoritative; initial artifacts are retained for diagnosis.

## Findings requiring follow-up

### Test invocation cache mismatch

The browser environment helper set `CACHE_DRIVER=file`; that value was inadvertently inherited by the clean full-suite invocation and took precedence over the non-forced PHPUnit environment default. Laravel resolves the rate limiter during provider boot. Changing `cache.default` to `array` later in `tests/TestCase.php` leaves the already-resolved limiter using `FileStore`, as confirmed by `full-system-20261208-cache-diagnostic.json`.

The full-run failures were the password-boundary registration case, remember-me login, administrator 2FA continuation, invalid-office rejection, and selected-office retention. Failures showed missing expected validation errors, unexpected base-URL redirects, and an explicit HTTP 429 in selected-office retention. They occurred under the persistent limiter setup; the focused rerun with `CACHE_DRIVER=array`, `SESSION_DRIVER=array`, and `MAIL_MAILER=array` set before boot passed all 14 cases in `AuthenticationAndSecurityTest` and `RegistrationOfficesTest`.

Use those test-specific environment values before Laravel boots on future full runs. The original failures remain in the report and raw JUnit output; the full run has not been relabeled as passing. This was a test-invocation issue identified during this task, not evidence that the five corresponding production workflows all fail.

### Production dependency advisories — historical finding

**Resolved in the December 11 dependency follow-up:** the finding below describes the original December 8 lock. Current audit results are recorded in the [upgrade report](DEPENDENCY-SECURITY-2026-12-11.md).

`composer audit --locked --no-dev --format=json` reports 77 entries across 12 production packages: 1 critical, 15 high, 44 medium, 9 low, and 8 without a supplied severity. Affected packages include Laravel, Dompdf, Guzzle, CommonMark, Flysystem, and Symfony components. This is a dependency audit result; exploitability of every advisory through this application's routes was not established.

The audited lock file contains Laravel 10.50.2 and Dompdf 2.0.8.

The critical entry concerns Laravel TokenGuard non-string API credentials: [GHSA-f9x3-7vq9-cph6](https://github.com/advisories/GHSA-f9x3-7vq9-cph6). This prompted dependency remediation and regression/security checks in the December 11 follow-up. No package versions or lock files were changed during the original December 8 testing task.

### Long office selections are clipped

The native registration select contains the complete names/codes and passes selection checks, but its closed control clips long values at desktop and phone widths. Add a wrapping selected-office summary or another accessible presentation in a separate UI fix. This testing task does not change the approved registration implementation.

### Printed-form layout issues

The incident PDF's reporter email (`blackbox.requester@example.com` in the synthetic fixture) extends past its right-hand table border. The service-request PDF displays a question mark in the major-repair marking instruction. Poppler also reports `No display font for 'Symbol'` while rendering all three forms. The files open and fit on one A4 page, but email wrapping and symbol rendering need correction before relying on the printed forms. Preview artifacts show the observed output; these issues were not silently changed during testing.

### Accessibility manual review

Automated axe checks found no confirmed violations on the audited pages. Incomplete contrast/ARIA/table checks still require human review. Automated results do not establish WCAG compliance or screen-reader acceptance.

### Test coverage weakness

`CreateServiceRequestActionTest::test_attachment_row_failure_rolls_back_request_and_status_history` catches any exception. In this run the unauthenticated upload audit fails because `file_upload_logs.user_id` is null, before the intended forced attachment-row failure. The test therefore does not prove its named failure point. Authenticate its fixture and assert the intended exception in a follow-up test-quality change.

### Queue timeout configuration

The PDF job declares a 120-second timeout while the database queue defaults to a 90-second retry interval. The client guide explicitly sets `DB_QUEUE_RETRY_AFTER=180` and uses `--timeout=120`. Existing installations should review the actual configuration; merely changing the worker's timeout does not override the PDF job's declared timeout.

### PDF generation performance

The three exported one-page forms are approximately 2 MB each. Queue-worker output during this run recorded PDF jobs taking 37–43 seconds on the shared test machine. The university logo source is 4,000 pixels wide. Optimize document image/font handling and remeasure on deployment hardware; this observation identifies a performance concern, not a production capacity estimate. Tests that create records through the PDF observer account for much of the suite's runtime.

## Client handoff and remaining acceptance

- [Client manual](../manual.md): first-time setup, daily startup, shutdown, requester/admin steps, backup, troubleshooting.
- Actual client-computer setup, physical phones, real SMTP delivery, campus-network HTTPS, and unattended reboot recovery require client-environment verification.
- The bounded local load check is not a production capacity benchmark: the Windows PHP development server serializes HTTP work and shares resources with this test run.
- No claim of zero bugs, complete accessibility, or production readiness is made from test-case pass rates.
- Temporary browser/queue processes and the isolated database server were stopped after testing. The known browser-uploaded synthetic file was hash-checked and removed from the normal upload directory; its QA backup/recovery copies remain for evidence. No existing campus file was overwritten.

## Screenshots

- [Requester desktop](../storage/app/full-system-requester-1440--dashboard.png)
- [Requester phone](../storage/app/full-system-requester-390--dashboard.png)
- [Admin desktop](../storage/app/full-system-admin-1440--admin-dashboard.png)
- [Admin phone](../storage/app/full-system-admin-390--admin-dashboard.png)
- [Closed request and feedback](../storage/app/full-system-closed-request.png)
- [Submitted maintenance checklist](../storage/app/full-system-maintenance-submitted.png)
- [Service-request PDF preview](../storage/app/full-system-service-request-preview.png)
- [Incident PDF preview](../storage/app/full-system-incident-preview.png)
- [Maintenance PDF preview](../storage/app/full-system-maintenance-preview.png)
