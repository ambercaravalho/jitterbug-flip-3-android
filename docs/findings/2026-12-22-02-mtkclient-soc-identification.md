# 2026-12-22 02: SoC identification with mtkclient

Status: complete

Tracking issue: [#1](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues/1).

## Objective

Which MediaTek SoC does the T440G use, and what secure-boot configuration (SBC, SLA, DAA and memory access authorization) does its preloader report? Nothing is written to the phone's storage or registers.

## Why this approach

The [first contact session](2026-12-22-01-t440g-first-contact.md) saw the MediaTek preloader port `0e8d:2000` at power-on on three boots, but never opened it. Stock ADB refuses every service and stock recovery has no fastboot or sideload, so the preloader is the only interface known to answer identity questions without writing anything. The MediaTek preloader protocol has fixed read commands for the hardware code (`GET_HW_CODE`), the target configuration (`GET_TARGET_CONFIG`), versions and the ME ID. The community tool [mtkclient](https://github.com/bkerler/mtkclient) implements them, and its `gettargetconfig` command issues only those after a handshake.

[AGENTS.md](../../AGENTS.md) requires a new low-level tool to be reviewed, with its version and source hash recorded, before first use, and every preloader interaction to be read-only and confirmed with the user. So this session records the rationale and the source review, and vendors a pinned, hash-manifested copy of the tool into the repository so others can repeat it, before the phone is connected.

## Tool review (before first use)

Reviewed: mtkclient release `v2.1.4.1`, commit `5a863eece86fcaa97cb8325cf747e0aae3c307e4`, GPL-3.0. Provenance, hashes and the vendored subset are in [host tools](../reference/host-tools.md).

- **Observation:** `gettargetconfig` in `mtkclient/Library/mtk_main.py` calls `mtk.preloader.init()` and then `get_target_config()`, then closes the port. It does not call `crasher()`, the path that deliberately crashes the preloader into BROM. It uploads no Download Agent and issues no storage command.
- **Observation:** `preloader.init()` in `mtk_preloader.py` runs the sync handshake, then `GET_HW_CODE`, `GET_TARGET_CONFIG`, `GET_BL_VER`, `GET_VERSION`, `get_hw_sw_ver` and `get_meid`. It also runs `get_socid` if `--socid` is given or the chip's DA mode is XML. All of these are read commands.
- **Observation:** by default, `preloader.init()` also calls `setreg_disablewatchdogtimer`, which writes the SoC watchdog register with `write32`. `--skipwdt` (`config.skipwdt`) skips it. **Decision:** run with `--skipwdt`. The write is volatile and does not touch storage, but it is still a write over the preloader, which the device gates forbid. The cost is that the preloader's watchdog may reset the phone during the session, which is harmless.
- **Observation:** `handle_sla` sends SLA challenge responses from built-in keys only when `is_brom` is true. In preloader mode it returns immediately without sending anything.
- **Observation:** host side effects. `init()` deletes a `.state` file and writes `hwparam.json` (ME ID and SOC ID, both unique per device) in the current directory. `--debugmode` writes `logs/log.txt`. **Decision:** run from inside the ignored `evidence/captures/` tree, and do not copy the ME ID or SOC ID into the repository.
- **Observation:** the dependencies on this path are pure Python (`pyusb`, `pyserial`, `colorama`, `pycryptodome`, `pycryptodomex`). The PySide6, fusepy, capstone and keystone imports are either inside `try` blocks or in modules this path never imports (`asmtools.py`, `gui/`).
- **Observation:** `DAconfig.__init__` (`mtkclient/Library/DA/daconfig.py`) scans the `Loader/` directory for Download Agents. If that directory is missing, `os.walk` yields nothing and no DA is parsed. `gettargetconfig` never uses a DA, so a copy without the proprietary DA and preloader binaries is enough.
- **Decision:** no other mtkclient command runs in this session, and `--crash` is never passed.

## Stop conditions

Stop, power the phone off and record what happened if any of these occur: output mentioning a crash, payload, exploit, DA upload or BROM mode; a USB ID other than `0e8d:2000`, `1bbb:0c01` or `1bbb:0167`; a request for an auth or cert file; or any error the review above does not explain. A retry that changes the transport (`--serialport`) or adds a vendored file is a separate step, confirmed with the user first.

## Starting state

- Device mode and active slot: at 16:48:21 PST, booted to Android and connected over USB, per the user. The host saw `1bbb:0167` (vendor `TCL`, product `Jitterbug flip3`), and `adb devices -l` listed it as an authorized `device` (`product:T440G model:T440G device:GFlip_5G_BBH`). Active slot unknown.
- Running OS, build fingerprint, SDK, and ABI: stock Android 13 `TP1A.220624.014`, `release-keys`, per the recovery screen in [session 01](2026-12-22-01-t440g-first-contact.md). Runtime properties are unreadable because ADB refuses every service.
- Exact images currently flashed: never modified by either project; whether they are factory stock is unconfirmed.
- Backup/rollback state: no backup of this phone exists. This session writes nothing, so none is required.
- ADB identity, root state, and required permissions: ADB authorized but every service refused; no root. Neither is needed here.
- Known unresolved symptoms: none.

## Artifacts

- Repository: branch `docs/1-mtkclient-soc-id` from `main` at `6130da2`.
- Tool: vendored mtkclient in [`tooling/vendor/mtkclient/`](../../tooling/vendor/mtkclient/), verified against its `SHA256SUMS` by `tooling/tests/test_vendor.py`. Details are in [host tools](../reference/host-tools.md).
- Host: macOS, libusb 1.0.30 (Homebrew), Python 3.14 in the ignored in-repo `.venv`.
- Captures: ignored `evidence/captures/2026-12-22-02-mtkclient/`. They contain the ME ID, SOC ID and USB serial and are not committed. The poller used from step 5 onward is committed as [`tooling/scripts/passive-usb-poll.sh`](../../tooling/scripts/passive-usb-poll.sh), with the same parsing logic and the output directory as an argument.

## Actions and observations

1. **Action:** host only. Reviewed the mtkclient source at the pinned commit, as summarized above. Vendored the subset, checked all 86 files against a fresh git checkout of the commit, installed the pinned dependencies, and ran `mtk.py gettargetconfig --help` with no phone connected. **Observation:** the help text printed after `fuse library not installed` (an expected, guarded import), and no files were created outside `__pycache__`.
2. **Action:** host only. Checked how the vendored USB layer opens the port on macOS. **Observation:** `Port.py` uses `UsbClass(devclass=10)`, so mtkclient claims the CDC data interface. On `darwin`, `usblib.py` asks pyusb for a backend named `libusb-1.0.so`, which does not load on macOS (`get_backend` returns `None`). pyusb's default discovery then finds Homebrew's `/opt/homebrew/lib/libusb-1.0.dylib`. **Inference:** mtkclient will run on pyusb's default libusb 1.0.30 backend, not its explicitly configured one.
3. **Action:** passive capture, approved by the user. A host script polled `ioreg -p IOUSB -l` every 0.3 s, never opening a device. The user unplugged the phone, powered it off and plugged USB into the powered-off phone with no buttons held. **Observation:** the phone left the bus at 16:49:10. A device with product ID `0x2000` was present from 16:49:48 to 16:49:50, then nothing, then `0e8d:2046` from 16:49:59. The user saw the off-mode charging screen. No snapshot of the `0x2000` device was saved, because the script only saved snapshots for IDs starting with `0e8d:` and its parser printed this device's vendor as `0000`. See the process mistakes below.
4. **Action:** host only, while the phone was in off-mode charging. Read the interface registry (`ioreg -r -c IOUSBHostInterface`). **Observation:** `0e8d:2046`, vendor `TCL`, product `T440G`, `bcdDevice` 0x0223, with a serial number string (kept in the ignored capture). It exposes only a USB Audio Class control interface and a MIDI streaming interface (`MIDI function`), bound by macOS's `AppleUSBAudio`.
5. **Action:** replaced the poller with one that pairs IDs within each registry entry and saves a snapshot whenever the device set changes. The user repeated step 3 from off-mode charging: unplug, wait until dark, plug in with no buttons held. **Observation:** off at 16:51:02, `0e8d:2000` from 16:51:08 to 16:51:10 (10 polls), nothing, then `0e8d:2046` from 16:51:19 with the charging screen. The snapshot from 16:51:08 shows vendor string `MediaTek`, product string `MT65xx Preloader`, `bcdDevice` 0x0100, `bcdUSB` 0x0210, device class 2 (CDC), no serial number string (`iSerialNumber` 0), and one configuration. Its two interfaces are `CDC ACM Comm Interface` (class 2/2/1, one endpoint, bound by macOS `AppleUSBACMControl`) and `CDC ACM Data Interface` (class 10, two endpoints; macOS's `AppleUserECM` was still probing it and had not registered).
6. **Inference:** the preloader is up for about 2 seconds when a powered-off phone is plugged in with no buttons, then continues into off-mode charging. mtkclient has to be waiting before the cable goes in. The data interface it claims is not held by a macOS driver at that moment.
7. **Action:** the handshake, approved by the user. With the phone in off-mode charging, the poller running and mtkclient started at 16:53:01 from the ignored capture directory, the user unplugged the phone, waited until it was dark and plugged it in with no buttons held. Command: `.venv/bin/python tooling/vendor/mtkclient/mtk.py gettargetconfig --skipwdt --debugmode`. **Observation:** `0e8d:2000` appeared at 16:53:25, and mtkclient detected it and exited at 16:53:26 (24.6 s after start). Its kernel-driver detach on interface 0 failed with `[Errno 13] Access denied`, which mtkclient treats as non-fatal. The debug log lists the bytes it sent after the sync handshake: `fd` (hardware code), `d8` twice (target config), `fe` three times (bootloader version), `ff` (BROM version), `fc` (hardware and software version), `e1` (ME ID) and `e7` (SOC ID). There was no `d4` (`write32`), no DA traffic and no SLA exchange. Results:
   - Hardware code `0x1209`, which mtkclient's table names `MT6835V/ZA` (MediaTek Dimensity 6100+), in "regular mode", not IoT.
   - Hardware subcode `0x8a00`, hardware version `0xcb00`, software version `0x0`.
   - Bootloader version byte `0x03` (a BROM echoes `0xfe`), so mtkclient was talking to the preloader. The BROM version read returned `0xff`.
   - Target config `0x7`: SBC, SLA and DAA enabled (mtkclient's `SWJTAG enabled` line is derived from the same bits). EPP, root cert, memory read auth, memory write auth and command `0xC8` blocking were all off.
   - The ME ID (16 bytes) and SOC ID (32 bytes) were read. They are kept only in the ignored capture, because the debug log prints them in full.
8. **Observation:** after mtkclient exited, the phone did not go on to off-mode charging. `0e8d:2000` dropped at 16:53:44, returned at 16:53:49, dropped at 16:54:11 and returned at 16:54:16, then stayed up. The user reported a black screen.
9. **Action:** recovery, one step at a time with the user. The user unplugged USB (the host saw it leave at 16:55:37). **Observation:** the screen stayed black. **Action:** with USB unplugged, the user held the power key for up to about 15 seconds and let it sit for a minute. **Observation:** still black, nothing appeared.
10. **Action:** with mtkclient not running and a new poller started, the user plugged USB back in with no buttons held. **Observation:** `0e8d:2000` appeared at 16:57:42 and stayed up (more than 25 seconds, against 2 seconds in step 5), with the same descriptor (`MT65xx Preloader`, `bcdDevice` 0x0100). This time macOS bound both `AppleUSBACMControl` and `AppleUSBACMData`. The screen stayed black. **Inference:** the phone is held in the preloader's USB download loop whenever USB power is present, instead of continuing to charging or Android. A power-key hold of up to 15 seconds did not leave it. **Hypothesis (unverified):** after a host handshake, this preloader either stays in its download loop until a hardware reset, or keeps a download flag across resets. Either way, the read commands above would not have changed storage.
11. **Action:** the user unplugged USB (the host saw it leave at 16:59:18), held the power key alone for a full 30 seconds, released it, waited 5 seconds and pressed power for 3 seconds. **Observation:** still black after about a minute. A search of mtkclient's upstream issues for stuck-in-preloader and `gettargetconfig` reports found no matching case. **Inference:** the two drop-and-return cycles of about 20 seconds in step 8 fit watchdog resets in a preloader whose watchdog was left running (`--skipwdt`). Black with no USB and an immediate, persistent `0e8d:2000` with USB fit a preloader that waits for a download tool, rather than a phone that is simply off. That is not established. A depleted battery would also explain a black screen without USB.
12. **Action:** with USB unplugged, the user held Power and Volume Down together. **Observation:** the phone booted into Android Recovery, the same menu as in [session 01](2026-12-22-01-t440g-first-contact.md). The user chose "Reboot system now" ("Wipe data/factory reset" was not selected), the phone reached the Android home screen, and the user plugged it into the Mac. The host saw `1bbb:0c01` at 17:03:38 and `1bbb:0167` from 17:03:39. `adb devices -l` listed an authorized `device` (`product:T440G model:T440G device:GFlip_5G_BBH`), and `adb shell getprop ro.build.fingerprint` failed with `error: closed`, the same as at the start. **Inference:** the battery was not flat, and the boot chain from preloader to Android is intact. Which part of the Power and Volume Down hold released the phone is not established: a PMIC reset from the key combination, or an ordinary power-on with the recovery key held.
13. **Action:** host only. Read mtkclient's chip table entry for `0x1209` (`mtkclient/config/brom_config.py`). **Observation:** `name="MT6835V/ZA"`, `description="MTK Dimensity 6100+"`, `damode=DAmodes.XML`, `dacode=0x1209`, `meid_addr` and `socid_addr` set. There is no BROM exploit `loader` (it is commented out), and the `blacklist` and `cqdma_base` entries are commented out. **Inference:** the SOC ID was read because the chip is in XML DA mode, as the review predicted. mtkclient has no ready-made BROM payload for this SoC.

## Conclusions

- The T440G is a MediaTek SoC with hardware code `0x1209`, identified by mtkclient as the MT6835 (Dimensity 6100+), hardware subcode `0x8a00`, hardware version `0xcb00`. This confirms the MediaTek inference of [session 01](2026-12-22-01-t440g-first-contact.md), using the SoC's own answer instead of the USB vendor ID. The marketing name comes from mtkclient's table, not from the phone.
- Secure boot (SBC), SLA and DAA are all enabled (target config `0x7`); memory read and write authorization are not. Any Download Agent path to storage therefore needs a DA that the SoC accepts and passes DAA, plus whatever SLA handling the DA stage requires. Planning that path is a separate review.
- The preloader answers read commands over `0e8d:2000` (`MT65xx Preloader`, CDC ACM, `bcdDevice` 0x0100) for about 2 seconds after a powered-off phone is plugged in with no buttons. Off-mode charging enumerates as `0e8d:2046`, exposing only a USB MIDI function.
- After this read-only handshake the phone did not return to charging or Android by itself. It stayed black, held in the preloader whenever USB power was present, until Power plus Volume Down brought it to recovery and "Reboot system now" restored it. This is a recoverability cost of the handshake on this phone, not evidence of any write. It has been seen once.
- mtkclient `v2.1.4.1` runs unpatched on macOS with pyusb's default libusb backend. Its macOS backend lookup fails harmlessly, and its kernel-driver detach is refused without consequence.

## Disproven assumptions

- "After a read-only `gettargetconfig` the preloader times out and the phone continues booting, as it does when nothing talks to it." Not so on this phone. It stayed in the preloader and needed a hardware key combination to leave.
- "Holding the power key for 10 to 30 seconds resets a phone held in the preloader" (mtkclient's own hint). It did not here: neither a 15-second nor a 30-second hold with USB unplugged brought the screen on.

## Mistakes and process corrections

- On the first passive capture, the poller paired `idVendor` and `idProduct` across registry entries and saved snapshots only for IDs starting with `0e8d:`. The preloader entry was printed as `0000:2000` and its descriptor was not saved, which cost the user one extra power cycle. Guardrail: the poller now parses each registry entry separately and snapshots on any change in the device set, so a capture no longer depends on parsing the vendor ID correctly.
- The first outcome question went out together with the instructions, and the answer arrived before the physical step: the log shows the phone was unplugged only afterwards. Guardrail: phrase outcome questions so they are answered after the step is done, and check each reported outcome against the host log.

- The tool review covered which commands mtkclient sends, but not what the preloader does after the host disconnects. The session plan expected the phone to return to charging and offered "hold Power about 10 seconds" as the only recovery, which turned out wrong. Guardrail: before a preloader or BROM interaction, list the known ways back to Android for this phone (here: Power plus Volume Down to recovery, then "Reboot system now"), and treat "phone stays in preloader" as an expected outcome, not a surprise.
- The debug log (`--debugmode`) prints the ME ID and SOC ID as raw `RX:` hex, not only on the labelled lines, so masking the labelled lines does not redact them. They were displayed in the operator's terminal output during analysis, but never written to the repository. Guardrail: filter `RX:` lines of 32 or more hex characters when quoting mtkclient debug output, and grep the diff for both values before committing.

## Ending state

- Device mode and active slot: booted to stock Android, connected to the Mac as `1bbb:0167` at 17:03:39 PST, ADB authorized. Active slot unknown.
- Running OS/build: stock T440G Android 13 `TP1A.220624.014` per session 01. The runtime fingerprint is still unreadable over ADB (`error: closed`).
- Partitions or sectors changed: none. Only preloader read commands were sent (`fd`, `d8`, `fe`, `ff`, `fc`, `e1`, `e7`). No `write32`, DA upload, crash or storage command was issued, and recovery's wipe option was not selected.
- Verified rollback path: not needed; nothing was written. A phone left in the preloader after a handshake was returned to Android with Power plus Volume Down to recovery, then "Reboot system now" (seen once). No backup of this phone exists.
- ADB/root/trace access: ADB transport authorized, every service refused with `closed`; no shell, no root.
- Uncommitted host artifacts: ignored `evidence/captures/2026-12-22-02-mtkclient/`: the poller script and logs (`02-poll.txt`, `06-poll.txt`, `07-poll.txt`, `09-poll.txt` and their snapshots), the off-mode charging interface dump, `08-mtk/mtk-gettargetconfig.txt`, `08-mtk/logs/log.txt` and `08-mtk/hwparam.json` (ME ID and SOC ID), and the start and end ADB records. The in-repo `.venv` is also ignored.

## Safe next step

Plan the partition-layout read without touching the phone. Find out which Download Agent and authentication path an MT6835 with SBC, SLA and DAA enabled would need in XML DA mode. Candidates are the stock TCL DA from a T440G firmware package, mtkclient's generic V6 DA with its documented exploits, or a vendor flash-tool configuration. Then review that DA path in mtkclient the same way `gettargetconfig` was reviewed, and vendor only what it needs. A no-device cross-check of the SoC (FCC filing photos or a teardown naming the MT6835) can run in parallel. Before any further preloader session, plan for the phone staying in the preloader and use Power plus Volume Down as the known way out.
