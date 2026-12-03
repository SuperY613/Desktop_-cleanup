#!/usr/bin/env python3
"""Desktop Cleanup: a conservative, local-first desktop maintenance helper.

This app only scans explicitly allow-listed temporary/cache locations. It never
runs silently, requires review and confirmation before deleting, skips symlinks,
and does not claim to detect malware.
"""

from __future__ import annotations

import hashlib
import os
import platform
import queue
import shutil
import subprocess
import tempfile
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Dict, Iterable, List, Optional, Tuple

APP_NAME = "Desktop Cleanup"
MAX_SCAN_FILES = 5000


def format_bytes(value: int) -> str:
    amount = float(value)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if amount < 1024 or unit == "TB":
            return f"{amount:.0f} {unit}" if unit == "B" else f"{amount:.1f} {unit}"
        amount /= 1024
    return f"{value} B"


def is_within(path: Path, root: Path) -> bool:
    """Return whether path resolves below root; reject paths that cannot resolve."""
    try:
        path.resolve(strict=False).relative_to(root.resolve(strict=False))
        return True
    except (OSError, ValueError, RuntimeError):
        return False


def cleanup_roots() -> List[Tuple[str, Path]]:
    """Return narrowly selected OS temp and browser-cache directories."""
    home = Path.home()
    roots: List[Tuple[str, Path]] = [("Temporary files", Path(tempfile.gettempdir()))]
    system = platform.system()
    if system == "Windows":
        local = Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local"))
        roots.extend([
            ("Chrome cache", local / "Google/Chrome/User Data/Default/Cache/Cache_Data"),
            ("Edge cache", local / "Microsoft/Edge/User Data/Default/Cache/Cache_Data"),
            ("Firefox cache", home / "AppData/Local/Mozilla/Firefox/Profiles"),
        ])
    elif system == "Darwin":
        roots.extend([
            ("Chrome cache", home / "Library/Caches/Google/Chrome/Default/Cache"),
            ("Firefox cache", home / "Library/Caches/Firefox/Profiles"),
            ("Safari cache", home / "Library/Caches/com.apple.Safari"),
        ])
    else:
        cache = Path(os.environ.get("XDG_CACHE_HOME", home / ".cache"))
        roots.extend([
            ("Chrome cache", cache / "google-chrome/Default/Cache"),
            ("Firefox cache", cache / "mozilla/firefox"),
        ])
    return [(label, path) for label, path in roots if path.exists() and path.is_dir()]


def scan_root(root: Path, limit: int = MAX_SCAN_FILES) -> List[Tuple[Path, int, float]]:
    """List regular files below root without following symlinks."""
    found: List[Tuple[Path, int, float]] = []
    try:
        if root.is_symlink() or not root.is_dir():
            return found
        for current, dirs, names in os.walk(str(root), followlinks=False):
            dirs[:] = [name for name in dirs if not (Path(current) / name).is_symlink()]
            for name in names:
                path = Path(current) / name
                try:
                    if path.is_symlink() or not path.is_file():
                        continue
                    stat = path.stat()
                    found.append((path, stat.st_size, stat.st_mtime))
                    if len(found) >= limit:
                        return found
                except (OSError, PermissionError):
                    continue
    except (OSError, PermissionError):
        pass
    return found


def find_duplicates(folder: Path, progress=None) -> List[Tuple[Path, int, Path]]:
    """Find exact duplicate regular files using size then SHA-256, without changing files."""
    by_size: Dict[int, List[Path]] = {}
    count = 0
    for current, dirs, names in os.walk(str(folder), followlinks=False):
        dirs[:] = [name for name in dirs if not (Path(current) / name).is_symlink()]
        for name in names:
            path = Path(current) / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                size = path.stat().st_size
                if size > 0:
                    by_size.setdefault(size, []).append(path)
                count += 1
                if progress and count % 100 == 0:
                    progress(count)
            except OSError:
                continue
    results: List[Tuple[Path, int, Path]] = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        hashes: Dict[str, List[Path]] = {}
        for path in paths:
            digest = hashlib.sha256()
            try:
                with path.open("rb") as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(block)
                hashes.setdefault(digest.hexdigest(), []).append(path)
            except OSError:
                continue
        for duplicates in hashes.values():
            if len(duplicates) > 1:
                keeper = duplicates[0]
                results.extend((extra, size, keeper) for extra in duplicates[1:])
    return results


class DesktopCleanupApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("920x640")
        self.minsize(720, 480)
        self.configure(padx=12, pady=10)
        self.rows: Dict[str, Tuple[Path, Path, int, float]] = {}
        self.duplicate_queue: queue.Queue = queue.Queue()
        self._build_ui()
        self.refresh_system_info()

    def _build_ui(self) -> None:
        heading = ttk.Frame(self)
        heading.pack(fill="x", pady=(0, 8))
        ttk.Label(heading, text="🧹 Desktop Cleanup", font=("TkDefaultFont", 19, "bold")).pack(side="left")
        ttk.Label(heading, text="Scan first · Review everything · You stay in control", foreground="#4b5563").pack(side="right")

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.cleanup_tab = ttk.Frame(self.tabs, padding=12)
        self.system_tab = ttk.Frame(self.tabs, padding=12)
        self.duplicate_tab = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(self.cleanup_tab, text="Cleanup")
        self.tabs.add(self.duplicate_tab, text="Duplicate finder")
        self.tabs.add(self.system_tab, text="System & security")
        self._build_cleanup_tab()
        self._build_duplicate_tab()
        self._build_system_tab()
        self.status = tk.StringVar(value="Ready. Nothing is changed unless you confirm an action.")
        ttk.Label(self, textvariable=self.status, anchor="w", relief="sunken", padding=5).pack(fill="x", pady=(8, 0))

    def _build_cleanup_tab(self) -> None:
        ttk.Label(self.cleanup_tab, text="Review temporary files and selected browser caches.", font=("TkDefaultFont", 12, "bold")).pack(anchor="w")
        ttk.Label(self.cleanup_tab, text="Only these known locations are scanned. Personal folders are not cleanup targets.", wraplength=800).pack(anchor="w", pady=(4, 10))
        buttons = ttk.Frame(self.cleanup_tab)
        buttons.pack(fill="x", pady=(0, 8))
        ttk.Button(buttons, text="Scan cleanup locations", command=self.scan_cleanup).pack(side="left")
        ttk.Button(buttons, text="Delete selected files…", command=self.delete_selected).pack(side="left", padx=8)
        self.cleanup_total = tk.StringVar(value="No scan yet")
        ttk.Label(buttons, textvariable=self.cleanup_total).pack(side="right")
        columns = ("category", "size", "modified", "path")
        self.cleanup_tree = ttk.Treeview(self.cleanup_tab, columns=columns, show="headings", selectmode="extended")
        for column, title, width in (("category", "Category", 150), ("size", "Size", 85), ("modified", "Modified", 145), ("path", "File path", 470)):
            self.cleanup_tree.heading(column, text=title)
            self.cleanup_tree.column(column, width=width, anchor="w")
        self.cleanup_tree.pack(fill="both", expand=True)
        scrollbar = ttk.Scrollbar(self.cleanup_tree, orient="vertical", command=self.cleanup_tree.yview)
        self.cleanup_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        ttk.Label(self.cleanup_tab, text="Tip: select only the rows you want to remove. Files in use or changed since scanning are skipped.", wraplength=800).pack(anchor="w", pady=(8, 0))

    def _build_duplicate_tab(self) -> None:
        ttk.Label(self.duplicate_tab, text="Find exact duplicate files", font=("TkDefaultFont", 12, "bold")).pack(anchor="w")
        ttk.Label(self.duplicate_tab, text="Choose a folder to scan. Files are hashed locally; no files are moved or removed. Review results yourself.", wraplength=800).pack(anchor="w", pady=(4, 10))
        controls = ttk.Frame(self.duplicate_tab)
        controls.pack(fill="x", pady=(0, 8))
        ttk.Button(controls, text="Choose folder and scan…", command=self.start_duplicate_scan).pack(side="left")
        self.duplicate_tree = ttk.Treeview(self.duplicate_tab, columns=("size", "duplicate", "kept"), show="headings")
        for col, title, width in (("size", "Size", 90), ("duplicate", "Possible duplicate", 390), ("kept", "First matching file (review before action)", 390)):
            self.duplicate_tree.heading(col, text=title)
            self.duplicate_tree.column(col, width=width, anchor="w")
        self.duplicate_tree.pack(fill="both", expand=True)
        ttk.Label(self.duplicate_tab, text="Duplicate detection does not decide which copy is important. This app never deletes duplicates.", wraplength=800).pack(anchor="w", pady=(8, 0))

    def _build_system_tab(self) -> None:
        ttk.Label(self.system_tab, text="Device overview", font=("TkDefaultFont", 12, "bold")).pack(anchor="w")
        self.info = tk.Text(self.system_tab, height=10, wrap="word", state="disabled", relief="flat")
        self.info.pack(fill="x", pady=(6, 12))
        ttk.Button(self.system_tab, text="Refresh system information", command=self.refresh_system_info).pack(anchor="w")
        ttk.Separator(self.system_tab).pack(fill="x", pady=12)
        ttk.Label(self.system_tab, text="Security check", font=("TkDefaultFont", 12, "bold")).pack(anchor="w")
        ttk.Label(self.system_tab, text="Desktop Cleanup is not antivirus software and does not scan for malware. Use your operating system’s trusted security tools.", wraplength=800).pack(anchor="w", pady=5)
        ttk.Button(self.system_tab, text="Open operating-system security guidance", command=self.open_security).pack(anchor="w", pady=4)
        ttk.Label(self.system_tab, text="Startup programs are not modified by this initial version. Keep your operating system and security software up to date.", wraplength=800).pack(anchor="w", pady=(10, 0))

    def scan_cleanup(self) -> None:
        for item in self.cleanup_tree.get_children():
            self.cleanup_tree.delete(item)
        self.rows.clear()
        total_size = 0
        total_files = 0
        roots = cleanup_roots()
        for label, root in roots:
            for path, size, modified in scan_root(root):
                item = self.cleanup_tree.insert("", "end", values=(label, format_bytes(size), datetime.fromtimestamp(modified).strftime("%Y-%m-%d %H:%M"), str(path)))
                self.rows[item] = (path, root, size, modified)
                total_size += size
                total_files += 1
        self.cleanup_total.set(f"{total_files} files · {format_bytes(total_size)}")
        self.status.set(f"Scan complete. Found {total_files} files ({format_bytes(total_size)}) in allow-listed locations. No changes made.")
        if not roots:
            self.status.set("No supported temporary/cache locations were found on this device.")

    def delete_selected(self) -> None:
        selected = self.cleanup_tree.selection()
        if not selected:
            messagebox.showinfo(APP_NAME, "Select one or more files in the scan results first.")
            return
        total = sum(self.rows[item][2] for item in selected if item in self.rows)
        if not messagebox.askyesno(APP_NAME, f"Delete {len(selected)} selected file(s) (about {format_bytes(total)})?\n\nThis cannot be undone. Files that changed, are links, or are outside the scanned location will be skipped."):
            return
        removed = 0
        freed = 0
        skipped = 0
        for item in selected:
            record = self.rows.get(item)
            if not record:
                continue
            path, root, old_size, old_mtime = record
            try:
                if path.is_symlink() or not is_within(path, root) or not path.is_file():
                    skipped += 1
                    continue
                stat = path.stat()
                if stat.st_size != old_size or stat.st_mtime != old_mtime:
                    skipped += 1
                    continue
                path.unlink()
                removed += 1
                freed += old_size
                self.cleanup_tree.delete(item)
                self.rows.pop(item, None)
            except OSError:
                skipped += 1
        self.cleanup_total.set(f"Removed {removed} · {format_bytes(freed)} · skipped {skipped}")
        self.status.set(f"Cleanup finished: removed {removed} file(s), skipped {skipped}.")

    def start_duplicate_scan(self) -> None:
        folder_name = filedialog.askdirectory(title="Choose a folder to scan for duplicates")
        if not folder_name:
            return
        folder = Path(folder_name)
        for item in self.duplicate_tree.get_children():
            self.duplicate_tree.delete(item)
        self.status.set("Scanning for duplicates… Large folders may take a while. No files are changed.")
        def report(count: int) -> None:
            self.duplicate_queue.put(("progress", count))
        def worker() -> None:
            try:
                results = find_duplicates(folder, report)
                self.duplicate_queue.put(("done", results))
            except Exception as exc:  # report a safe user-facing failure
                self.duplicate_queue.put(("error", str(exc)))
        threading.Thread(target=worker, daemon=True).start()
        self.after(150, self._poll_duplicate_results)

    def _poll_duplicate_results(self) -> None:
        try:
            while True:
                kind, value = self.duplicate_queue.get_nowait()
                if kind == "progress":
                    self.status.set(f"Duplicate scan in progress… examined at least {value} files.")
                elif kind == "done":
                    total = 0
                    for path, size, keeper in value:
                        self.duplicate_tree.insert("", "end", values=(format_bytes(size), str(path), str(keeper)))
                        total += size
                    self.status.set(f"Duplicate scan complete. Found {len(value)} duplicate copy/copies ({format_bytes(total)}). No files changed.")
                elif kind == "error":
                    self.status.set("Duplicate scan failed.")
                    messagebox.showerror(APP_NAME, f"Could not complete the scan: {value}")
        except queue.Empty:
            pass
        if self.status.get().startswith("Duplicate scan in progress"):
            self.after(150, self._poll_duplicate_results)

    def refresh_system_info(self) -> None:
        lines = [f"Operating system: {platform.platform()}", f"Architecture: {platform.machine()}", f"Python: {platform.python_version()}"]
        try:
            usage = shutil.disk_usage(Path.home())
            lines.extend([f"Home volume: {format_bytes(usage.free)} free of {format_bytes(usage.total)}", f"Used: {format_bytes(usage.used)}"])
        except OSError:
            lines.append("Disk space: unavailable")
        lines.extend(["", "This is informational only. The app does not run hardware diagnostics, repair disks, or detect malware."])
        self.info.configure(state="normal")
        self.info.delete("1.0", "end")
        self.info.insert("1.0", "\n".join(lines))
        self.info.configure(state="disabled")

    def open_security(self) -> None:
        system = platform.system()
        try:
            if system == "Windows":
                # Open the built-in Windows Security interface; do not start an unrequested scan.
                os.startfile("windowsdefender:")  # type: ignore[attr-defined]
            elif system == "Darwin":
                subprocess.Popen(["open", "x-apple.systempreferences:com.apple.preference.security"])
            else:
                messagebox.showinfo(APP_NAME, "Open your operating system’s security or antivirus application and run a scan using its own instructions.")
                return
            self.status.set("Opened the operating-system security interface. Follow its instructions to run a scan.")
        except (OSError, AttributeError):
            messagebox.showinfo(APP_NAME, "Could not open the security interface automatically. Open Windows Security or macOS System Settings manually and use its security guidance.")


if __name__ == "__main__":
    DesktopCleanupApp().mainloop()
