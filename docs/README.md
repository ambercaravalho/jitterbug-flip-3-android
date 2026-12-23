# Documentation

- **Reference:** [device identity](reference/device-identity.md) collects what is known about the T440G, with each fact marked as observed or inferred. [Host tools](reference/host-tools.md) records the provenance and reviewed behavior of each low-level tool, starting with the vendored mtkclient.
- **Findings:** one record per research or device session in [findings](findings/), starting from the [session template](findings/SESSION_TEMPLATE.md).
- **Runbooks:** none yet. Procedures are added to `runbooks/` only after a finding has established them.

## What is established

- **Platform:** MediaTek, hardware code `0x1209`, which mtkclient identifies as the MT6835 (Dimensity 6100+). Secure boot, SLA and DAA are all enabled. This comes from a read-only preloader handshake in the [mtkclient SoC identification session](findings/2026-12-22-02-mtkclient-soc-identification.md); the [first contact session](findings/2026-12-22-01-t440g-first-contact.md) had only seen the MediaTek USB vendor ID.
- **Firmware:** stock Android 13, `TP1A.220624.014`, signed with `release-keys`.
- **Access:** stock ADB refuses every service with `closed`; stock recovery has no fastboot or sideload entry. The preloader answers read commands for about 2 seconds after USB is plugged into a powered-off phone. After a handshake, the phone stays in the preloader until Power plus Volume Down brings up recovery. No path to partitions or images is known yet.

## Next question

What Download Agent and authentication path would let a T440G with SBC, SLA and DAA enabled read its partition table, and is any of it safe to review? See [issue #1](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues/1). For new device work, follow [AGENTS.md](../AGENTS.md).
