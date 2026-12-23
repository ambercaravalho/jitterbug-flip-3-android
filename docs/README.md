# Documentation

- **Reference:** [device identity](reference/device-identity.md) collects what is known about the T440G, with each fact marked as observed or inferred. [MediaTek access](reference/mediatek-access.md) documents the MT6835 (`0x1209`) SBC/SLA/DAA gate model, `--stock` vs. exploit paths, and the post-handshake preloader hold. [Firmware sources](reference/firmware-sources.md) catalogs the official TCL GPL source archive and Download Agent sources investigated so far. [Host tools](reference/host-tools.md) records the provenance and reviewed behavior of each low-level tool, starting with the vendored mtkclient.
- **Findings:** one record per research or device session in [findings](findings/), starting from the [session template](findings/SESSION_TEMPLATE.md).
- **Runbooks:** none yet. Procedures are added to `runbooks/` only after a finding has established them.

## What is established

- **Platform:** MediaTek MT6835 (`0x1209`, Dimensity 6100+ family, paired with MT6377 PMIC), with secure boot (SBC), SLA and DAA enabled (`target_config = 0x7`). Hardware code `0x1209` was read directly in the [mtkclient SoC identification session](findings/2026-12-22-02-mtkclient-soc-identification.md) after the [first contact session](findings/2026-12-22-01-t440g-first-contact.md) saw the MediaTek USB vendor ID, and was independently confirmed from TCL's official `OT_T440G_20260324.zip` kernel source (`Linux 5.15.185`, `mt6835.dts`, `mgk_64_k515_defconfig`) in the [DA, authentication, and firmware sourcing session](findings/2026-12-22-03-da-auth-and-firmware-sources.md).
- **Firmware:** stock Android 13, `TP1A.220624.014` (`6FP6-2`), signed with `release-keys` on our unit; later retail builds reach Android 16 (`BP2A.250605.031.A3_AT5B`).
- **Access:** stock ADB refuses every service with `closed`; stock recovery has no fastboot or sideload entry. The preloader answers read commands for about 2 seconds after USB is plugged into a powered-off phone, and holds in its download loop afterward until Power plus Volume Down brings up recovery. Reading the partition table or flash over XML DA requires an external TCL-signed `0x1209` (`0xcb00`-compatible) `DA_BR.bin` via `--loader` (mtkclient's bundled `MTK_DA_V6.bin` has no `0x1209` entry), tested first in `--stock` mode and, only if `DA.SLA` blocks reads and the DA predates November 2024, via `heapbait`.

## Next question

Obtain a TCL-signed `0x1209` (`MT6835`, `0xcb00`-compatible) `DA_BR.bin` and verify it offline with `DAconfig` so the gated read-only GPT attempt in [issue #4](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues/4) can be evaluated. See [issue #1](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues/1) and [firmware sources](reference/firmware-sources.md). For new device work, follow [AGENTS.md](../AGENTS.md).
