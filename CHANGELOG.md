# Changelog

All notable user-visible changes are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Open questions and planned work are tracked in [GitHub issues](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues).

## [Unreleased]

### Added

- Research process: agent and contributor rules, the findings session template, issue and pull request templates, and CI documentation tests.
- The [2026-12-22 first contact finding](docs/findings/2026-12-22-01-t440g-first-contact.md), carried over from the T440W project, and a [device identity reference](docs/reference/device-identity.md) summarizing what is known about the T440G so far.
- Vendored [mtkclient](https://github.com/bkerler/mtkclient) `v2.1.4.1`, unpatched and slimmed to its command-line Python sources, in `tooling/vendor/mtkclient/` with a `SHA256SUMS` manifest, a test that checks it, pinned `requirements.txt`, a [NOTICE](NOTICE) for its GPLv3 license, and a [host tools reference](docs/reference/host-tools.md) with its provenance and reviewed commands.
- `tooling/scripts/passive-usb-poll.sh`, a macOS USB timeline recorder that never opens a device.
- The [2026-12-22 mtkclient SoC identification finding](docs/findings/2026-12-22-02-mtkclient-soc-identification.md): a read-only preloader handshake reports hardware code `0x1209` (MT6835, Dimensity 6100+) with secure boot, SLA and DAA enabled. After the handshake the phone stays in the preloader until Power plus Volume Down brings up recovery.
