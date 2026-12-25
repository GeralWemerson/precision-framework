# Prospective installation only

Nothing is installed by preparing or verifying this archive. On Windows x64 with
CPython 3.14.0, independently compare the archive SHA-256 with the delivery report.
Read DISTRIBUTION_IDENTITY.json to obtain the expected DIST1 identity and compare
it with that report. Use the verifier/installer from a verified factory copy.

    & $Python314 -B distribution/install.py --archive $Archive --target $NewEmptyDirectory --expect-id $ExpectedDIST1

The destination must be new/empty and separate from production, labs and study
data. Never copy over an existing installation. After this future authorized step:

    & $Python314 -B $NewEmptyDirectory/distribution/verify.py --root $NewEmptyDirectory --expect-id $ExpectedDIST1
    & $Python314 -B $NewEmptyDirectory/runtime/scripts/verify_installation.py

Run the second command with current directory equal to the new root, so root
discovery selects it. Verify reported HARD1/profile against the external report.
First use for a NEW run uses the existing explicit init_run CLI. No run is
included. Existing studies require their own separately authorized contract
preflight/adoption and backup procedures; do not copy this candidate into the
revision-89 study or reuse a historical consumed authorization. This release has
not established compatibility/readiness of that study under the new profile.
