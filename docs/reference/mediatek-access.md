# MediaTek MT6835 (`0x1209`) access and authentication model

This page documents how MediaTek's V6 boot chain and XML Download Agent (DA) protocol gate storage access on the T440G (`MT6835V/ZA`, hardware code `0x1209`, hardware version `0xcb00`, subcode `0x8a00`), and how the vendored [mtkclient](host-tools.md) (`v2.1.4.1`, commit `5a863ee`) interacts with each gate. All facts come from [session 02](../findings/2026-12-22-02-mtkclient-soc-identification.md) and [session 03](../findings/2026-12-22-03-da-auth-and-firmware-sources.md).

## Target configuration on the T440G

In [session 02](../findings/2026-12-22-02-mtkclient-soc-identification.md), `gettargetconfig` in preloader mode (`0e8d:2000`, bootloader version byte `0x03`) returned `0x7`:

| Bit | Mask | Flag | T440G (`0x7`) | Meaning |
| --- | --- | --- | --- | --- |
| 0 | `0x01` | `SBC` | `True` | Secure Boot Control enabled in hardware fuses |
| 1 | `0x02` | `SLA` | `True` | Serial Link Authorization flag set |
| 2 | `0x04` | `DAA` | `True` | Download Agent Authentication enabled (`DA1` signature verified) |
| 3 | `0x08` | `SWJTAG` | `False` | Software JTAG (note: mtkclient `v2.1.4.1` had a bitmask bug testing `0x6` instead of `0x8`, fixed in upstream `main`) |
| 4 | `0x10` | `EPP` | `False` | EPP_PARAM after EMMC_BOOT/SDMMC_BOOT |
| 5 | `0x20` | `CERT` | `False` | Root certificate (`send_root_cert`) required |
| 6 | `0x40` | `MEMREAD` | `False` | Memory read (`0xD0`) authorization required |
| 7 | `0x80` | `MEMWRITE` | `False` | Memory write (`0xD4`) authorization required |
| 8 | `0x100` | `CMD_C8` | `False` | Command `0xC8` blocked |

## Three-gate model for reading storage

On an `0x1209` (`DAmodes.XML`) device, the preloader does not expose raw flash read commands. To read the GPT or any partition, the host must upload a two-stage Download Agent (`DA1` in SRAM at `0x2000000`, then `DA2` in DRAM at `0x40000000`) from a MediaTek V6 `DA_BR.bin` container.

### Gate 1: `DA1` lookup and DAA signature check (`SEND_DA`, `0xD7`)

1. **Loader lookup (`daconfig.py`):** mtkclient's bundled `MTK_DA_V6.bin` does not contain an entry for hardware code `0x1209` (its supported hardware codes are `0x907`, `0x992`, `0x1066`, `0x1129`, `0x1172`, `0x1208`, `0x1229`, `0x1296` and `0x1471`). A `DA_BR.bin` containing a `0x1209` entry must be supplied with `--loader <DA_BR.bin>`.
2. **Hardware version selection (`daconfig.py` lines 250–266):** within `dasetup[0x1209]`, `DAconfig.setup()` selects the entry whose `hw_version <= Phone.hwver` and `sw_version <= Phone.swver`. Our T440G reports `hwver = 0xcb00` (`swver = 0x0`), while some earlier TCL MT6835 devices (`TCL T613`) report `0xca01`. Even though `0xca00 <= 0xcb00` passes `daconfig.py`'s host-side filter, the `DA1` binary inside `DA_BR.bin` must support the `0xcb00` silicon revision and DRAM configuration or it will fail when `DA1` boots.
3. **DAA check (`mtk_preloader.py` `send_da`, lines 1087–1122):** `send_da` sends `Cmd.SEND_DA` (`0xD7`) with `address = 0x2000000`, `size = m_len`, and `sig_len = 0x100` (256-byte RSA-2048 signature at the end of `DA1`), uploads `DA1`, and calls `jump_da(0x2000000)`. Because `DAA` is enabled, the preloader verifies `DA1`'s signature against TCL's OEM public key hash fused into the device. Any `DA_BR.bin` signed by another OEM (such as Lenovo or Xiaomi) will be rejected.

### Gate 2: Preloader-mode vs. BROM-mode SLA (`0xE3` / `0x1D0D`)

Our session 02 handshake connected to the **preloader** (`is_brom == False`, bootloader version `0x03`), not BROM:

