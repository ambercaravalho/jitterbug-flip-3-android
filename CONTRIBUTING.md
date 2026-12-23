# Contributing

Thank you for helping. This project studies a phone whose low-level boot path is not yet identified, so evidence and recoverability come before speed. A bad low-level write can permanently brick a device.

## Reporting

- **Device report:** use the device report form to share what your T440G runs (build fingerprint, carrier, Lively build). Reports from more phones are the most useful contribution right now.
- **Bug or feature request:** use the matching issue form.
- Never attach storage backups, partition dumps, serials, IMEI numbers, or logs that contain them. See [SECURITY.md](SECURITY.md).

## Workflow

1. Find or open an issue before starting work. If you find another problem along the way, open a separate issue instead of widening the current one.
2. Create a branch named `<type>/<issue>-<slug>`, for example `docs/1-research-scaffold`.
3. Open a pull request that says `Fixes #N` or `Refs #N`. `main` accepts only pull requests with passing CI and is squash-merged, so the pull request title becomes the commit message.
4. Keep the issue updated with decisions, negative results and scope changes.
5. Record user-visible changes under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md).

## Device work

The rules in [AGENTS.md](AGENTS.md) apply to human contributors too. In particular:

- Record each device session in `docs/findings/`, starting from [the session template](docs/findings/SESSION_TEMPLATE.md), and link it from the issue.
- Do not write to the phone until its SoC, partition layout and a verified full backup are established.
- Keep preloader and BROM interactions read-only, and review a new low-level tool before first use.
- Read back and compare every write before rebooting.

Issues that need device writes or experiments carry the `device-risk` label.

## Host setup

The low-level tools are vendored, so a clone and the pinned Python packages are all you need. On macOS, install libusb first (`brew install libusb`).

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python tooling/vendor/mtkclient/mtk.py gettargetconfig --help
```

Run only the commands reviewed in [host tools](docs/reference/host-tools.md), and only from a directory under the ignored `evidence/captures/`.

## Tests

The documentation and vendor tests use only the Python standard library:

```bash
python3 -m unittest discover -s tooling/tests
```

The vendor tests check `tooling/vendor/mtkclient/` against its `SHA256SUMS`. CI runs the tests on Linux once per pull request, then installs `requirements.txt` and checks that the vendored mtkclient imports.

## Repository layout

- `docs/reference/`: durable facts about the device.
- `docs/runbooks/`: procedures.
- `docs/findings/`: one record per research or device session. Completed findings are historical; correct them with a dated addendum or a later session.
- `tooling/`: scripts and tests.
- `tooling/vendor/`: third-party tools, vendored unpatched at a pinned commit with a `SHA256SUMS` manifest. Licenses are in [NOTICE](NOTICE).
- `artifacts/` and `evidence/`: local, ignored outputs. Never commit backups, images, captures or logs.
