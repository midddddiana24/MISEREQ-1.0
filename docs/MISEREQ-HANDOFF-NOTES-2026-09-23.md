# MISEREQ Handoff Notes — Codex, September 23, 2026

## Purpose and current status

MISEREQ is West Visayas State University–Janiuay Campus's web-based MIS service portal. Requesters can register and secure an account, submit service requests with attachments, track progress, answer clarifications, respond to proposed visit schedules, exchange messages with MIS, and review related incident and preventive-maintenance records. Administrators can review and triage requests, assign technicians, request clarification, schedule visits, publish updates, change workflow status, and maintain the supporting operational records.

The main requester journey is working under normal use, and the corrected Apache load test completed without server errors or dropped connections. The system is suitable for continued controlled use, subject to the limitations and human validation steps below.

## Running and operating the system

The production baseline is Laravel 10 on PHP 8.1 or later, with Apache serving only the `public/` directory. Production must use `APP_ENV=production`, `APP_DEBUG=false`, HTTPS, and shared database-backed cache, queue, and session storage.

The normal deployment sequence is:

```powershell
php artisan migrate --force
php artisan config:clear
php artisan config:cache
php artisan optimize
php artisan queue:work database --tries=3 --timeout=120
```

On the current Windows/XAMPP host, use `C:\xampp_new\php\php.exe` for scheduled and deployment commands. The Windows task `WVSU MIS Laravel Scheduler` invokes Laravel's scheduler every minute. MySQL, Apache, the queue worker, and the scheduler must all be running.

After every `.env` or configuration change, rebuild Laravel's configuration cache, confirm the cached `app.key` is non-empty without printing it, fully stop and restart Apache, restart queue workers, and run a short authenticated smoke test. A graceful Apache reload is insufficient because an old worker can retain stale configuration. Keep PCOV and other coverage extensions out of Apache; enable them only for CLI test runs.

Use `GET /health` as the quickest operational check. It verifies the database, cache, private storage, and backup freshness. Review `storage/logs/laravel.log`, `storage/logs/scheduler.log`, failed queue jobs, and the backup folder when investigating a degraded response. Detailed deployment, backup, restore, privacy, Sentry, and high-availability instructions are in the operations guide linked below.

## What has been tested and verified

### Core workflow

A real Chromium session completed registration, signed email verification through the test seam, login, service-request submission with a PDF attachment, dashboard and request-history checks, request details, messaging, and logout. Automated system scenarios also completed the continuous submit, track, view-details, and message workflow.

The full automated suite currently contains **186 tests and 928 assertions**. Measured application line coverage is **42.77% (2,669 of 6,241 lines)**. Coverage is strongest around the requester workflows, policies, password and 2FA management, session isolation, request creation, and the routes that were previously identified as blind. This percentage describes executed code; it is not a claim that every route or business case is completely covered.

### Security

Focused black-box checks used two real user sessions and confirmed that one requester could not access another requester's request, edit page, PDF, attachment, conversation, or notification data. Regular users were denied access to tested admin routes. CSRF-less writes were rejected, mass-assignment attempts did not change ownership or roles, injected markup was rendered as text, a disguised PHP upload was rejected, and login and submission throttles reached HTTP 429 as expected.

Password, 2FA, recovery-code, and session-management tests cover successful actions, incorrect passwords and authenticator codes, guest access, incomplete 2FA sessions, and manipulated user or session identifiers. Password changes preserve the current session and revoke the user's other sessions. Password changes and resets, 2FA disablement, and new-device events send mandatory security email even when optional notification preferences are disabled.

These results provide good evidence for the tested controls, but they are not a penetration-test certification.

### Concurrency and reliability

The final Apache load test ran **15 concurrent virtual users for approximately two minutes and completed 1,752 requests**. All 15 service-request submissions succeeded, no duplicate control numbers were created, the queue drained, and the failed-job count did not increase. Dashboard and request-list traffic had **0% errors, zero HTTP 5xx responses, zero connection failures, and zero timeouts**.

That clean result followed two operational fixes: Laravel configuration was cached with a stable `APP_KEY`, and PCOV was removed from the Apache runtime after it was found to crash a Windows Apache child. Binary PDF output was also moved to the file cache. Keep those deployment constraints in place.

### Accessibility and usability automation

Axe was run against login, registration, eleven authenticated pages, and a real request-details page. All **14 pages reported zero violations and zero `aria-prohibited-attr` findings** after the shared-header and department-field fixes. The department field now uses one labelled native select instead of an ambiguous combobox/listbox pattern.

Automated checks cannot decide every visual or screen-reader issue. Gradient-backed text was visually reviewed in the latest desktop and mobile captures and appeared readable, while axe continued to classify some gradient contrast as indeterminate because it could not calculate the effective background.

