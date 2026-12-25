# Prospective backup and rollback

Keep the old verified software, original study tree and independent backups.
The delivery includes a byte-exact clean transport of the previous distribution.
Before contract adoption or new writes, rollback is selection of that unchanged
old installation/root. No HEAD rewind, journal editing or authorization replay.

If adoption or writes have occurred, the previous runtime must reject a foreign
current profile. Switching binaries alone is not rollback of canonical state.
Use a separately authorized compatible contract/recovery procedure with exact
software and whole-run backups, retaining the newer history for audit. Never
mix individual HEAD/state/version/journal files from different revisions.

backup_run.py/restore_run.py remain unchanged: format v3 binds exact candidate
identity and run ID, and restore requires a nonexistent destination. Use --help
for those public CLI arguments under the exact matching package. Synthetic
backup/restore is part of delimited qualification; real-study backup, restore,
migration and deletion are not performed or authorized by this delivery.
