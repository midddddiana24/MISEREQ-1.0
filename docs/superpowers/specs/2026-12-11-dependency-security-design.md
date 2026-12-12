# Dependency security remediation

The user selected priority 1 (dependency security). Refresh the native Composer audit, update to a patched dependency set compatible with PHP 8.2, preserve the existing application structure and workflows, and verify the result with regression/browser/PDF checks. Do not migrate, seed, reset, or overwrite live records.

Fresh production baseline: 94 advisories across 13 packages; full development-inclusive audit: 99 advisories across 14 packages. Laravel 10 patch updates alone do not address advisories fixed only in Laravel 12.74+. Select a stable Laravel 12 release, Dompdf 3 through its Laravel wrapper, and compatible test tooling; retain the user's existing Sentry constraint edit. Reenable Composer's vulnerable-version blocking rather than ignoring advisories.

Alternatives: remaining on Laravel 10 leaves known framework advisories; Laravel 13 requires PHP 8.3 and a host-runtime change. Laravel 12 supports the current PHP 8.2 runtime and the old application structure. No application redesign, new auth flow, or database migration is needed.

Primary boundaries to preserve: account hashes/2FA/session permissions, private uploads, request transitions and IDs, email jobs, PDF forms, backup/restore commands. Keep exact pre-change composer manifests for rollback. Review Carbon 3 signed/floating date differences and Dompdf remote/data protocol behavior. Disable PDF remote fetching globally because the forms use embedded/local assets.

Acceptance: native production and full Composer audits clean without ignores; valid lock/installed PHP platform; application boot/routes; complete isolated regression suite; browser account/request/admin flows and rendered PDF inspection. Document actual failures and manual client-server limits rather than claiming deployment.
