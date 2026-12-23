# Firmware and Download Agent sources

This page catalogs the external firmware, kernel source, and Download Agent (`DA_BR.bin`) sources investigated for the Jitterbug Flip 3 (`TCL T440G`, `GFlip_5G_BBH`, MediaTek `MT6835` / `0x1209`). Downloaded archives are kept only under the ignored `artifacts/downloads/` directory and are never committed to git.

## Fetched and verified artifacts (host-side)

### 1. TCL official GPL open-source release (`OT_T440G_20260324.zip`)

- **Source URL:** `https://downloads.sourceforge.net/project/tcl-mobile/OT_T440G_20260324.zip` (listed under [TCL Mobile on SourceForge](https://sourceforge.net/projects/tcl-mobile/files/))
- **Provenance:** official TCL open-source release published by `tctdeveloper` (`2026-03-25`).
- **Local path (ignored):** `artifacts/downloads/OT_T440G_20260324.zip`
- **Size:** `302,319,918` bytes (`302.3 MB`)
- **SHA-256:** `605bfce7f0a887919b067a3ed5f314f6572c42f58ecda2d5d9f73ba7d8207a3d`
- **Contents (`artifacts/downloads/ot_t440g/`):**

| Entry | Size (bytes) | SHA-256 | Notes |
| --- | --- | --- | --- |
| `OT_T440G_20260324.tar.xz` | `135,422,536` | `bc9910f381ca23485c9090638264764c5c80e856fadf9d49b0c765fd6957e8b7` | Linux `5.15.185` kernel source tree (`kernel-5.15/`, 87,111 entries); confirms `MT6835` (`mt6835.dts`, `mt6835_6377.dtsi`, `mgk_64_k515_defconfig`) |
| `prebuilts.tar.xz` | `166,819,924` | `6ce4f27e5a6f87d3bbfdfd702bd3ec48325ff327b446b0ac0e8f63840ebfbbf9` | Prebuilt `clang-r383902` toolchain |
| `readme_OT_T440G_20260324.docx` | `22,012` | `9da6839104fdf709f9ffecf9683ec5a48ff3bb5e725ef169f951d3ef97aed1e6` | Generic TCL kernel build instructions |

- **What it provides:** independent confirmation of the MediaTek MT6835 SoC, MT6377 PMIC, and hardware register base addresses (`watchdog@1c007000`, `sej@1000a000`, `dxcc_sec@10210000`, `efuse@11c10000`, `uart0@11001000`, `uart1@11002000`, `mmc@11230000`, `ufshci@112b0000`).
- **What it lacks:** no `DA_BR.bin`, preloader binary, scatter file, or partition layout.

### 2. Reference non-TCL `0x1209` (`MT6835`) Download Agent (Lenovo TB336ZA)

- **Source URL:** `https://raw.githubusercontent.com/9cb14c1ec0/android_device_lenovo_sycamore_row_5G/main/prebuilt/download_agent/DA_BR.bin` (from [9cb14c1ec0/android_device_lenovo_sycamore_row_5G](https://github.com/9cb14c1ec0/android_device_lenovo_sycamore_row_5G))
- **Provenance:** extracted from official Lenovo firmware `TB336ZA_ROW_OPEN_USER_M1317.3_W_ZUI_17.5.10.354_ST_260804` for the Lenovo Tab K11 Gen 2 5G (`MT6835`, `0x1209`). Signed with Lenovo's key, **not** TCL's; cannot be used on the T440G, and kept only to validate `DAconfig` parsing on an `0x1209` V6 XML DA.
- **Local path (ignored):** `artifacts/downloads/ref_lenovo_mt6835/DA_BR.bin` and `artifacts/downloads/ref_lenovo_mt6835/da.auth`
- **Size and SHA-256:**
  - `DA_BR.bin`: `853,356` bytes, SHA-256 `7991b9b130b47ff35d767749be151f028fcb17ac455e015c5857cb00a77a9850`
  - `da.auth`: `2,272` bytes, SHA-256 `18dd5c886aed626f644009532be8d31ef810f7a77f3160834e24dbc7a304d8e0`
- **Parsed structure (`DAconfig`):**
  - Header string: `MTK_DOWNLOAD_AGENT` / `MTK_DA_v6_2026-01-06 16:10:16` (`v6 = True`), internal `DA1`/`DA2` compile date `Dec 27 2025` (post-November-2024 `heapbait` patch).
  - Entry `0x1209` (`hw_version = 0xca00`, `sw_version = 0x0`):
    - Region 0 & 1 (`DA1`): offset `0xbc`, length `0x73604` (`472,580` bytes), load address `0x2000000`, `sig_len = 0x100`.
    - Region 2 (`DA2`): offset `0x736c0`, length `0x5ceac` (`380,588` bytes), load address `0x40000000`, `sig_len = 0x100`.

## Identified gated or incomplete sources (not fetched)

No unguarded TCL-signed `DA_BR.bin` for `0x1209` (`MT6835`) was found on public servers during [session 03](../findings/2026-12-22-03-da-auth-and-firmware-sources.md). The sources below were identified and evaluated:

| Source | Artifact / listing | Access status | Assessment for T440G DA sourcing |
| --- | --- | --- | --- |
| TCL official FOTA servers (`master.tctsdc.com`, via [vehoelite/tcl-fota-tool](https://github.com/vehoelite/tcl-fota-tool)) | Full service packages (`.mbn` partitions + `.sca`/`.xml` scatter) for TCL MediaTek devices (including `MT6835` siblings `8189S-2AUHUS12`, `9185W-2ATBUS12`, `9199S-2AKFUS11`, `T513V-2AKFUS12-N`, `T513Z-2ARXUS12-V`, `T613P-2ARGDO11`) | Public given a valid `CUREF` (`T440G`'s exact `ro.tct.curef` is not yet in the public registry and cannot be read over ADB while ADB services are closed) | **Does not contain `DA_BR.bin`:** inspecting the `9199S-2AKFUS11` (`MT6835`, `HW Ver: 0xcb00`) service manifest and `.sca` scatter confirmed that TCL's FOTA service packages ship partition `.mbn` files and the `.sca`/`.xml` scatter, not `DA_BR.bin`. |
| HalabTech Support | `TCL_T440G_GFlip_5G_BBH_16_BP2A.250605.031.A3_AT5B (Android 16) (FullOTA).zip` (`2.00 GB`, published `2026-09-15`) | Gated (requires paid HalabTech account) | Named `(FullOTA).zip` (recovery OTA format rather than an SP Flash Tool scatter package, so unlikely to include `DA_BR.bin`), and built for Android 16 (`BP2A.250605.031.A3`, post-November-2024 `heapbait` fix). |
| Ravi Gautam Tools / ClanCells VIP | `TCL K33 5G T513V MT6835 Scatter Firmware`, `TCL Beryl 5G T513Z MT6835 Scatter Firmware`, `TCL 9185W MT6835 Scatter Firmware`, `TCL T613P` dump | Gated (account/paid downloads, third-party provenance) | SP Flash Tool scatter packages for sibling TCL `MT6835` phones typically bundle a TCL-signed `DA_BR.bin` (which works across models sharing the same TCL OEM signing key and `hw_version`), though `0xca01`-only loaders fail on `0xcb00` silicon (`TCL 9199S` GSM-Forum report). Treat any third-party archive as untrusted and never execute host binaries from it. |
| Commercial repair tools (`Hydra Tool` v2025.3.15.0+, `Pandora` v9.24+, `NCK Online Tool`) | Built-in `TCL - MT6835` `DA_BR.bin` loader | Gated (commercial dongle/license) | Known to carry a TCL-signed `MT6835` `DA_BR.bin`; `DA_BR.bin` extracted from a licensed installation can be inspected offline with `DAconfig` before any device use. |
