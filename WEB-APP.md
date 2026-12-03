# Desktop Cleanup — Browser Prototype

A browser-based, local-first interface for reviewing files you explicitly choose. Open `index.html` to explore the interface, or publish the repository with GitHub Pages. No server, account, package manager, or external JavaScript library is required.

## What works

- Select a folder in browsers that support the File System Access API (typically recent Chromium-based browsers) or select a folder using the browser's standard file picker for read-only inspection.
- Recursively list files in the chosen folder, up to a 10,000-file safety limit.
- Mark `.tmp`, `.temp`, and `.cache` files as review candidates. The extension is only a heuristic; it does not prove a file is safe to remove.
- Compute local SHA-256 hashes for same-size files up to 100 MB to identify exact duplicate copies. File contents are processed in the browser and are not uploaded.
- In supported browsers, allow the user to select candidate files and explicitly confirm deletion. The browser asks for file-system permission; files are checked against their scanned size and modification time. The app does not delete duplicate matches or files that do not use the three candidate extensions.
- Present a basic maintenance checklist and links to operating-system guidance.

## Important browser limitations

A website cannot scan the entire computer, inspect OS temp directories or browser caches, read system health, manage startup apps, or scan for viruses. The browser only sees files in a folder the user chooses and grants access to. Some browsers only allow read-only access. Deletion is permanent and should be used cautiously; backups are recommended. This is a prototype, not antivirus software, and it does not perform automatic cleanup.

## Run locally

For the broadest folder-access support, serve the repository over `localhost` (secure context):

```sh
python3 -m http.server 8000
```

Then visit `http://localhost:8000` in a recent browser and choose **Choose folder**. Some browser security features may be unavailable when opening the HTML directly as a `file://` URL. The read-only file-picker fallback is available in browsers that support directory selection through `webkitdirectory`.

## Publish with GitHub Pages

In the repository, open **Settings → Pages**, choose **Deploy from a branch**, select `main` and the `/ (root)` folder, then save. Once published, the site URL appears in the Pages settings. Pages hosts only the static HTML/CSS/JavaScript; file inspection runs locally in each visitor's browser.

## Safety and privacy

- No analytics, backend, upload, or external script dependencies are included.
- The user must select a folder. Hidden dot-prefixed entries are skipped.
- Only `.tmp`, `.temp`, and `.cache` extensions can be selected for deletion, and only in browsers with explicit file-system write support.
- The app never decides which duplicate is important and never deletes duplicates.
- Always review names and locations and keep backups of important data.

## Other prototype

`app.py` is the original Python/Tkinter desktop prototype. The browser version is a separate static app in `index.html`, `styles.css`, and `app.js`.