### Performance

The two oversized shared-header logos were resized and converted to WebP with PNG fallbacks. The WVSU image dropped from 451,180 bytes to a 13,404-byte WebP, and the Bagong Pilipinas image dropped from 313,560 bytes to a 4,968-byte WebP. A cold request-details page fell from **887,926 bytes to 142,170 bytes**, an approximately 84% reduction.

Query counts remained stable when test data grew from one to 21 records: the dashboard used 12 queries and the request list used seven. In the final concurrent test, dashboard and request-list p95 response times were approximately 959 ms and 961 ms respectively on the local environment. Treat those figures as regression evidence rather than a production capacity guarantee.

## Known limitations

### Documented security debt

The installed Laravel 10 line is affected by `PKSA-mdq4-51ck-6kdq`, a CRLF-injection issue in Laravel's default email validation rule. Laravel 10 has no patch for this advisory; remediation requires the separately planned upgrade to Laravel 11 or later.

The current review found that user input is not passed directly into outgoing email headers: subjects are server-generated or stored notification subjects, and recipient or support addresses are validated before use. These are compensating controls, not a permanent resolution. Keep the item open until the framework upgrade is completed.

### Known product gaps

- Administrators cannot delete an individual service-request attachment for moderation. They can archive the whole request, but there is no separate admin attachment-removal action. If the capability is added, it should record the administrator's identity, reason, and timestamp instead of reusing the owner-only deletion path.
- Administrators cannot accept a proposed visit time on a requester's behalf. The requester must personally confirm it. This is believed to be intentional because an administrator should not commit a requester to a time they cannot attend. Revisit it as a product decision if campus operations require an audited on-behalf workflow.

### Operational notes

This host is a laptop that can sleep through the normal 02:00 backup window. The application mitigates that constraint by checking every 15 minutes after the machine wakes and creating one backup if the latest scheduled window is uncovered. That catch-up mechanism has worked in practice: valid archives containing `manifest.json` and a non-empty database dump were produced on September 22 and September 23, and `/health` returned healthy after the latest archive.

The separate `MISEREQ Daily Backup Verification` task is not yet a reliable alerting channel. Its September 22 run started automatically through Windows `StartWhenAvailable`, but it ran before the catch-up archive existed and reported failure. It then missed the September 23 verification run, even though the backup catch-up later succeeded. The underlying backup recovery is working; the independent verification/notification mechanism does not always report at the intended time.

Until that alerting issue is resolved, the administrator should periodically:

- Open `storage/app/backups` and confirm that a recent `mis-backup-*.zip` exists.
- Open `/health` and confirm HTTP 200 with `backup_freshness: true`.
- Review `storage/logs/scheduler.log` when a new archive is missing.

Keep the computer awake and preferably connected to power during unattended operation. Configure MySQL to start automatically, keep the scheduler task enabled, copy backups to encrypted off-site storage, and test a restore on a separate database at least quarterly.

## Recommended human validation

These checks require direct human observation and should be treated as the next acceptance activities:

1. **Cross-browser and physical-device pass.** Complete the primary requester workflow in current Chrome, Edge, Firefox, and Safari where available. Repeat it on a physical phone and tablet, including opening the on-screen keyboard on login, registration, and request forms. Confirm that layouts fit without horizontal scrolling and that controls remain reachable.
2. **Screen-reader and keyboard pass.** Use NVDA on Windows or VoiceOver on Apple devices to complete registration, request submission, status tracking, schedule response, and messaging. Check names, roles, state announcements, validation messages, focus order, modal/menu behavior, and visible focus. Include a human check of text over gradients.
3. **First-time-user study.** Ask at least one person unfamiliar with MISEREQ to register and submit a realistic request without coaching. Observe whether submission success is obvious, required fields are understandable, department selection is clear, and notifications create confidence about what happens next.

Record browser/device versions, issues found, screenshots where helpful, and the final acceptance decision. These activities complement the automated suite rather than repeating it.

## Detailed references

- [Operations guide](./operations.md) — deployment, configuration caching, Windows scheduling, backup and restore, privacy, Sentry, Redis, and high availability.
- [User-side QA report — September 21, 2026](./USER-SIDE-QA-REPORT-2026-09-21.md) — executed security, load, system, E2E, compatibility, accessibility, performance, and route-level evidence.
- [Coverage history](./coverage-history.md) — test-count and line-coverage progression.
- [Windows scheduler setup](./WINDOWS-SCHEDULER-SETUP.md) — installation and verification of the Laravel scheduler task on the current host.

For routine administration, start with `/health`, then consult the operations guide for the relevant subsystem. Preserve this handoff with the project documentation and update it when the backup-verification alerting issue or either product decision changes.
