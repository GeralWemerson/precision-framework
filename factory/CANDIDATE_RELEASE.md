# HOOKJSON01 — delimited hook transport correction

Version 0.3.12-HARD-CLI-HOOKJSON01-rc1 changes functional code only in
runtime/scripts/hook_bridge.py. The exact bridge bytes and patch were tested
in the original Codex CLI 0.163.0 laboratory. Extra output fields are preserved
inside the existing permitted message strings; continue/exit codes and all
canonical and human gates remain unchanged. The engine, schemas, wrappers,
matchers, timeouts and performance implementation remain byte-identical.

Qualification reuses the bound laboratory outputs and adds directed checks of
the final bytes. The extracted schemas are independently checked; the Rust
parser itself is not executed. No benchmark or historical full qualification is
repeated. run_checks.py and the historical executable suite are absent from the
supplied baseline; no approval of those unavailable checks is claimed.

HARD1 binds RELEASE_TEST_INPUTS.json by its byte hash. That input manifest and
its referenced harness, laboratory patch/report, schemas and results are retained
under deliveries/hooks-json-20261022 after installation. Final results name the
exact HARD1, DIST1 and operational profile. Inherited HISTORY01 qualification is
not represented as newly executed evidence.

No run, research materials, history or authority is included in the factory
payload. No study was created, migrated or adopted. This software identity does
not establish canonical or academic readiness for any existing study.
