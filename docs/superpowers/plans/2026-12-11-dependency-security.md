# Dependency Security Implementation Plan

> **For agentic workers:** Execute inline using executing-plans.

**Goal:** Remove reported dependency advisories while preserving MISEREQ behavior on PHP 8.2.

**Architecture:** Upgrade the existing Composer-managed framework/PDF/transitive packages with compatible tooling; retain the Laravel 10-style application structure supported by newer framework versions. Make only necessary compatibility/configuration changes.

**Tech Stack:** PHP 8.2, Composer, Laravel, Dompdf, PHPUnit, Playwright, isolated MariaDB.

**Spec:** `docs/superpowers/specs/2026-12-11-dependency-security-design.md`

## Global Constraints

- Preserve pre-existing dirty changes and exact pre-change composer manifests.
- No live database migrations, seeding, credentials, or account changes.
- No advisory ignores, platform-check bypass, or security-check suppression.

## Review Focus

- Existing bcrypt credentials, password history, reset tokens, and 2FA must still work.
- Private file ownership and request/admin authorization must remain enforced.
- Carbon 3 must not change elapsed-day, lockout, or workflow scheduling semantics.
- PDF remote fetching stays disabled while local/data images and fonts render.
- Full tests must start with an empty isolated schema and array cache configured before boot.

## Task 1: Patched dependency resolution

- [x] Refresh production/full audits, inspect compatibility, and save exact current manifests.
- [x] Update PHP/framework/PDF/tooling constraints and reenforce Composer advisory blocking.
- [x] Review dry-run resolution; install a clean audited lock without automatic asset publishing.
- [x] Check package discovery, platform requirements, and boot; adapt only necessary compatibility points.

## Task 2: Verification and handoff

- [x] Run focused auth/password/security/backup/PDF checks in a fresh isolated environment.
- [x] Run the complete test suite and resolve migration regressions: 278 tests and 1,680 assertions passed without errors, failures, skipped cases, or risky flags.
- [x] Verify browser workflows, private access, queue behavior, and PDF rendering.
- [x] Rerun native audits, manifest/lock/platform checks, and update the testing report/client manual with exact results and remaining limits.