- **During `init()` (`mtk_preloader.py` lines 254–267, 340):** mtkclient checks `if self.config.is_brom and self.config.target_config["daa"]:` before demanding `--auth` (`send_auth`) or `--cert` (`send_root_cert`), and calls `handle_sla(func=None, isbrom=self.config.is_brom)`. Because `handle_sla` (line 820) immediately returns `True` when `isbrom` is `False`, no `send_auth` or `Cmd.SLA` (`0xE3`) is sent during `init()` in preloader mode.
- **During `send_da()` (`mtk_preloader.py` lines 1102–1109):** after sending `Cmd.SEND_DA` (`0xD7`) and its parameters, mtkclient reads `status = self.rword()`:
  - If the preloader does not require an SLA challenge on `0xD7` (as observed in community logs on the sibling `TCL T613` MT6835 in preloader mode), `status` is `0x0000` and `DA1` uploads directly.
  - If the preloader returns `status == 0x1D0D` (`SLA required ...`), `send_da` calls `self.handle_sla(func=None, isbrom=self.config.is_brom)`. **Known `v2.1.4.1` quirk:** because `self.config.is_brom` is `False` in preloader mode, `handle_sla` returns `True` without sending any SLA response, sets `status = 0`, and proceeds to `upload_data()`, which will fail if the preloader was waiting for a challenge response. Note that `tooling/vendor/mtkclient/mtkclient/Library/Auth/sla_keys.py` actually contains **31 Alcatel/TCL RSA keys** in `brom_sla_keys` (including 2048-bit keys `MTK_S_2019`, `MTK_S_2020`, `MTK_S_2021`, `MTK_S_2022`, `MTK_S_AT_META` and `MTK_MARTELL`), which `handle_sla` only tries when `isbrom=True`.

### Gate 3: `DA2` upload, `DA.SLA`, and `--stock` vs. exploit mode (`xml_lib.py`)

Once `DA1` starts in SRAM, mtkclient switches to the V6 XML protocol (`0xfeeeeeef` packet framing in `xml_lib.py`) and runs `upload_da()` (lines 609–700):

