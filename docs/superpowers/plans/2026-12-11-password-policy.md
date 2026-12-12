# Password Policy Implementation Plan

> **For agentic workers:** Execute inline using executing-plans.

**Goal:** Accept policy-compliant passwords of at least eight characters and show live registration feedback.

**Architecture:** StrongPassword exports declarative requirements consumed by its PHP validator and the registration script. The configured minimum also drives password-form guidance. Registration-only CSS uses the existing success/danger colors.

**Tech Stack:** Laravel, PHP, Blade, browser JavaScript, PHPUnit, Playwright.

**Spec:** `docs/superpowers/specs/2026-12-11-password-policy-design.md`

## Global Constraints

- Keep existing records, password hashes, confirmation/history/security protections, and unrelated working-tree changes.
- No dependency additions, migrations, or changes to existing login credentials.
- Keep the existing separate admin-create composition policy.

## Review Focus

- Seven Unicode characters must fail even if they occupy eight UTF-16 units.
- Missing character classes and three repeated characters must stay invalid.
- Changing the main password must reevaluate confirmation immediately.
- Empty fields must stay neutral; status must be understandable without color.
- JavaScript-disabled submissions must still be validated by PHP.

## Task 1: Server policy and password-flow tests

- [x] Add unit tests for boundaries/composition/configuration and observe failure against the current 12-character rule.
- [x] Add endpoint tests for eight-character reset/change/forced change and rejection paths.
- [x] Export requirements from StrongPassword and set the configured minimum to eight.
- [x] Update existing registration-boundary test and related form hints/minlength values.

## Task 2: Registration feedback and verification

- [x] Render the shared requirements and status text in registration; add a small standalone feedback script and scoped styles.
- [x] Run focused password/security tests using a fresh isolated database and array cache set before boot.
- [x] Verify browser parity with PHP, confirmation edits, invalid/valid/paste states, no-JavaScript validation, and phone/desktop screenshots.
- [x] Check formatting/syntax, review scoped changes, and update current documentation with dated results.

Results: 71 PHP tests / 313 assertions passed; 46 parity samples passed in each of three browser engines; 12 final focus/style checks passed. See `docs/PASSWORD-POLICY-2026-12-11.md` for evidence and scope.
