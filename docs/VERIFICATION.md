# Verification scope

## Independent public checks

The new test suite checks the exact directory/file inventory, byte counts, SHA-256 hashes, distribution identity binding, candidate identity binding, checksum catalog agreement, syntax of every Python source file, JSON parsing, and factory declarations. Tamper/extra-file negative checks exercise the independent inventory validator on temporary copies. These are static checks only; they do not import the frozen runtime or test research quality, canonical mutations, authorizations, recovery, hooks, or hostile input handling.

CI is configured to run static checks on Linux and original native verification on Windows x64 CPython 3.14.0. CI configuration is not evidence that a remote job has executed. The source package's original environment restriction is preserved.

## Known limitations

- Supplied `factory/` is an operational projection; original historical executable suite, laboratory outputs, and release test inputs are absent. Their referenced hashes are retained, not newly verified against missing files.
- The original candidate describes directed HOOKJSON01 laboratory checks in Codex CLI 0.163.0. This is an inherited claim, not a fresh execution.
- The original verifier uses Windows-specific facilities. On Linux Python 3.13.5, its distribution check fails at `os.path.isreserved`; candidate verification explicitly rejects the unsupported environment. This is not evidence of failure on the declared Windows profile.
- No complete operational, adversarial, academic, security or cross-platform certification was performed. Claude Code compatibility is not established.
- No public adoption data is provided. A public repository does not itself demonstrate ecosystem impact.

Original documents: [Candidate release](../factory/CANDIDATE_RELEASE.md), [Operational package](../factory/OPERATIONAL_PACKAGE.md), [Supported environment](../factory/SUPPORTED_ENVIRONMENT.json).
