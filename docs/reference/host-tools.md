# Host tools

Low-level tools used against the T440G, with their provenance and reviewed behavior. A tool is listed here before its first use on the phone, as [AGENTS.md](../../AGENTS.md) requires.

## mtkclient

[mtkclient](https://github.com/bkerler/mtkclient) talks to the MediaTek BROM and preloader over USB. It is vendored in [`tooling/vendor/mtkclient/`](../../tooling/vendor/mtkclient/) so that every session uses the same reviewed code.

### Provenance

- Upstream release `v2.1.4.1`, commit `5a863eece86fcaa97cb8325cf747e0aae3c307e4`, tree `db024721ad3465283decc54b51644b27141c95e8`, GPL-3.0.
- Copied from the GitHub tarball of that commit, downloaded 2026-12-22 (SHA-256 `b305b5a7bf8243bf7f5a7b5fa5d5e419624e78e14a0d4d6e19cb4d19e930e34d`). GitHub does not guarantee byte-stable tarballs, so verify against a git checkout, not against this hash.
- Unpatched. All 86 vendored files were checked against a fresh git checkout of the commit and match `SHA256SUMS`.
- Licensing is recorded in [NOTICE](../../NOTICE). The rest of the repository is BSD-3-Clause.

### What is vendored

Included: `LICENSE`, `mtk.py`, `mtkclient/__init__.py`, and every `*.py` file under `mtkclient/Library/` and `mtkclient/config/`.

Left out: `mtkclient/gui/`, `mtk_gui.py`, `mtkclient/Windows/`, `mtkclient/Loader/` (proprietary MediaTek Download Agents and preloaders, 54 MB), `mtkclient/payloads/` (BROM exploit payloads), the non-Python files inside `Library/` and `config/` (`Exploit/test/*.bin`, `Filesystem/bin/winfsp-*.dll`, `missing_brom.txt`), `Tools/`, `src/`, `examples/`, `Setup/`, the other top-level scripts, packaging files and upstream documentation. Each is added only in the session that reviews it, with `SHA256SUMS` regenerated.

To regenerate and verify the subset from upstream:

```bash
git init mtkclient-src && cd mtkclient-src
git remote add origin https://github.com/bkerler/mtkclient.git
git fetch --depth 1 origin 5a863eece86fcaa97cb8325cf747e0aae3c307e4 && git checkout FETCH_HEAD
shasum -a 256 -c /path/to/jitterbug-flip-3-android/tooling/vendor/mtkclient/SHA256SUMS
```

`tooling/tests/test_vendor.py` checks the vendored tree against `SHA256SUMS` on every pull request.

### Host environment

- Python 3.14 in the ignored in-repo `.venv`, created with `python3.14 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt`.
- Python dependencies, pinned in [requirements.txt](../../requirements.txt): `pyusb` 1.3.1, `pyserial` 3.5, `colorama` 0.4.6, `pycryptodome` 4.8.0, `pycryptodomex` 3.24.2. PySide6, fusepy, capstone and keystone are not installed. Their imports are guarded or not reached, and mtkclient prints `fuse library not installed` at start.
- libusb 1.0.30 from Homebrew, macOS.
- Run as `.venv/bin/python tooling/vendor/mtkclient/mtk.py <command>`, from a directory under the ignored `evidence/captures/`. mtkclient writes `hwparam.json` (ME ID and SOC ID) to the current directory, and `logs/log.txt` with `--debugmode`.

### Reviewed commands

Only the commands below are reviewed. Any other command needs its own review here first. The full review is in the [2026-12-22 02 finding](../findings/2026-12-22-02-mtkclient-soc-identification.md).

| Command | Device interaction | Notes |
| --- | --- | --- |
| `gettargetconfig --skipwdt` | Preloader handshake and read commands only | Without `--skipwdt` it writes the SoC watchdog register. No DA upload, no crash to BROM, no storage access. |

Never pass `--crash`. It deliberately crashes the preloader into BROM.
