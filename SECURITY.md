# Security

## Scope

This is a research project. It publishes findings and tools, not firmware images, and has no releases yet.

## Handling device data

- **Backups are personal data.** Storage backups and partition dumps contain personal data and device identifiers. Keep them in protected storage under the ignored `artifacts/` directory or outside the repository, and never publish them.
- **Low-level access is physical access.** Anyone who can put a phone into a low-level download mode can potentially read or rewrite its storage.

## Reporting a problem

There is no private reporting channel yet. Open a [GitHub issue](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues) for problems that do not expose personal data.

Never attach storage backups, partition dumps, device serials, IMEI numbers, or logs that contain them. Redact identifiers from tool output and logcat before posting.
