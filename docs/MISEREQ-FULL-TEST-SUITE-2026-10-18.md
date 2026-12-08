# MISEREQ full automated test-suite report — 2026-10-18

## Result

**PASS: 239 of 239 PHPUnit tests passed (100.00%), with 1,455 assertions and exit code 0.** The complete registered Unit and Feature suites finished in one uninterrupted run. This closes the earlier gap where only the corrected maintenance-status test had been rerun after the 237-test run's stale `pending` expectation.

The percentage is the **automated test-case pass rate**: `239 ÷ 239 × 100`. It is not a source-line coverage percentage, a percentage of every possible user action, or proof that the system has no bugs. Dependency security and live deployment checks have separate results below.

| Suite | Registered/executed | Passed | Failed/errors | Pass rate |
|---|---:|---:|---:|---:|
| Unit | 46 | 46 | 0 | **100.00%** |
| Feature/integration | 193 | 193 | 0 | **100.00%** |
| **Overall PHPUnit** | **239** | **239** | **0** | **100.00%** |

PHPUnit reported no skipped, incomplete, or risky tests in its final summary. Runtime was **36 minutes 21.344 seconds**, with reported peak memory of **282 MB**. No application source or test expectation was changed during this verification run.

## Verification checklist

- [x] **PASS — Full automated regression:** all 239 registered cases executed; exit code 0.
- [x] **PASS — Unit logic:** all 46 unit cases passed.
- [x] **PASS — Feature/integration:** all 193 cases covering requester and administrator behavior passed.
- [x] **PASS — PHP syntax:** 155 PHP files under `app`, `config`, and `routes` passed lint.
- [x] **PASS — Responsive source audit:** the existing static audit passed for seven shared/public interfaces.
- [x] **PASS — Composer metadata:** `composer validate --strict --no-check-publish` exited 0.
- [ ] **FAIL — Production dependency audit:** `composer audit --no-dev --format=json` exited 1, returning 44 advisory entries across 11 packages.
- [ ] **NOT RUN in this batch — Live browser end-to-end journeys, accessibility scanning, browser/device compatibility, and production load.** Earlier evidence remains dated evidence in the October 11 QA report.
- [ ] **NOT RUN — Human usability study, screen-reader testing, and physical phone/tablet acceptance.**

## What the suite exercised

Both administrator and requester behavior are included in the feature suite; several tests exercise their connection within the same case, so separate admin/user percentages would count overlapping evidence.

| Area | Passing evidence in the registered suite |
|---|---|
| Accounts and security controls | Authentication, administrator device verification, account lock policy, password changes, 2FA management, session revocation, role restrictions, and ownership boundaries. |
| Service requests | Creation DTOs/actions, control-number uniqueness and retry, request submission/approval, status/completion workflows, feedback, and attachment validation. |
| Incidents and maintenance | Requester/admin flows, maintenance entry links, initial `submitted` status and admin visibility, and incident/maintenance presentation. |
| Admin management | Settings integration, account security, user-directory pagination, record-list filters, pagination controls, and system operations. |
| Messaging and notifications | Conversation discovery, user/admin message round trips, attachment boundaries, notification navigation, individual read/delete actions, and cross-user denial. |
| PDFs and backup operations | Requested form logos, PDF cache behavior, valid/invalid backup archives, manual backup invocation with password confirmation, absence of scheduled backup creation, restore validation, freshness checks, and backup-verification reporting. |
| User interface and query behavior | Page-render assertions, notification/request pagination, account/preferences/drafts, UI regression assertions, and dashboard/request-list query scaling. |

The query-count test recorded **12 dashboard queries** with both 1 and 21 records, and **7 request-list queries** with both 1 and 21 records. This supports the tested query-scaling behavior; it does not measure production latency or concurrent load.

## Dependency audit: still open

| Returned severity | Advisory entries |
|---|---:|
| High | 12 |
| Medium | 25 |
| Low | 5 |
| Unspecified | 2 |
| **Total** | **44** |

The audit names `dompdf/dompdf`, `guzzlehttp/guzzle`, `guzzlehttp/psr7`, `laravel/framework`, `league/commonmark`, `league/flysystem`, `symfony/http-foundation`, `symfony/mailer`, `symfony/mime`, `symfony/polyfill-intl-idn`, and `symfony/routing`. Entries can overlap and do not establish 44 distinct exploitable application defects. They still require advisory-by-advisory triage and compatible dependency updates. No dependency was upgraded as part of this test-only request.

## Environment and limits

- Checkout: `C:\xampp_rescue\htdocs\mis-service-request`, based on Git revision `26dff9a` with existing uncommitted changes.
- Runtime: PHP 8.2.12 from `C:\xampp_rescue\php\php.exe`; PHPUnit 10.5.63; isolated MariaDB 10.4.32 on `127.0.0.1:3307`.
- Test database: `mis_service_request_testing_qa_20261011_current`. Tests did not run against the primary campus database.
- A separate `APP_CONFIG_CACHE` path prevented the run from using the live cached configuration. The test base class sets array cache/mail/sessions and a synchronous queue; some individual tests also fake external services or bypass selected middleware. Read the relevant test before treating it as live-service evidence.
- The main Apache HTTP port 80 and primary MySQL port 3306 were not accepting local connections at the final check. This batch therefore does not establish operational health or a live end-to-end result.
- Source-line coverage was not collected (`--no-coverage`). The historical 42.77% line figure in `coverage-history.md` is not a newly measured value.
- The static responsive audit is a source check; this batch did not re-run physical-device or browser viewport checks.

## Commands and preserved evidence

The full command ran with the isolated test environment described above:

```text
C:\xampp_rescue\php\php.exe vendor/bin/phpunit --no-coverage

239 / 239 (100%)
Time: 36:21.344, Memory: 282.00 MB
OK (239 tests, 1455 assertions)
EXIT_CODE=0
```

Additional executed checks:

```text
composer audit --no-dev --format=json
Exit code 1: 44 advisory entries, 11 production packages

composer validate --strict --no-check-publish
./composer.json is valid
Exit code 0

php tests/responsive/source-audit.php
Responsive source audit passed for 7 shared/public interfaces.
Exit code 0

php -l [each PHP file under app, config, routes]
155 checked, 0 syntax failures
```

Preserved local artifacts:

- [Complete PHPUnit output](../storage/app/qa-phpunit-full-20261018.log)
- [Registered test inventory](../storage/app/qa-test-inventory-20261018.xml)
- [Dependency-audit JSON](../storage/app/qa-composer-audit-20261018.json)

## Verdict

**The full automated regression is now clean.** The former “full suite not rerun” finding is resolved by this exit-0 run. Dependency advisories remain open, and live deployment, browser, load, and human acceptance checks are outside this result. Use this report together with [operations.md](operations.md), [the October 11 QA report](MISEREQ-FULL-QA-REPORT-2026-10-11.md), and [coverage-history.md](coverage-history.md) when deciding readiness.
