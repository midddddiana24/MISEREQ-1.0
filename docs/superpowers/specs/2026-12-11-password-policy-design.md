# Eight-character passwords and registration feedback

Approved by the user: accept passwords of at least eight characters, retaining uppercase, lowercase, number, special character, and no three identical characters consecutively. Longer passwords stay valid. On registration show neutral empty fields, red invalid fields, green valid fields, and confirmation feedback that becomes green only when matching a valid password. Use text and icons as well as color.

Approaches: separate JavaScript rules are easy to drift; exporting descriptors from the existing StrongPassword rule keeps client feedback and server enforcement aligned and is selected. A new password-policy service is unnecessary for this small change.

Read the minimum from config/security.php. Update password creation/reset/change guidance and minlength attributes. Existing StrongPassword consumers inherit the minimum. Admin account creation already uses an eight-character letters/numbers rule; preserve that separate composition policy. Do not change login, existing hashes, 2FA, history checks, account data, or database schema.

Verify boundaries, all composition rules, Unicode length, punctuation, matching confirmation, edits after matching, paste/autofill events, no-JavaScript server rejection, and phone/desktop layout. Scope testing to password/security routes and the new browser interaction; preserve the December 8 full-test report as historical evidence.
