# MariaDB recovery status — 2026-10-02

The primary MariaDB service is **not restored**. Do not run a normal backup against it or mark `/health` and Apache load as passing until a recovered SQL export has been imported and checked in a separate clean instance.

## Preserved evidence

- `storage/app/incident-mysql-data-20261002.tar` is a 158,746,624-byte raw archive of the original data directory. It contains `ibdata1` and the application database files, but it is **not a validated operational backup**.
- `C:\xampp_new\mysql\data` is the original data directory. Recovery attempts in this pass targeted only the working copy at `storage/app/incident-preserved-mysql-data-20261002`.
- MariaDB 10.4.32 reported InnoDB pages with log sequence numbers ahead of the redo log (for example, page 7 at 47,514,702 versus current 36,909,598). `innodb_force_recovery=1` on the working copy did not yield a SQL export.
- The working copy also contains damaged replication metadata. Its error log reported conflicting connections and `Failed to initialize multi master structures`. Some `master*.info*` files were moved from that copy into `storage/app/incident-replication-metadata-quarantine-20261002`; a long-name file prevented completing the move with PowerShell `Move-Item`. These files are not application table data. The raw archive remains the preservation point.
- At the last check, no `mysqld` process was running. Apache processes were present, but this does not establish application health.

## Safe next verification

1. Confirm the raw archive's hash and preserve an additional copy outside the working directory before any further recovery. Keep the original data directory unchanged.
2. Finish isolating damaged replication metadata **only in a new working copy**. Try MariaDB recovery modes in order, increasing the mode only when needed. MariaDB states that force-recovery permits access for export; it does not repair corruption.
3. Export the application database to SQL. Import that SQL into a newly initialized MariaDB instance with a separate data directory and port. Compare table inventory, row counts, and essential user/request records with the export and check for import errors. Never treat a partial import as verified.
4. Only after verification, plan the primary restore, run the application backup, validate the ZIP and `/health`, then run the full suite and production-like Apache load smoke test. Keep July archives labeled as old fallbacks.
5. Re-run admin accessibility checks with element-level `aria-prohibited-attr` details, review gradient contrast, and perform Firefox testing. Physical-device, screen-reader, and first-time-user checks require the actual devices or participants.

The terminal execution helper began returning `helper_unknown_error: setup refresh had errors` before commands launched, including a trivial PowerShell command. No SQL export or restore was completed after that failure.
