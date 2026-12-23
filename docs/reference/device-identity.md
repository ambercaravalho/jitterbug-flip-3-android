# T440G device identity

Everything here comes from the [first contact session](../findings/2026-12-22-01-t440g-first-contact.md), the [mtkclient SoC identification session](../findings/2026-12-22-02-mtkclient-soc-identification.md), and the [DA, authentication, and firmware sourcing session](../findings/2026-12-22-03-da-auth-and-firmware-sources.md) on one phone. Each fact is marked **observed** (seen directly) or **inferred** (best explanation of observations). Update this page from later findings; do not copy facts from the T440W.

## Names

- Marketed as the Jitterbug Flip 3; model `T440G` (observed, ADB banner).
- USB strings: manufacturer `TCL`, product `Jitterbug flip3` in Android and `T440G` in off-mode charging (observed).
- Device codename `GFlip_5G_BBH` (observed, ADB banner); the recovery fingerprint shows the product name as `GFlip_5G_BBH13` as read from the screen (observed; exact separators unconfirmed).

## Platform

- MediaTek MT6835 (`MT6835V/ZA`, Dimensity 6100+ family) with hardware code `0x1209`, hardware subcode `0x8a00`, hardware version `0xcb00`, software version `0x0`, in XML DA mode (observed from preloader replies to mtkclient `gettargetconfig` in [session 02](../findings/2026-12-22-02-mtkclient-soc-identification.md) and independently confirmed in [session 03](../findings/2026-12-22-03-da-auth-and-firmware-sources.md) from TCL's official `OT_T440G_20260324.zip` GPL kernel release: `Linux 5.15.185`, `mgk_64_k515_defconfig`, `mt6835.dts`, and `mt6835_6377.dtsi` with matching `watchdog@1c007000`, `sej@1000a000`, `dxcc_sec@10210000`, `efuse@11c10000`, `uart0@11001000` and `uart1@11002000` peripheral addresses and MT6377 PMIC).
- Target config `0x7`: secure boot (SBC), SLA and DAA enabled; SWJTAG, memory read and write authorization, root cert requirement and EPP off, and command `0xC8` not blocked (observed; see [MediaTek access](mediatek-access.md)).
- It never enumerated as Qualcomm EDL `05c6:9008` by any route tried (observed).
- Storage type and partition layout: unknown on the live unit; `mt6835.dts` defines both `mmc0: mmc@11230000` (eMMC) and `ufshci: ufshci@112b0000` (UFS) at the SoC level (observed).

## Firmware

- Stock Android 13, build ID `TP1A.220624.014`, `user` build signed with `release-keys` (observed from the recovery screen; Android version inferred from the build ID).
- Runtime properties (fingerprint, ABI, slot, verified boot state) could not be read; see ADB below.

## USB identities

| Mode | USB ID | Interfaces |
| --- | --- | --- |
| Android, first connection | `1bbb:0c01` | not captured |
| Android, after replug or reboot | `1bbb:0167` | PTP and ADB |
| Preloader, about 2 s after plugging in a powered-off phone | `0e8d:2000`, `MediaTek` / `MT65xx Preloader`, `bcdDevice` 0x0100, no serial | CDC ACM comm and CDC data |
| Off-mode charging | `0e8d:2046`, `TCL` / `T440G`, `bcdDevice` 0x0223 | USB audio control and MIDI streaming only |
| Info page, recovery main menu | none | none |

## Access paths

- **ADB:** the host key is accepted and the phone is listed as `device`, but every service (shell, exec, file sync, reverse, `reboot edl`) fails with `closed` (observed).
- **Preloader:** with mtkclient already waiting, plugging USB into a powered-off phone with no buttons held gives a working preloader handshake that answers read commands (observed). See [host tools](host-tools.md) for the reviewed commands.
- **After a preloader handshake:** the phone stayed black and held in the preloader whenever USB power was present. Power-key holds of 15 and 30 seconds did not release it, but holding Power and Volume Down booted recovery, and "Reboot system now" returned it to Android (observed once; explained in [MediaTek access](mediatek-access.md) as normal V6 preloader download-loop behavior when `--skipwdt` is used without a BROM exploit).
- **Both volume keys, or Volume Up, at power-on:** a static page showing IMEI and model information, no menu, no USB device (observed).
- **Volume Down at power-on:** Android Recovery with only "Reboot system now", "Wipe data/factory reset" and "Power off"; no USB device from the main menu (observed).
- **Leaving recovery:** "Reboot system now" returns to Android (observed).
