# Finance Setup Manager v0.4

Generic Windows setup GUI built on the v0.3 manifest, dependency and Email Service adapters. It does not contain VCB-specific code.

## Quick start (Windows)

1. Extract this ZIP. Open its folder.
2. Double-click `Launch_Setup.bat` or run `py -3.11 -m setup_manager.gui --manifest examples/project_manifest.example.json`.
3. Use **Check status**, **Plan dependencies**, **Prepare dependencies**, **Check email**, or **Configure email**.
4. **Prepare dependencies** asks for confirmation before creating `.venv` or installing requirements. Existing virtual environments are preserved.
5. **Configure email** calls the existing Email Service API and does not send email.

To select another project, invoke `Launch_Setup.bat "C:\path\to\project_manifest.json"` from Command Prompt or a shortcut. The project manifest determines its requirements and modules.

## Development verification

`py -3.11 -m unittest discover -s tests -v`

## Email Service availability

Email Service must be importable by the Python interpreter launching Setup Manager. For your current sibling-folder development layout, from `setup_service` in PowerShell:

`$env:PYTHONPATH = (Resolve-Path "..\email_service").Path`

Then launch GUI **from that same terminal**:

`py -3.11 -m setup_manager.gui --manifest examples/project_manifest.example.json`

Double-clicking the BAT does not inherit PowerShell's temporary `PYTHONPATH` from an unrelated process. A proper package installation will replace this development workaround before distribution.

## Scope and limitations

- Python 3.11 and Tkinter must already be available. This is a launcher, not a standalone EXE.
- Dependencies are pinned by exact versions as in v0.2. Existing `.venv` package health is not fully checked.
- `READY` for email is the Email Service API configuration status, not a delivery test.
- No Oracle integration, credential storage, reset, repair, uninstall, or automatic project execution in v0.4.
- Do not run the example against production project folders. The example requirements file is empty.
- UI needs validation on Windows; automated tests do not display the window in this Linux build environment.
