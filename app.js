const $ = (selector) => document.querySelector(selector);
const state = { directory: null, files: [], mode: "none", busy: false };
const TEMP_EXTENSIONS = new Set([".tmp", ".temp", ".cache"]);
const MAX_FILES = 10000;

function bytes(value) {
  if (!Number.isFinite(value)) return "—";
  if (value < 1024) return `${value} B`;
  const units = ["KB", "MB", "GB", "TB"];
  let amount = value / 1024;
  let unit = 0;
  while (amount >= 1024 && unit < units.length - 1) { amount /= 1024; unit++; }
  return `${amount.toFixed(1)} ${units[unit]}`;
}
function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
}
function tempCandidate(file) { return TEMP_EXTENSIONS.has((file.name.match(/\.[^.]+$/) || [""])[0].toLowerCase()); }
function isDuplicate(file) { return Boolean(file.duplicateOf); }
function formatDate(ms) {
  if (!ms) return "Unknown";
  try { return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(new Date(ms)); } catch { return "Unknown"; }
}
function showToast(message, duration = 4000) {
  const toast = $("#toast"); toast.textContent = message; toast.classList.add("show");
  clearTimeout(showToast.timer); showToast.timer = setTimeout(() => toast.classList.remove("show"), duration);
}
function setBusy(value) {
  state.busy = value;
  $("#choose-folder").disabled = value;
  $("#rescan").disabled = value || state.mode === "none";
  $("#choose-folder").innerHTML = value ? "Scanning…" : "<span>＋</span> Choose folder";
}
function updateSummary() {
  const visible = state.files.filter(f => $("#include-all").checked || tempCandidate(f));
  const candidates = state.files.filter(tempCandidate).length;
  const duplicates = state.files.filter(isDuplicate).length;
  $("#files-count").textContent = state.files.length ? state.files.length.toLocaleString() : "—";
  $("#cleanup-count").textContent = state.files.length ? candidates.toLocaleString() : "—";
  $("#duplicate-count").textContent = state.files.length ? duplicates.toLocaleString() : "—";
  $("#table-count").textContent = `${visible.length.toLocaleString()} file${visible.length === 1 ? "" : "s"}`;
  $("#scan-summary").textContent = state.files.length ? `${bytes(state.files.reduce((sum, f) => sum + f.size, 0))} inspected` : "No folder selected yet";
  $("#results-subtitle").textContent = state.files.length ? `${candidates} temporary-file candidate(s), ${duplicates} exact duplicate copy/copies. Review before acting.` : "Choose a folder to see its contents.";
  $("#select-candidates").disabled = !state.files.some(tempCandidate) || state.mode !== "directory" || state.busy;
  renderRows();
}
function renderRows() {
  const tbody = $("#file-rows");
  const visible = state.files.filter(f => $("#include-all").checked || tempCandidate(f));
  $("#select-all").checked = false;
  if (!visible.length) {
    tbody.innerHTML = `<tr class="empty-row"><td colspan="6"><span class="empty-icon">⌕</span><strong>${state.files.length ? "No matching files" : "No scan results yet"}</strong><span>${state.files.length ? "Try showing all selected files." : "Choose a folder above to begin."}</span></td></tr>`;
    updateDeleteButton(); return;
  }
  tbody.innerHTML = visible.map((file) => {
    const badge = isDuplicate(file) ? '<span class="status-pill duplicate">Duplicate</span>' : tempCandidate(file) ? '<span class="status-pill candidate">Review</span>' : '<span class="status-pill ordinary">Found</span>';
    return `<tr><td><input class="row-select" type="checkbox" data-id="${escapeHTML(file.id)}" aria-label="Select ${escapeHTML(file.name)}" ${tempCandidate(file) && state.mode === "directory" ? "" : "disabled"}></td><td class="filename">${escapeHTML(file.name)}${isDuplicate(file) ? `<small>Matches ${escapeHTML(file.duplicateOf)}</small>` : ""}</td><td class="path-cell" title="${escapeHTML(file.path)}">${escapeHTML(file.path || "Selected files")}</td><td>${bytes(file.size)}</td><td>${formatDate(file.lastModified)}</td><td>${badge}</td></tr>`;
  }).join("");
  tbody.querySelectorAll(".row-select").forEach(box => box.addEventListener("change", updateDeleteButton));
  updateDeleteButton();
}
function selectedRows() {
  const ids = new Set([...document.querySelectorAll(".row-select:checked")].map(input => input.dataset.id));
  return state.files.filter(file => ids.has(file.id));
}
function updateDeleteButton() {
  const selected = selectedRows();
  const allowed = state.mode === "directory" && state.directory && !state.busy;
  $("#delete-selected").disabled = !allowed || selected.length === 0;
  $("#delete-selected").textContent = selected.length ? `Delete selected (${selected.length})…` : "Delete selected…";
}
async function hashFile(file) {
  if (!crypto.subtle || file.size > 100 * 1024 * 1024) return null;
  try { const digest = await crypto.subtle.digest("SHA-256", await file.arrayBuffer()); return [...new Uint8Array(digest)].map(n => n.toString(16).padStart(2, "0")).join(""); } catch { return null; }
}
async function markDuplicates(files) {
  const groups = new Map();
  for (const file of files) {
    if (!file.file || file.size === 0 || file.size > 100 * 1024 * 1024) continue;
    const list = groups.get(file.size) || []; list.push(file); groups.set(file.size, list);
  }
  for (const group of groups.values()) {
    if (group.length < 2) continue;
    const hashes = new Map();
    for (const item of group) {
      const digest = await hashFile(item.file);
      if (!digest) continue;
      if (hashes.has(digest)) item.duplicateOf = hashes.get(digest);
      else hashes.set(digest, item.path || item.name);
    }
  }
}
async function readDirectory(directory) {
  const found = [];
  async function visit(handle, prefix) {
    for await (const [name, entry] of handle.entries()) {
      if (found.length >= MAX_FILES) return;
      if (name.startsWith(".")) continue;
      const path = prefix ? `${prefix}/${name}` : name;
      if (entry.kind === "directory") { await visit(entry, path); continue; }
      if (entry.kind !== "file") continue;
      try {
        const file = await entry.getFile();
        found.push({ id: crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${found.length}`, name, path, size: file.size, lastModified: file.lastModified, file, handle: entry, parent: handle });
      } catch { /* inaccessible entry: skip */ }
    }
  }
  await visit(directory, "");
  return found;
}
async function scanDirectory() {
  if (!state.directory) return;
  setBusy(true); showToast("Scanning the selected folder locally…", 2500);
  try {
    const permission = await state.directory.queryPermission({ mode: "read" });
    if (permission !== "granted") {
      const requested = await state.directory.requestPermission({ mode: "read" });
      if (requested !== "granted") throw new Error("Folder read permission was not granted.");
    }
    state.files = await readDirectory(state.directory);
    await markDuplicates(state.files);
    updateSummary();
    $("#folder-label").textContent = state.directory.name;
    if (state.files.length >= MAX_FILES) showToast(`Safety limit reached: showing the first ${MAX_FILES.toLocaleString()} files.`, 6000);
    else showToast(`Finished reviewing ${state.files.length.toLocaleString()} files. Nothing was changed.`);
  } catch (error) { showToast(error.message || "Could not scan this folder.", 6000); }
  finally { setBusy(false); updateSummary(); }
}
async function chooseFolder() {
  if (window.showDirectoryPicker) {
    try {
      state.directory = await window.showDirectoryPicker({ mode: "readwrite" });
      state.mode = "directory"; $("#folder-label").textContent = state.directory.name;
      await scanDirectory();
    } catch (error) {
      if (error.name !== "AbortError") showToast(error.message || "Could not open that folder.", 6000);
    }
  } else {
    $("#fallback-folder").click();
  }
}
async function deleteSelected() {
  const selected = selectedRows();
  if (!selected.length || !state.directory) return;
  const total = selected.reduce((sum, item) => sum + item.size, 0);
  const confirmed = window.confirm(`Permanently delete ${selected.length} selected file(s) (${bytes(total)}) from the folder you chose?\n\nThis cannot be undone. Only selected .tmp, .temp, or .cache files are eligible. No duplicate or personal files will be deleted unless they have one of those extensions and you selected them. Continue?`);
  if (!confirmed) return;
  setBusy(true); let removed = 0; let skipped = 0;
  try {
    const permission = await state.directory.requestPermission({ mode: "readwrite" });
    if (permission !== "granted") throw new Error("Write permission was not granted; nothing was deleted.");
    for (const item of selected) {
      if (!tempCandidate(item) || !item.parent || !item.handle) { skipped++; continue; }
      try {
        const latest = await item.handle.getFile();
        if (latest.size !== item.size || latest.lastModified !== item.lastModified) { skipped++; continue; }
        await item.parent.removeEntry(item.handle.name);
        removed++;
      } catch { skipped++; }
    }
    showToast(`Removed ${removed} file(s).${skipped ? ` Skipped ${skipped}.` : ""}`, 6000);
    await scanDirectory();
  } catch (error) { showToast(error.message || "Could not delete selected files.", 6000); }
  finally { setBusy(false); updateSummary(); }
}
$("#choose-folder").addEventListener("click", chooseFolder);
$("#rescan").addEventListener("click", scanDirectory);
$("#delete-selected").addEventListener("click", deleteSelected);
$("#include-all").addEventListener("change", updateSummary);
$("#select-all").addEventListener("change", (event) => {
  document.querySelectorAll(".row-select:not(:disabled)").forEach(box => { box.checked = event.target.checked; }); updateDeleteButton();
});
$("#select-candidates").addEventListener("click", () => {
  document.querySelectorAll(".row-select:not(:disabled)").forEach(box => { const item = state.files.find(file => file.id === box.dataset.id); box.checked = Boolean(item && tempCandidate(item)); }); updateDeleteButton();
});
$("#fallback-folder").addEventListener("change", async (event) => {
  const selected = [...event.target.files];
  state.mode = "files"; state.directory = null;
  state.files = selected.slice(0, MAX_FILES).map((file, index) => ({ id: `${Date.now()}-${index}`, name: file.name, path: file.webkitRelativePath || file.name, size: file.size, lastModified: file.lastModified, file }));
  setBusy(true); await markDuplicates(state.files); setBusy(false);
  $("#folder-label").textContent = selected[0]?.webkitRelativePath?.split("/")[0] || `${selected.length} selected files`;
  $("#rescan").disabled = true;
  updateSummary();
  showToast("Read-only browser mode: this browser cannot delete these files. Nothing was changed.", 6000);
  event.target.value = "";
});
$("#dismiss-notice").addEventListener("click", () => $(".notice").remove());
$("#browser-capability").textContent = window.showDirectoryPicker ? "Folder scan supported · deletion needs extra permission" : "Read-only folder selection in this browser";
updateSummary();
