# 🧹 Desktop Cleanup

> **A careful, cross-platform desktop maintenance assistant—built to help you understand what is taking up space and make safer cleanup choices.**

Desktop Cleanup is an in-progress project for maintaining Windows PCs and Intel-based Macs. The goal is to make routine cleanup approachable: scan first, explain findings clearly, and let you decide what happens next.

> [!IMPORTANT]
> **Project status: early-stage / planning.** This repository currently contains the project README only. The application, installers, automatic cleanup, antivirus integrations, and compatibility across the listed operating systems have **not** been implemented or verified yet. Do not treat this project as an available cleaner or security product until working releases and documentation are published here.

## ✨ The idea

A small, understandable desktop utility that can help with everyday housekeeping without silently removing personal files or pretending to replace dedicated security software. The intended experience is simple:

1. **Scan** for selected cleanup and maintenance opportunities.
2. **Review** an explanation of each finding and its potential effect.
3. **Choose** what to clean, skip, or investigate further.
4. **Apply** only the actions you approved, with clear progress and results.

Automation should be optional and bounded by settings you can inspect and change.

## 🎯 Intended platforms

The project is intended to explore support for:

- **Windows 10 and Windows 11 on 64-bit PCs**
- **Intel iMacs from 2013 through 2019**, subject to their installed macOS version and exact model

Compatibility is a development goal, **not a promise of current support**. Mac model years and macOS versions do not map one-to-one, and Apple’s supported OS range varies by model. Older operating systems can also lack security updates or modern development dependencies. The project will need to establish and test minimum versions before publishing compatible builds.

The app should detect the current operating system and show a useful compatibility warning if a device is outside its tested range. A device that cannot safely support the app should not be encouraged to install it.

## 🧰 Planned feature set

These are proposed features, not features available in a released build.

### Cleanup and storage

- Find common temporary files and application caches where cleanup is safe and supported.
- Inspect the system trash or Recycle Bin and let you review it before emptying.
- Estimate how much space selected cleanup actions may recover.
- Exclude selected folders and preserve personal files by default.
- Explain what a category contains and what removing it may affect.

### File organization

- Identify possible duplicate files for review; do not remove duplicates automatically.
- Offer organization suggestions without moving or renaming files until you approve them.
- Make it easy to exclude folders, file types, and locations from scans.

### Startup and maintenance

- Show startup items using the operating system’s supported mechanisms, where available.
- Explain the impact of disabling an item and provide a way to restore changes when feasible.
- Present basic disk-space and system information.
- Offer maintenance guidance appropriate to the operating system rather than running opaque “one-click optimizations.”

### Security handoff

- Provide links or instructions to the security tools already available on the device, such as Microsoft Defender on Windows.
- Explain that macOS includes built-in security technologies, but this app is not an antivirus engine.
- Never claim that a cleanup scan detects or removes all viruses. A real malware scan would require a separately designed, trusted security integration.

## 🛡️ Safety principles

Safety is a core product requirement, not an optional setting.

- **Preview before destructive actions.** No silent deletion of user files.
- **No broad automatic deletion.** Cleanup targets must be narrowly defined and appropriate for the detected OS.
- **Protect personal data.** Downloads, documents, photos, and other personal folders are not cleanup targets by default.
- **Use least privilege.** Do not request administrator access unless a clearly explained feature genuinely requires it.
- **Make changes explainable.** Show what will change, why, and the expected result before applying it.
- **Handle errors safely.** If a scan or action fails, report it and avoid guessing or continuing with unsafe assumptions.
- **No scare tactics.** Do not invent threats, exaggerated performance claims, or misleading “health scores.”
- **No security promises.** This project is not a substitute for OS updates, backups, or reputable endpoint protection.

## 🔐 Privacy goals

The intended design is local-first: file scans and cleanup decisions should happen on the device. The project should not upload file names, file contents, or scan results by default. If any future feature needs network access or telemetry, it must be disclosed, minimized, and documented before use. Users should be able to understand and control what information leaves their computer.

These are goals for future implementation; they are not a claim about a currently released application.

## 📦 Downloads

There are **no official installers or application downloads yet**. When builds are available, this section should link to releases published in this repository and identify:

- Supported Windows and macOS versions and hardware
- Installer type and architecture
- Version number and release notes
- Checksums and signing/notarization information, where available
- Known limitations and safe uninstall instructions

Avoid downloading purported builds from unrelated websites. Until an official release is published here, there is nothing to install from this project.

## 🧑‍💻 Development status

This repository is at the documentation/planning stage. No programming language, UI framework, packaging system, or build instructions have been selected yet. Consequently, there are currently no source-code setup steps, tests, or working installers to provide.

A sensible development sequence would be:

1. Choose a maintainable cross-platform technology and define minimum supported OS versions.
2. Build a read-only system and cleanup scan with clear, testable target rules.
3. Add a review screen and explicit confirmation for every action that can remove or change data.
4. Add exclusions, error handling, and safe restoration where possible.
5. Test on representative Windows and Mac hardware/OS versions, including low-resource machines.
6. Package, sign, document, and publish platform-specific releases only after testing.

## 🗺️ Roadmap

- [ ] Define project scope and user-safety requirements
- [ ] Select the implementation language and cross-platform UI approach
- [ ] Confirm minimum supported macOS versions and exact iMac model coverage
- [ ] Create a read-only system information and cleanup scan
- [ ] Implement a review-before-action workflow
- [ ] Add cleanup categories with OS-specific safeguards
- [ ] Add duplicate-file review and organization suggestions
- [ ] Add startup-item inspection and reversible controls where supported
- [ ] Add security-tool handoff and accurate security guidance
- [ ] Add automated tests and compatibility testing
- [ ] Publish signed/notarized or otherwise verifiable installers and release notes

## 🤝 Contributing

Contributions and feedback are welcome. Before proposing cleanup behavior, please consider whether it could remove user data, break an application, require elevated privileges, or behave differently across OS versions. Any feature that changes or deletes files should include clear explanations, conservative defaults, and tests for the conditions in which it must do nothing.

For bug reports or feature ideas, open an issue in this repository and include the operating system version, device model where relevant, steps to reproduce, and expected behavior. **Do not attach private files, sensitive paths, or personal data.**

## ⚠️ Disclaimer

Desktop Cleanup is an early-stage software project and is not currently a released product. Nothing in this repository should be relied on to clean, repair, optimize, or secure a computer. Keep backups, install operating-system security updates where available, and use trusted security software. Any future release should be evaluated on a non-critical or backed-up system before use.

---

<p align="center"><strong>Clean thoughtfully. Review first. Stay in control. 🧹</strong></p>
