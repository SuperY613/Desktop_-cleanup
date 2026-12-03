# Desktop Cleanup

A small, local-first desktop maintenance app for Windows and macOS. It is designed around a conservative rule: **scan first, show the findings, and ask before deleting anything.**

> **Status:** Initial source-code prototype. It is not antivirus software, and it has not yet been packaged, signed, notarized, or tested across the full range of old iMac and Windows hardware/OS versions. Use the source only if you understand the limitations below.

## Features in this prototype

- **Cleanup scan:** lists regular files in a narrow set of known temporary-file and browser-cache locations for the current OS.
- **Review-before-delete:** you choose the exact rows; the app asks for confirmation, then rechecks the file and its location. Symlinks, changed files, inaccessible files, and files outside the scanned root are skipped.
- **Exact duplicate finder:** scan a folder you choose; file sizes and SHA-256 hashes are compared locally. It only reports duplicate candidates; it never deletes or moves them.
- **System overview:** displays OS, architecture, Python version, and available disk space.
- **Security handoff:** opens the Windows Security interface or macOS security settings when possible. It does not scan for viruses or replace security software.
- **No telemetry or network requests** are implemented. Scanning is performed on the device.

This prototype does **not** empty Trash/Recycle Bin, change startup programs, move/organize files, repair disks, or run automatic/scheduled cleanup. It does not claim to improve performance or detect malware.

## Run from source

Python 3 and Tkinter are required. No third-party Python packages are used.

### Windows 10/11 (64-bit)

1. Install Python 3 from [python.org](https://www.python.org/downloads/windows/) and ensure the Tcl/Tk option is included.
2. Download or clone this repository.
3. Open Command Prompt or PowerShell in the project folder and run:

   ```powershell
   py app.py
   ```

### macOS

1. Use a Python 3 installation that includes Tkinter. Check with `python3 -m tkinter` (a small test window should appear).
2. Download or clone this repository.
3. In Terminal, run:

   ```sh
   python3 app.py
   ```

If `tkinter` is unavailable, install a Python distribution that includes it. Do not run the app with administrator/root privileges for routine scans.

## Compatibility notes

The source uses Python 3 and Tkinter and has no external runtime dependencies, but that does **not** guarantee it works on every system. macOS and Python support vary by iMac model and OS release; recent Python releases may not install on older macOS versions. The app has not yet been tested on every 2013–2019 iMac, macOS release, Windows 10 PC, or Windows 11 PC. No installer is published yet. Do not infer a supported minimum OS from this prototype.

## Safe use

- Review every result and delete only files you recognize as safe to remove.
- Temporary and browser-cache files may be in use; close relevant apps first. Some applications may need to rebuild caches after cleanup.
- Never use broad cleanup tools on Documents, Desktop, Downloads, Photos, application-support folders, or system folders.
- Duplicate results identify byte-for-byte matches, not which copy you should keep. Back up important files and verify them yourself.
- Keep backups and use your operating system’s security tools and updates. The app is not a virus scanner.

## Repository contents

- `app.py` — cross-platform Tkinter application source.
- `tests/test_app.py` — lightweight tests for safety-related helper functions.

## Tests

Run the standard-library tests with:

```sh
python3 -m unittest discover -s tests -v
```

## Building installers

Installers are not included yet. A packaged release should be built and tested separately on each target OS, with appropriate signing/notarization and compatibility testing. See the compatibility notes before attempting to distribute builds.

## License

No license has been selected yet. Until one is added, all rights are reserved by default; ask the repository owner before redistributing this project.
