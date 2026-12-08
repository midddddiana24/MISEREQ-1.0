# Campus offices in registration

Approved scope: replace the registration list with the 34 offices and codes in the supplied campus photograph. Display `Office Name (CODE)` and store only the office name in `users.office`. Correct obvious spelling mistakes; retain supplied codes and school abbreviations.

Approaches: a Blade-only list is smaller but leaves server validation unrestricted. A shared PHP configuration list, used by the view and registration validation, keeps them consistent and is the selected approach. A database office table adds unnecessary schema and management work.

Preserve existing accounts, historical records, profile/admin free-text forms, authentication, and request workflows. No migration or dependencies. Validate new registration office values against the configured names. Verify all 34 choices, special punctuation, rejected invalid offices, selected-value retention, and existing registration security checks.
