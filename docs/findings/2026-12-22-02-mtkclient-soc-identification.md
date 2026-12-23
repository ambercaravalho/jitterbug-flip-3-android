# 2026-12-22 02: SoC identification with mtkclient

Status: in progress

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

- Device mode and active slot: to be confirmed with the user before the first device step.
- Running OS, build fingerprint, SDK, and ABI: stock Android 13 `TP1A.220624.014`, `release-keys`, per the recovery screen in [session 01](2026-12-22-01-t440g-first-contact.md). Runtime properties are unreadable because ADB refuses every service.
- Exact images currently flashed: never modified by either project; whether they are factory stock is unconfirmed.
- Backup/rollback state: no backup of this phone exists. This session writes nothing, so none is required.
- ADB identity, root state, and required permissions: ADB authorized but every service refused; no root. Neither is needed here.
- Known unresolved symptoms: none.

## Artifacts

- Repository: branch `docs/1-mtkclient-soc-id` from `main` at `6130da2`.
- Tool: vendored mtkclient in [`tooling/vendor/mtkclient/`](../../tooling/vendor/mtkclient/), verified against its `SHA256SUMS` by `tooling/tests/test_vendor.py`. Details are in [host tools](../reference/host-tools.md).
- Host: macOS, libusb 1.0.30 (Homebrew), Python 3.14 in the ignored in-repo `.venv`.
- Captures: ignored `evidence/captures/2026-12-22-02-mtkclient/`. They contain the ME ID, SOC ID and USB serial and are not committed.

## Actions and observations

1. **Action:** host only. Reviewed the mtkclient source at the pinned commit, as summarized above. **Observation:** see the tool review.

## Conclusions

Pending.

## Disproven assumptions

None yet.

## Mistakes and process corrections

None yet.

## Ending state

- Device mode and active slot:
- Running OS/build:
- Partitions or sectors changed:
- Verified rollback path:
- ADB/root/trace access:
- Uncommitted host artifacts:

## Safe next step

Pending.
