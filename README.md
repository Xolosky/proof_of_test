# Proof of Test

Proof of Test is a local-first Windows Python desktop app for capturing, organizing, and generating professional test proof documents. It helps users document manual test execution for SAP, Fiori, web apps, mobile apps, desktop applications, Excel flows, and other business systems.

## Purpose

Proof of Test reduces the manual work required to prepare test evidence. It captures screenshots into a structured test session, stores traceable metadata, and generates a Word document automatically with the selected screenshots ordered by capture time.

The app is designed for local business testing workflows where evidence must remain on the user's Windows PC.

## Main Features

- Local Windows desktop GUI.
- Single test session flow.
- Manual test metadata entry.
- Screenshot capture.
- Full Screen capture mode.
- Active Window capture mode.
- Fixed Region capture mode.
- Visual fixed-region selector.
- Captured screenshot list.
- Double-click to open screenshots.
- Delete selected screenshots safely.
- Word document generation.
- Timestamped screenshot files.
- Timestamped Word output.
- `metadata.json` traceability per session.
- `settings.md` configuration.
- Local-first design with no cloud upload.

## Current Version

**V1.2 - First public local release**

Not included yet:

- Excel import.
- PDF export.
- Jira integration.
- OCR.

## Screenshots / Demo

Screenshots will be added in a future release.

## Folder Structure

Repository structure:

```text
proof_of_test/
├── app/
├── assets/
├── README.md
├── AGENTS.md
├── requirements.txt
├── settings.md
└── Start_Proof_of_Test.bat
```

Runtime workspace:

```text
C:\ZFILES\Proof_of_test
├── Program
├── Sessions
├── Templates
└── Start_Proof_of_Test.bat
```

Generated sessions, screenshots, logs, metadata, and Word evidence are local runtime files and should not be committed to git.

## Requirements

- Windows 10/11.
- Python 3.10+.
- Recommended: Python 3.12 or 3.13.
- Python 3.14 may work, but some dependencies may have compatibility delays.
- Microsoft Word is recommended for opening generated `.docx` files.

## Installation

Open PowerShell:

```powershell
cd C:\ZFILES\Proof_of_test\Program
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Alternative:

```powershell
cd C:\ZFILES\Proof_of_test\Program
py -3 -m pip install -r requirements.txt
```

## How to Run

Double-click:

```text
C:\ZFILES\Proof_of_test\Start_Proof_of_Test.bat
```

Or run:

```powershell
cd C:\ZFILES\Proof_of_test\Program
python -m app.main
```

## How to Use

1. Open Proof of Test.
2. Enter Test ID, Test Name, Project, Application, Tester, Objective, Comment, and Result.
3. Choose Output Root.
4. Create Session.
5. Choose capture mode.
6. Use Capture Now or Start Listening.
7. Review captured screenshots.
8. Open, edit, or delete screenshots if needed.
9. Generate Word.
10. Open the output folder.

## Capture Modes

**Full Screen**

Captures the full primary screen.

**Active Window**

Captures the currently active Windows window. If the active window cannot be detected, the app shows a clear error and does not crash.

**Fixed Region**

Captures a selected rectangular area of the screen.

To select a fixed region:

1. Click Select Region.
2. The screen darkens.
3. Drag the area to capture.
4. Press Enter to confirm or Esc to cancel.
5. Subsequent fixed-region captures use that selected area.

## Output Document

The generated Word document includes:

- `PROOF OF TEST` title.
- Test metadata table.
- Objective.
- Context.
- General comment.
- Ordered screenshots.
- Final result.
- Footer with page number.

Word filename pattern:

```text
{test_id}_{safe_test_name}_Proof_of_Test_{YYYYMMDD_HHMMSS}.docx
```

## Configuration

`settings.md` controls default behavior:

- Workspace root.
- Default tester.
- Default project.
- Default capture mode.
- Hotkeys.
- Word document defaults.
- Theme colors.

Normal users do not need to edit this file for basic use.

## Safety and Privacy

- The app runs locally.
- It does not upload files.
- It does not use cloud services.
- It does not store credentials.
- Generated sessions remain on the user's PC.
- Users should review screenshots before sharing generated documents.

## Validation

Run:

```powershell
cd C:\ZFILES\Proof_of_test\Program
python -m compileall app
python -m app.main
```

Manual validation checklist:

- App opens.
- Session can be created.
- Screenshot can be captured.
- Fixed region selector opens.
- Word can be generated.
- Output appears in the selected folder.

## Known Limitations

- Multi-monitor and DPI scaling may need additional testing.
- Global hotkeys may depend on Windows permissions.
- PDF export is not included.
- Excel import is not included.
- Batch mode is not included.
- OCR is not included.
- Jira integration is not included.

## Roadmap

- V1.3: UI polish, app icon, sample images, improved installer.
- V1.4: optional PDF export.
- V1.5: Excel import and batch generation.
- V2.0: Jira/evidence package integration.
- V2.1: OCR and annotation support.

## Development Standard

This project follows the SEBAS AI PYTHON STANDARD:

- English code.
- Modular functions.
- `pathlib` where possible.
- Clear logs.
- Timestamped outputs.
- Local-first safety.
- Traceability through `metadata.json`.
- Non-destructive file handling.

## License

License to be defined.

## Author

Sebas AI / Sebastian Arevalo
