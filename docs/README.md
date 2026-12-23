# Documentation

- **Reference:** [device identity](reference/device-identity.md) collects what is known about the T440G, with each fact marked as observed or inferred. [Host tools](reference/host-tools.md) records the provenance and reviewed behavior of each low-level tool, starting with the vendored mtkclient.
- **Findings:** one record per research or device session in [findings](findings/), starting from the [session template](findings/SESSION_TEMPLATE.md).
- **Runbooks:** none yet. Procedures are added to `runbooks/` only after a finding has established them.

## What is established

- **Platform:** the [first contact session](findings/2026-12-22-01-t440g-first-contact.md) never saw Qualcomm EDL. At power-on the phone exposed the MediaTek preloader port `0e8d:2000` on three separate boots, so it is very likely MediaTek. The SoC model is not identified.
- **Firmware:** stock Android 13, `TP1A.220624.014`, signed with `release-keys`.
- **Access:** stock ADB refuses every service with `closed`; stock recovery has no fastboot or sideload entry. No software-only path to properties, partitions or images is known.

## Next question

Which SoC does the T440G use, and what secure-boot configuration does its preloader report? See [issue #1](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues/1). For new device work, follow [AGENTS.md](../AGENTS.md).
