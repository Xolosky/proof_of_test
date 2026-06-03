# AGENTS.md - Proof of Test

## Project Purpose

Proof of Test is a local-first Windows Python desktop app for capturing manual test screenshots, organizing them by session, and generating professional Word evidence documents.

## Folder Rules

- Repository root is `C:\ZFILES\Proof_of_test\Program`.
- Source code lives under `app/`.
- Static project assets live under `assets/`.
- Runtime sessions should live outside git, usually under `C:\ZFILES\Proof_of_test\Sessions` or a user-selected output root.
- Do not commit generated sessions, screenshots, Word documents, logs, or metadata from real test executions.

## Coding Standards

- Use English for code, comments, logs, filenames, variables, and UI implementation identifiers.
- Prefer `pathlib`, type hints, small modules, and readable functions.
- Keep business defaults in `settings.md`.
- Preserve traceability through per-session `metadata.json`.
- Keep the app local-first and non-destructive.

## File Safety Rules

- Do not delete sessions.
- Do not delete screenshots or generated documents except through explicit app actions requested by the user.
- Do not touch credentials, `.env` files, keys, or secrets.
- Do not upload or commit user-generated evidence.
- Keep generated files out of git.

## Dependency Rules

- Required dependencies are listed in `requirements.txt`.
- Do not add unnecessary dependencies.
- Do not install dependencies automatically without user approval.
- Keep optional behavior graceful when Windows permissions or global hotkeys are unavailable.

## Validation Rules

Run before reporting completion:

```powershell
cd C:\ZFILES\Proof_of_test\Program
python -m compileall app
```

For manual validation, launch:

```powershell
python -m app.main
```

Confirm session creation, screenshot capture, metadata updates, fixed-region selection, screenshot deletion, and Word generation when the task touches those areas.

## Output and Reporting Rules

- Report files changed.
- Report validation commands and results.
- Report known limitations.
- Keep final summaries concise and practical.
