# T440G device identity

Everything here comes from the [first contact session](../findings/2026-12-22-01-t440g-first-contact.md) on one phone. Each fact is marked **observed** (seen directly) or **inferred** (best explanation of observations). Update this page from later findings; do not copy facts from the T440W.

## Names

- Marketed as the Jitterbug Flip 3; model `T440G` (observed, ADB banner).
- USB strings: manufacturer `TCL`, product `Jitterbug flip3` (observed).
- Device codename `GFlip_5G_BBH` (observed, ADB banner); the recovery fingerprint shows the product name as `GFlip_5G_BBH13` as read from the screen (observed; exact separators unconfirmed).

## Platform

- Very likely a MediaTek SoC (inferred): at power-on the phone briefly enumerates as `0e8d:2000`, the MediaTek preloader port, before Android's USB device appears (observed on three boots).
- It never enumerated as Qualcomm EDL `05c6:9008` by any route tried (observed).
- SoC model, secure-boot configuration, storage type and partition layout: unknown.

## Firmware

- Stock Android 13, build ID `TP1A.220624.014`, `user` build signed with `release-keys` (observed from the recovery screen; Android version inferred from the build ID).
- Runtime properties (fingerprint, ABI, slot, verified boot state) could not be read; see ADB below.

## USB identities

| Mode | USB ID | Interfaces |
| --- | --- | --- |
| Android, first connection | `1bbb:0c01` | not captured |
| Android, after replug | `1bbb:0167` | PTP and ADB |
| Power-on preloader window, a few seconds | `0e8d:2000` | not opened |
| Info page, recovery main menu | none | none |

## Access paths

- **ADB:** the host key is accepted and the phone is listed as `device`, but every service (shell, exec, file sync, reverse, `reboot edl`) fails with `closed` (observed).
- **Both volume keys, or Volume Up, at power-on:** a static page showing IMEI and model information, no menu, no USB device (observed).
- **Volume Down at power-on:** Android Recovery with only "Reboot system now", "Wipe data/factory reset" and "Power off"; no USB device from the main menu (observed).
- **Leaving recovery:** "Reboot system now" returns to Android (observed).
