# Campus Offices Implementation Plan

> **For agentic workers:** Execute inline using executing-plans, task by task.

**Goal:** Offer all 34 campus offices during registration and validate the submitted office.

**Architecture:** `config/campus_offices.php` maps codes to full names. Blade renders names with codes; the active registration controller validates against names. Existing string storage and downstream consumers stay intact.

**Tech Stack:** Laravel, PHP, Blade, PHPUnit.

**Spec:** `docs/superpowers/specs/2026-12-08-campus-offices-design.md`

## Global Constraints

- Registration only; preserve stored data and profile/admin forms.
- No migration, dependency changes, or inferred school acronym expansions.
- Correct obvious spelling errors and keep all 34 photographed codes.

## Review Focus

- Reject unknown, empty, and code-only submissions.
- Preserve full names containing apostrophes and slashes.
- Retain the selected office after unrelated validation errors.
- Do not change existing office values when showing registration.
- Keep password boundary registration tests valid with an official name.

## Task 1: Registration office catalog and validation

Files: create `config/campus_offices.php` and `tests/Feature/RegistrationOfficesTest.php`; modify `resources/views/auth/register.blade.php`, `app/Http/Controllers/Auth/RegisteredUserController.php`, and the registration fixture in `tests/Feature/AuthenticationAndSecurityTest.php`.

- [x] Add focused tests. Initial execution was blocked by stopped MySQL (connection refused), before feature assertions could run.
- [x] Add the catalog, render it, validate submitted names, and update the old registration fixture.
- [x] Run focused registration/security tests, PHP formatting/syntax checks, and inspect rendered dropdown on desktop/mobile.
- [x] Review the scoped diff and record results.

## Verification results

- Used the existing isolated QA MariaDB directory on loopback port 3307; tests used `mis_service_request_testing`. No live database changes or schema migrations.
- `RegistrationOfficesTest`: 5 tests, 105 assertions passed.
- `AuthenticationAndSecurityTest`: 9 tests, 69 assertions passed.
- PHP syntax checks passed for the catalog, controller, and new test; Pint check passed for those PHP files.
- Headless Chromium at 1440x1000 and 390x844: HTTP 200, 34 office choices, successful long-name selection, no horizontal page overflow, no JavaScript errors. Screenshots inspected visually. Closed native selects clip long names at phone widths; the complete option text remains in the native picker.
- Existing unrelated edits were preserved. Profile/admin forms and stored account/request data were not changed. No physical phone acceptance or public deployment was performed.
