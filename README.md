# Jitterbug Flip 3 (TCL T440G) Android research

Research into the stock Android firmware of the Jitterbug Flip 3 (TCL T440G): how it boots, how its firmware can be read, run or modified, and whether any of it can be adapted to the TCL Flip 4 5G (T440W).

This project publishes findings, not firmware. There is nothing to install yet.

## Status

- The T440G runs stock Android 13 (`TP1A.220624.014`, `release-keys`).
- Despite its outward similarity to the T440W, it is very likely a MediaTek phone, not Qualcomm: at power-on it enumerates as the MediaTek preloader port `0e8d:2000` and never as Qualcomm EDL. The SoC model is not yet identified.
- Stock ADB authorizes the host but refuses every command, and stock recovery offers only reboot, wipe and power off.

See the [documentation index](docs/README.md), the [device identity reference](docs/reference/device-identity.md) and the [first contact finding](docs/findings/2026-12-22-01-t440g-first-contact.md). Work is tracked in [issue #1](https://github.com/ambercaravalho/jitterbug-flip-3-android/issues/1).

## Related project

[tcl-flip-4-android](https://github.com/ambercaravalho/tcl-flip-4-android) ships an Android 14 ROM for the Qualcomm-based T440W. Its installer, EDL tooling and loader do not apply to the T440G; do not run them against this phone.

## Contributing

Read [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md) before any device work. Never share backups, dumps, serials or IMEI numbers; see [SECURITY.md](SECURITY.md).

## License

[BSD 3-Clause](LICENSE).