1. **Stock `DA2` read path (`--stock`):**
   - Standard partition-table and flash read commands (`printgpt`, `r`, `rl`) in `xml_lib.py` use built-in stock `DA2` XML commands: `CMD:READ-PARTITION-TABLE` (`read_partition_table()`, line 857) and `CMD:READ-FLASH` (`readflash()`, line 892). They do **not** require mtkclient's custom `XmlFlashExt` patch (`CMD:CUSTOM`), which is only needed for raw memory peek/poke (`read_register` / `write_register`) and hardware crypto (SEJ / `seccfg` unlock).
   - Passing `--stock` sets `args.stock = True` (`mtk_da_handler.py` line 154 -> `daconfig.extract_emi` -> `daloader.patch = False`), skipping `carbonara`, `heapbait`, and `CMD:CUSTOM`.
   - Without `--stock`, `v2.1.4.1` tries `carbonara`, then `heapbait`, and even when neither exploit runs, sets `self.mtk.daloader.patch = True` whenever `sbc` is true (line 634) and sends `CMD:CUSTOM` to the unpatched stock `DA2` (lines 690–699), causing a stock OEM `DA2` to reject the command or stop answering.
   - After `DA2` boots, `upload_da()` calls `check_sla()` (`CMD:GET-SYS-PROPERTY` `key="DA.SLA"`). If `DA2` returns `DISABLED`, no DA SLA authentication is required and `--stock` can read the GPT and partitions immediately. (Note: in `v2.1.4.1`, if a stock `DA2` replies `ERR!UNSUPPORTED` to `CMD:GET-SYS-PROPERTY`, `get_sys_property()` at line 838 ignores `send_command`'s `False` return and `check_sla()` raises `AttributeError` on `data.decode('utf-8')`; upstream PR #454 fixed this in `main`.)
2. **`DA.SLA` authentication and exploit status when `DA.SLA` is `ENABLED`:**
   - In MediaTek's V6 `DA2` (`cmd_bootstrap2.c`), `CMD:READ-PARTITION-TABLE`, `CMD:READ-PARTITION`, `CMD:READ-FLASH` and `CMD:FLASH-UPDATE` are registered via `register_security_controlled_commands`. When `DA.SLA` is `ENABLED`, `DA2` blocks those commands until `CMD:SECURITY-SET-FLASH-POLICY` succeeds.
   - `upload_da()` searches `da_sla_keys` in `sla_keys.py` for an RSA public modulus `n` embedded inside `da2` (`da2.find(long_to_bytes(key.n)) != -1`). Note that `da_sla_keys` in `v2.1.4.1` contains only 8 keys (Tecno/Infinix, KaiOS, Rowan, IOT, two Generic keys, Moto G24 and Xiaomi); the 31 Alcatel/TCL keys in `sla_keys.py` are in `brom_sla_keys`, not `da_sla_keys`. If no key matches, mtkclient sends dummy bytes (`b"\x00" * 0x100`), which fails with `0xc0010001`.
   - When `DA.SLA` is `ENABLED` and no SLA key matches, the status of public MediaTek exploits on `MT6835` (`0x1209`) is:
     - **kamakiri / kamakiri2 (BROM USB control-transfer overflow):** patched in hardware on all V6 BROMs, including `MT6835`.
     - **carbonara (DA1 `boot_to` arbitrary-address write):** patched on `MT6835` (`DA1` hardcodes the `DA2` load address `0x40000000`; mtkclient logs `Exploitation - V6 Device is patched against carbonara :(`).
     - **heapbait (`heapb8`, DA2 heap buffer overflow in `fp_read_host_file` via `CMD:SECURITY-SET-ALLINONE-SIGNATURE`):** works on V6 XML DAs that are patched against carbonara **only if** the signed `DA_BR.bin` predates MediaTek's length-cap fix around November 2024 (`BUILD TIME` inside `DA1`/`DA2` earlier than ~November 2024).

## Expected failure strings and diagnostics

When testing a candidate `DA_BR.bin` on the T440G, the log line where mtkclient stops identifies which gate blocked it:

| Stage | Log string / status | Meaning |
| --- | --- | --- |
| Host `DAconfig` | `No da_loader config set up` | The `--loader` file has no `0x1209` entry with `hw_version <= 0xcb00` |
| Gate 2 (`SEND_DA`, `0xD7`) | `Preloader - SLA required ...` (`0x1D0D`) | Preloader requires SLA before accepting `DA1` (`v2.1.4.1` skips challenge in preloader mode) |
| Gate 1 (`SEND_DA` / `JUMP_DA`) | `STATUS_SEC_AUTH_NEEDED` (`0x1D0C`) | Preloader requires a signed `--auth` (`da.auth`) file before accepting `DA1` |
| Gate 1 (`SEND_DA` / `JUMP_DA`) | `DAA_SIG_VERIFY_FAILED` (`0x1D0E`) or `DA_HASH_MISMATCH` (`0x7024`) | `DA1` is not signed with TCL's key for this phone |
| Gate 1 (`JUMP_DA` -> `DA1` sync) | `Send bootloader... error` or 0-byte response after `DA1` upload | `DA1` signature passed (or was not checked yet), but `DA1` crashed on hardware init (for example, `0xca01` DRAM config on `0xcb00` silicon) |
| Gate 3 (`DA2` `check_sla`) | `DA SLA is disabled` | Stock `DA2` commands (`printgpt`, `r`) will work directly with `--stock` |
| Gate 3 (`DA2` `handle_sla`) | `No valid sla key found, trying dummy auth ....` followed by `0xc0010001` | `DA.SLA` is enabled in `DA2` and no matching RSA key is in `da_sla_keys` |
| Gate 3 (`heapbait`) | `Exploitation - V6 Device is patched against carbonara :(` followed by `heapbait` hang or reject | `DA_BR.bin` is post-November-2024 and patched against `heapbait` |

## Post-handshake preloader hold and recovery exit

On V6 MediaTek devices entered via preloader mode (`0e8d:2000`) with `--skipwdt` and no BROM exploit, disconnecting USB or finishing a preloader/DA command leaves the phone held in its preloader download loop with a black screen rather than continuing normal boot ([mtkclient #86](https://github.com/bkerler/mtkclient/issues/86), observed on the T440G in [session 02](../findings/2026-12-22-02-mtkclient-soc-identification.md)).

To exit this state safely:

1. Unplug the USB cable.
2. Hold **Power + Volume Down** until the phone boots into the Android Recovery menu.
3. Select **Reboot system now** with the Power key (never select "Wipe data/factory reset").
