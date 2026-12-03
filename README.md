# Desktop Cleanup

A local-first desktop-cleanup project with two early prototypes: a browser app and a Python/Tkinter desktop app. The guiding principle is **scan first, explain findings, and ask before changing or deleting anything.**

> **Status:** Experimental prototypes only. No official installers or production-ready product are published. This is not antivirus software and has not been validated across all 2013–2019 iMacs, macOS versions, or Windows 10/11 devices.

## Browser app

The easiest way to try the interface is the static browser prototype: `index.html`, `styles.css`, and `app.js`. See [WEB-APP.md](WEB-APP.md) for run and GitHub Pages instructions.

It reviews only a folder the user selects, marks `.tmp`, `.temp`, and `.cache` files as candidates, and can find exact duplicates locally. In supported browsers it can delete selected candidate files only after explicit confirmation and browser file-system permission. Other browsers provide read-only review.

**Browser limits:** A web app cannot inspect the whole computer, system/browser caches, startup items, or malware. The browser prototype does not upload files or provide antivirus protection.

## Desktop prototype

`app.py` is a Python 3/Tkinter app with an allow-listed temporary/cache scan, review-before-delete, local duplicate detection, basic device information, and a handoff to OS security settings. It is not antivirus software. See the comments and source for exact behavior.

Run it with Python 3 and Tkinter:

```sh
python3 app.py
```

On Windows, `py app.py` may be used if the Python launcher is installed. No third-party Python packages are needed for the source prototype.

## Safety

- Review every item before deleting it; cleanup is not automatic.
- Keep backups. Cache removal can cause apps to rebuild data or sign you out.
- Duplicate detection identifies matching content; it cannot tell which copy you need.
- Do not use this prototype as a virus scanner, system repair utility, or substitute for OS security updates.
- Browser file deletion is permanent and only available in some browsers after explicit permissions.

## Project files

- `index.html`, `styles.css`, `app.js` — static browser prototype
- `WEB-APP.md` — browser usage and limitations
- `app.py` — Python/Tkinter desktop prototype
- `tests/test_app.py` — safety helper tests for the Python app

There are no official downloadable installers yet. OS compatibility and packaging remain future work.
