# Password policy and live registration feedback — December 11, 2026

## Implemented behavior

- Self-service registration, password reset, and password changes accept at least **8 characters**, including uppercase, lowercase, a number, and an ASCII special character. Three identical consecutive characters are rejected. Longer passwords remain valid.
- `config/security.php` supplies the minimum; `StrongPassword::requirements()` supplies the same requirement descriptors to PHP validation and registration feedback. Unicode length/repetition checks count characters consistently in both implementations.
- Registration starts neutral. Entered passwords that miss a rule show red borders, a cross/status message, and the unmet checklist entries. Meeting every rule shows green borders and check marks.
- Confirmation turns green only when it matches a valid password. Editing the original password reevaluates confirmation; clearing fields returns them to neutral.
- Input/change events cover typing, paste, and autofill-style updates. Text and icons accompany color; live status text and a separate focus outline support accessibility. Existing show/hide buttons work.
- Reset, required-password-change, and settings forms show the configured minimum and updated guidance. The existing separate admin-create rule already accepts eight characters with letters/numbers and was preserved.
- Existing account hashes, login, 2FA, password history, session revocation, and database schema were preserved. No real account records were migrated or rewritten.

## Verification checklist

- [x] Observe the new eight-character unit test fail against the previous 12-character rule before implementation.
- [x] Run 71 focused PHP tests: **71 passed, 313 assertions**.
- [x] Cover seven/eight-character boundaries, longer passwords, missing character classes, repeated characters, Unicode length, and all 32 ASCII punctuation characters.
- [x] Cover registration, settings/security/framework password updates, mandatory password changes, token reset/reuse prevention, confirmation, history, and existing security routes.
- [x] Test PHP/browser parity for 46 samples in each of Chromium, Firefox, and WebKit: **138 matching decisions**.
- [x] Verify neutral, invalid, valid, matching, mismatching, and edited-password feedback; prevent invalid submission without locking the submit button.
- [x] Verify paste/input and autofill/change event handling and the existing show/hide controls.
- [x] Complete successful eight-character registration in all three browser engines.
- [x] Reject a missing-uppercase password at the server with JavaScript disabled (HTTP 422).
- [x] Sign in using an existing 12-character test password.
- [x] Check 1440px desktop and 390px phone layouts in all three engines without horizontal overflow.
- [x] Check red/green borders and a distinct keyboard-focus outline in both viewport sizes and all three engines.
- [x] Run the registration axe audit: zero confirmed violations in the automated check.
- [x] Inspect desktop/phone screenshots and pass scoped PHP formatting, PHP syntax, and JavaScript syntax checks.
- [x] Update the client manual with the new policy and feedback explanation.
- [ ] Verify physical-client devices and actual password-manager autofill behavior during client acceptance.

The initial browser color assertion sampled the existing 150ms border transition before it finished. The test was corrected to wait for the target color; all engines then passed. No failure was hidden by changing validation rules.

These are focused password-change checks. The entire system suite was not repeated for this change; the [December 8 report](FULL-SYSTEM-TEST-2026-12-08.md) remains historical evidence, including its original failures and other findings.

## Changed application files

- `app/Rules/StrongPassword.php`
- `config/security.php`
- `resources/views/auth/register.blade.php`
- `resources/views/layouts/auth.blade.php`
- `resources/views/auth/reset-password.blade.php`
- `resources/views/auth/required-password.blade.php`
- `resources/views/user/settings.blade.php`
- `public/js/password-policy.js`

## Evidence

- [PHP test output](../storage/app/password-policy-20261211-phpunit.log)
- [PHP JUnit results](../storage/app/password-policy-20261211-junit.xml)
- [Browser results](../storage/app/password-policy-20261211-browser.json)
- [Focus/style checks](../storage/app/password-policy-20261211-focus.json)
- [Green password — desktop](../storage/app/password-policy-valid-1440.png)
- [Red password — desktop](../storage/app/password-policy-invalid-1440.png)
- [Green password — phone](../storage/app/password-policy-valid-390.png)
- [Red password — phone](../storage/app/password-policy-invalid-390.png)
