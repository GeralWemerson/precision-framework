# Quick start (prospective installation)

The only declared operational profile is Windows x64 CPython 3.14.0. Use the existing Codex-native instructions and inspect all hooks before use. Never overwrite an existing installation or study.

## Independent static checks

From the public repository root, using Python 3.11+:

```sh
python -B -m unittest discover -s tests -v
```

These checks do not import or execute the frozen runtime.

## Install a clean factory outside the Git checkout

From PowerShell, with the current directory at the public repository root and CPython 3.14.0 installed:

```powershell
$Python314 = 'python'
& $Python314 -c "import sys, platform, struct; assert sys.version_info[:3] == (3,14,0) and platform.system() == 'Windows' and struct.calcsize('P') == 8"
if ($LASTEXITCODE -ne 0) { throw 'Unsupported Python or platform' }
$Expected = 'DIST1-8109b5a97c0c886bf561ddc7c7d6040a799d490f24452e81cb3bdb869272c0a6'
$Source = (Resolve-Path .\factory).Path
$Target = Join-Path $HOME 'PRECISION-clean-install'
if (Test-Path $Target) { throw 'Choose a new installation path' }
& $Python314 -B .\factory\distribution\verify.py --root $Source --expect-id $Expected
if ($LASTEXITCODE -ne 0) { throw 'Distribution verification failed' }
& $Python314 -B .\factory\distribution\install.py --source-dir $Source --target $Target --expect-id $Expected
if ($LASTEXITCODE -ne 0) { throw 'Installation failed' }
Set-Location $Target
& $Python314 -B runtime/scripts/verify_installation.py
if ($LASTEXITCODE -ne 0) { throw 'Candidate verification failed' }
```

Use a different `$Target` if that path exists. This installs software only; no run is created. The original [INSTALLATION.md](../factory/INSTALLATION.md) also describes ZIP-based transport. For first use, consult [FIRST_RUN.md](../factory/FIRST_RUN.md) and [RUNBOOK_EXPLICIT.md](../factory/RUNBOOK_EXPLICIT.md). A run must be explicitly authorized, not inferred from installation success. No old study should be adopted automatically.
